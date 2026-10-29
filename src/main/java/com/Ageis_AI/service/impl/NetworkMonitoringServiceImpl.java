package com.Ageis_AI.service.impl;

import com.Ageis_AI.dto.response.NetworkEventDto;
import com.Ageis_AI.model.NetworkEvent;
import com.Ageis_AI.repository.NetworkEventRepository;
import com.Ageis_AI.service.KafkaProducerService;
import com.Ageis_AI.service.NetworkMonitoringService;
import com.Ageis_AI.service.ThreatDetectionService;
import com.Ageis_AI.websocket.WebSocketEventPublisher;
import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import lombok.RequiredArgsConstructor;
import org.pcap4j.core.*;
import org.pcap4j.packet.IpV4Packet;
import org.pcap4j.packet.Packet;
import org.pcap4j.packet.TcpPacket;
import org.pcap4j.packet.UdpPacket;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Lazy;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;

@Service
@RequiredArgsConstructor
public class NetworkMonitoringServiceImpl implements NetworkMonitoringService {

    private static final Logger logger = LoggerFactory.getLogger(NetworkMonitoringServiceImpl.class);

    private final NetworkEventRepository networkEventRepository;
    private final KafkaProducerService kafkaProducerService;
    private final WebSocketEventPublisher webSocketEventPublisher;

    private ThreatDetectionService threatDetectionService;

    @Autowired
    public void setThreatDetectionService(@Lazy ThreatDetectionService threatDetectionService) {
        this.threatDetectionService = threatDetectionService;
    }

    @Value("${aegis.network.capture-enabled:true}")
    private boolean captureEnabled;

    @Value("${aegis.network.simulation-mode:true}")
    private boolean simulationMode;

    private final AtomicBoolean capturing = new AtomicBoolean(false);
    private final AtomicLong totalPacketsCaptured = new AtomicLong(0);
    private ExecutorService captureExecutor;
    private PcapHandle pcapHandle;
    private final Random random = new Random();

    @PostConstruct
    public void init() {
        if (captureEnabled) {
            startCapture();
        }
    }

    @PreDestroy
    public void cleanup() {
        stopCapture();
    }

    @Override
    public synchronized void startCapture() {
        if (capturing.get()) {
            return;
        }

        capturing.set(true);
        captureExecutor = Executors.newSingleThreadExecutor(r -> {
            Thread t = new Thread(r, "aegis-packet-capture");
            t.setDaemon(true);
            return t;
        });

        captureExecutor.submit(() -> {
            logger.info("Initializing Network Monitoring Engine (Simulation fallback = {})...", simulationMode);
            boolean pcapStarted = false;

            if (!simulationMode) {
                try {
                    List<PcapNetworkInterface> allDevs = Pcaps.findAllDevs();
                    if (allDevs != null && !allDevs.isEmpty()) {
                        PcapNetworkInterface nif = allDevs.get(0);
                        for (PcapNetworkInterface dev : allDevs) {
                            if (!dev.getAddresses().isEmpty() && !dev.isLoopBack()) {
                                nif = dev;
                                break;
                            }
                        }

                        logger.info("Starting Pcap4J packet capture on interface: {} ({})", nif.getName(), nif.getDescription());
                        int snapLen = 65536;
                        int timeout = 10;
                        pcapHandle = nif.openLive(snapLen, PcapNetworkInterface.PromiscuousMode.PROMISCUOUS, timeout);

                        PacketListener listener = (Packet packet) -> {
                            if (packet.contains(IpV4Packet.class)) {
                                IpV4Packet ipV4Packet = packet.get(IpV4Packet.class);
                                String srcIp = ipV4Packet.getHeader().getSrcAddr().getHostAddress();
                                String dstIp = ipV4Packet.getHeader().getDstAddr().getHostAddress();
                                String protocol = ipV4Packet.getHeader().getProtocol().name();
                                int size = packet.length();

                                Integer srcPort = null;
                                Integer dstPort = null;
                                String flags = null;

                                if (packet.contains(TcpPacket.class)) {
                                    TcpPacket tcpPacket = packet.get(TcpPacket.class);
                                    srcPort = tcpPacket.getHeader().getSrcPort().valueAsInt();
                                    dstPort = tcpPacket.getHeader().getDstPort().valueAsInt();
                                    flags = (tcpPacket.getHeader().getSyn() ? "SYN " : "") +
                                            (tcpPacket.getHeader().getAck() ? "ACK " : "") +
                                            (tcpPacket.getHeader().getFin() ? "FIN " : "") +
                                            (tcpPacket.getHeader().getRst() ? "RST " : "");
                                } else if (packet.contains(UdpPacket.class)) {
                                    UdpPacket udpPacket = packet.get(UdpPacket.class);
                                    srcPort = udpPacket.getHeader().getSrcPort().valueAsInt();
                                    dstPort = udpPacket.getHeader().getDstPort().valueAsInt();
                                }

                                processPacket(srcIp, dstIp, srcPort, dstPort, protocol, size, flags);
                            }
                        };

                        pcapStarted = true;
                        pcapHandle.loop(-1, listener);
                    }
                } catch (Exception e) {
                    logger.warn("Pcap4J native capture unavailable (WinPcap/Npcap missing or permissions): {}. Falling back to simulation streamer.", e.getMessage());
                }
            }

            if (!pcapStarted) {
                logger.info("Running in continuous background network traffic simulation mode.");
            }
        });
    }

    @Override
    public synchronized void stopCapture() {
        capturing.set(false);
        if (pcapHandle != null && pcapHandle.isOpen()) {
            try {
                pcapHandle.breakLoop();
                pcapHandle.close();
            } catch (Exception ignored) {}
        }
        if (captureExecutor != null) {
            captureExecutor.shutdownNow();
        }
        logger.info("Network monitoring stopped.");
    }

    @Override
    public boolean isCapturing() {
        return capturing.get();
    }

    @Override
    public Map<String, Object> getStatus() {
        Map<String, Object> status = new HashMap<>();
        status.put("capturing", capturing.get());
        status.put("totalPackets", totalPacketsCaptured.get());
        status.put("simulationMode", simulationMode);
        status.put("engine", "Pcap4J + Aegis Stream Engine");
        return status;
    }

    @Override
    @Transactional
    public NetworkEventDto processPacket(String srcIp, String dstIp, Integer srcPort, Integer dstPort, String protocol, int size, String flags) {
        totalPacketsCaptured.incrementAndGet();

        NetworkEvent event = NetworkEvent.builder()
                .sourceIp(srcIp)
                .destinationIp(dstIp)
                .sourcePort(srcPort)
                .destinationPort(dstPort)
                .protocol(protocol != null ? protocol : "TCP")
                .packetSize(size)
                .flags(flags != null ? flags.trim() : "")
                .interfaceName("eth0")
                .status("Captured")
                .capturedAt(LocalDateTime.now())
                .build();

        event = networkEventRepository.save(event);

        NetworkEventDto dto = mapToDto(event);

        // Send to Kafka pipeline
        kafkaProducerService.sendNetworkEvent(dto);

        // Real-time WebSocket publication
        webSocketEventPublisher.publishNetworkEvent(dto);

        // Feed into threat detection engine directly
        if (threatDetectionService != null) {
            threatDetectionService.analyzeNetworkEvent(dto);
        }

        return dto;
    }

    @Override
    @Transactional(readOnly = true)
    public Page<NetworkEventDto> getRecentEvents(Pageable pageable) {
        return networkEventRepository.findAllByOrderByCapturedAtDesc(pageable).map(this::mapToDto);
    }

    @Override
    @Transactional(readOnly = true)
    public List<NetworkEventDto> getRecentEvents() {
        return networkEventRepository.findTop50ByOrderByCapturedAtDesc().stream().map(this::mapToDto).toList();
    }

    @Scheduled(fixedRate = 4000)
    public void scheduledTrafficSimulation() {
        if (!capturing.get()) {
            return;
        }
        // Generate realistic background enterprise traffic
        generateBackgroundPacket();
    }

    private void generateBackgroundPacket() {
        String[] normalSrcIps = {"192.168.1.10", "192.168.1.25", "192.168.1.42", "192.168.1.88", "10.0.0.15", "10.0.0.30"};
        String[] normalDstIps = {"142.250.190.46", "172.217.16.206", "151.101.1.140", "13.107.21.200", "192.168.1.1", "8.8.8.8"};
        String[] protocols = {"TCP", "UDP", "HTTPS", "DNS"};
        int[] ports = {80, 443, 53, 8080, 3306, 22};

        String srcIp = normalSrcIps[random.nextInt(normalSrcIps.length)];
        String dstIp = normalDstIps[random.nextInt(normalDstIps.length)];
        String protocol = protocols[random.nextInt(protocols.length)];
        int dstPort = ports[random.nextInt(ports.length)];
        int srcPort = 49152 + random.nextInt(16000);
        int size = 64 + random.nextInt(1400);

        processPacket(srcIp, dstIp, srcPort, dstPort, protocol, size, "ACK");
    }

    @Override
    public void triggerSimulationBurst(int count, boolean includeAttack) {
        for (int i = 0; i < count; i++) {
            if (includeAttack && i % 4 == 0) {
                // Port scan pattern
                String attackerIp = "185.220.101.5";
                int targetPort = 20 + (i * 5);
                processPacket(attackerIp, "192.168.1.100", 50000 + i, targetPort, "TCP", 64, "SYN");
            } else {
                generateBackgroundPacket();
            }
        }
    }

    private NetworkEventDto mapToDto(NetworkEvent entity) {
        return NetworkEventDto.builder()
                .id(entity.getId())
                .sourceIp(entity.getSourceIp())
                .destinationIp(entity.getDestinationIp())
                .sourcePort(entity.getSourcePort())
                .destinationPort(entity.getDestinationPort())
                .protocol(entity.getProtocol())
                .packetSize(entity.getPacketSize())
                .flags(entity.getFlags())
                .interfaceName(entity.getInterfaceName())
                .status(entity.getStatus())
                .capturedAt(entity.getCapturedAt())
                .build();
    }
}