package com.Ageis_AI.repository;

import com.Ageis_AI.model.NetworkEvent;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.UUID;

@Repository
public interface NetworkEventRepository extends JpaRepository<NetworkEvent, UUID> {
    Page<NetworkEvent> findAllByOrderByCapturedAtDesc(Pageable pageable);
    List<NetworkEvent> findTop50ByOrderByCapturedAtDesc();
    long countByCapturedAtAfter(LocalDateTime timestamp);

    @Query("SELECT n.protocol, COUNT(n) FROM NetworkEvent n GROUP BY n.protocol")
    List<Object[]> countByProtocol();

    @Query("SELECT n.sourceIp, COUNT(n) FROM NetworkEvent n GROUP BY n.sourceIp ORDER BY COUNT(n) DESC")
    List<Object[]> findTopSourceIps(Pageable pageable);

    @Query("SELECT n.destinationIp, COUNT(n) FROM NetworkEvent n GROUP BY n.destinationIp ORDER BY COUNT(n) DESC")
    List<Object[]> findTopDestinationIps(Pageable pageable);
}