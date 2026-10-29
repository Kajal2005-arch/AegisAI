const { useState, useEffect, useRef } = React;

const API_BASE = '/api/v1';

const getHeaders = () => {
  const token = localStorage.getItem('aegis_token');
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers['Authorization'] = 'Bearer ' + token;
  return headers;
};

const apiFetch = async (url, options = {}) => {
  const res = await fetch(url, {
    ...options,
    headers: { ...getHeaders(), ...(options.headers || {}) }
  });
  if (res.status === 401) {
    localStorage.removeItem('aegis_token');
    localStorage.removeItem('aegis_user');
  }
  return res.json();
};

function AegisApp() {
  const [activeTab, setActiveTab] = useState('overview');
  const [overview, setOverview] = useState(null);
  const [wsConnected, setWsConnected] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [currentUser, setCurrentUser] = useState(JSON.parse(localStorage.getItem('aegis_user') || 'null'));
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  
  // Clean credentials state
  const [authUsername, setAuthUsername] = useState('');
  const [authPassword, setAuthPassword] = useState('');
  const [authEmail, setAuthEmail] = useState('');
  const [authError, setAuthError] = useState('');

  // Sub-tab Data States
  const [networkEvents, setNetworkEvents] = useState([]);
  const [threats, setThreats] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [honeypots, setHoneypots] = useState([]);
  const [honeypotAttacks, setHoneypotAttacks] = useState([]);
  const [vulnerabilities, setVulnerabilities] = useState([]);
  const [assets, setAssets] = useState([]);
  const [reports, setReports] = useState([]);

  // ML Benchmark & Model Intelligence States
  const [activeDatasetTab, setActiveDatasetTab] = useState('UNSW_NB15');
  const [mlBenchmark, setMlBenchmark] = useState(null);
  const [selectedModelType, setSelectedModelType] = useState('XGBOOST');
  const [mlPacketInput, setMlPacketInput] = useState({ packet_size: 1200, protocol: 'TCP', duration: 0.1, frequency: 150 });
  const [mlPredictionResult, setMlPredictionResult] = useState(null);
  const [mlPredicting, setMlPredicting] = useState(false);

  // Modals
  const [newIncidentModal, setNewIncidentModal] = useState(false);
  const [newIncidentData, setNewIncidentData] = useState({ title: '', description: '', severity: 'HIGH', sourceIp: '' });
  const [newHoneypotModal, setNewHoneypotModal] = useState(false);
  const [newHoneypotData, setNewHoneypotData] = useState({ name: '', type: 'SSH', port: 2222, dockerImage: 'cowrie/cowrie:latest' });
  const [nvdQuery, setNvdQuery] = useState('Apache HTTP Server');
  const [nvdResults, setNvdResults] = useState([]);
  const [nvdLoading, setNvdLoading] = useState(false);
  const [ipQuery, setIpQuery] = useState('');
  const [ipAnalysis, setIpAnalysis] = useState(null);
  const [reportTypeSelect, setReportTypeSelect] = useState('DAILY_SUMMARY');
  const [generatingReport, setGeneratingReport] = useState(false);

  const stompClientRef = useRef(null);
  const protocolChartRef = useRef(null);
  const severityChartRef = useRef(null);

  const fetchOverview = async () => {
    try {
      const data = await apiFetch(API_BASE + '/dashboard/overview');
      if (data && data.success && data.data) {
        setOverview(data.data);
        if (data.data.recentThreats) setThreats(data.data.recentThreats);
        if (data.data.recentIncidents) setIncidents(data.data.recentIncidents);
        if (data.data.recentHoneypotAttacks) setHoneypotAttacks(data.data.recentHoneypotAttacks);
        if (data.data.recentNetworkEvents) setNetworkEvents(data.data.recentNetworkEvents);
      }
    } catch (e) {
      console.warn('Overview fetch error:', e);
    }
  };

  const fetchMlBenchmark = async (dataset = activeDatasetTab) => {
    try {
      const res = await apiFetch(API_BASE + '/ml/benchmark?dataset=' + dataset);
      if (res && res.data) {
        setMlBenchmark(res.data);
        if (res.data.current_active_model) {
          setSelectedModelType(res.data.current_active_model);
        }
      }
    } catch (e) {
      console.warn('ML benchmark fetch error:', e);
    }
  };

  const fetchTabSpecificData = async (tab) => {
    try {
      if (tab === 'network') {
        const res = await apiFetch(API_BASE + '/network/events/recent');
        if (res.data) setNetworkEvents(res.data);
      } else if (tab === 'threats') {
        const res = await apiFetch(API_BASE + '/threats/recent');
        if (res.data) setThreats(res.data);
      } else if (tab === 'incidents') {
        const res = await apiFetch(API_BASE + '/incidents/recent');
        if (res.data) setIncidents(res.data);
      } else if (tab === 'honeypots') {
        const resHp = await apiFetch(API_BASE + '/honeypots');
        if (resHp.data) setHoneypots(resHp.data);
        const resAtt = await apiFetch(API_BASE + '/honeypots/attacks/recent');
        if (resAtt.data) setHoneypotAttacks(resAtt.data);
      } else if (tab === 'vulnerabilities') {
        const resV = await apiFetch(API_BASE + '/vulnerabilities/all');
        if (resV.data) setVulnerabilities(resV.data);
        const resA = await apiFetch(API_BASE + '/assets');
        if (resA.data) setAssets(resA.data);
      } else if (tab === 'reports') {
        const resR = await apiFetch(API_BASE + '/reports');
        if (resR.data && resR.data.content) setReports(resR.data.content);
      } else if (tab === 'ml') {
        fetchMlBenchmark(activeDatasetTab);
      }
    } catch (e) {
      console.warn('Tab data fetch error:', e);
    }
  };

  useEffect(() => {
    fetchOverview();
    fetchMlBenchmark(activeDatasetTab);
    const interval = setInterval(fetchOverview, 5000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    fetchTabSpecificData(activeTab);
  }, [activeTab]);

  useEffect(() => {
    fetchMlBenchmark(activeDatasetTab);
  }, [activeDatasetTab]);

  useEffect(() => {
    try {
      const socket = new SockJS('/ws-aegis');
      const stompClient = Stomp.over(socket);
      stompClient.debug = null;

      stompClient.connect({}, () => {
        setWsConnected(true);
        stompClientRef.current = stompClient;

        stompClient.subscribe('/topic/alerts', (msg) => {
          const alert = JSON.parse(msg.body);
          setAlerts((prev) => [alert, ...prev].slice(0, 10));
        });

        stompClient.subscribe('/topic/threats', (msg) => {
          const newThreat = JSON.parse(msg.body);
          setThreats((prev) => [newThreat, ...prev.filter(t => t.id !== newThreat.id)].slice(0, 30));
          fetchOverview();
        });

        stompClient.subscribe('/topic/incidents', (msg) => {
          const inc = JSON.parse(msg.body);
          setIncidents((prev) => [inc, ...prev.filter(i => i.id !== inc.id)].slice(0, 30));
          fetchOverview();
        });

        stompClient.subscribe('/topic/honeypot', (msg) => {
          const attack = JSON.parse(msg.body);
          setHoneypotAttacks((prev) => [attack, ...prev.filter(a => a.id !== attack.id)].slice(0, 30));
          fetchOverview();
        });

        stompClient.subscribe('/topic/network', (msg) => {
          const net = JSON.parse(msg.body);
          setNetworkEvents((prev) => [net, ...prev].slice(0, 50));
        });

        stompClient.subscribe('/topic/dashboard', (msg) => {
          const data = JSON.parse(msg.body);
          if (data) setOverview(data);
        });
      }, () => {
        setWsConnected(false);
      });
    } catch (e) {
      console.warn('WebSocket STOMP error:', e);
    }

    return () => {
      if (stompClientRef.current && stompClientRef.current.connected) {
        stompClientRef.current.disconnect();
      }
    };
  }, []);

  useEffect(() => {
    if (activeTab !== 'overview' || !overview) return;

    const protoCtx = document.getElementById('protocolChart');
    if (protoCtx) {
      if (protocolChartRef.current) protocolChartRef.current.destroy();
      const protoData = overview.protocolDistribution || { TCP: 65, UDP: 20, HTTPS: 10, DNS: 5 };
      protocolChartRef.current = new Chart(protoCtx, {
        type: 'doughnut',
        data: {
          labels: Object.keys(protoData),
          datasets: [{
            data: Object.values(protoData),
            backgroundColor: ['#38BDF8', '#10B981', '#F59E0B', '#A855F7', '#EF4444', '#64748B'],
            borderWidth: 0
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { position: 'right', labels: { color: '#94A3B8', font: { family: 'Outfit', size: 11 } } }
          },
          cutout: '70%'
        }
      });
    }

    const sevCtx = document.getElementById('severityChart');
    if (sevCtx) {
      if (severityChartRef.current) severityChartRef.current.destroy();
      const sevData = overview.threatSeverityBreakdown || { CRITICAL: 4, HIGH: 8, MEDIUM: 15, LOW: 22 };
      severityChartRef.current = new Chart(sevCtx, {
        type: 'bar',
        data: {
          labels: Object.keys(sevData),
          datasets: [{
            label: 'Threat Count',
            data: Object.values(sevData),
            backgroundColor: ['#EF4444', '#F59E0B', '#38BDF8', '#10B981'],
            borderRadius: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94A3B8' } },
            x: { grid: { display: false }, ticks: { color: '#94A3B8' } }
          },
          plugins: { legend: { display: false } }
        }
      });
    }
  }, [activeTab, overview]);

  const handleAuth = async (e) => {
    e.preventDefault();
    setAuthError('');
    try {
      const endpoint = authMode === 'login' ? API_BASE + '/auth/login' : API_BASE + '/auth/register';
      const body = authMode === 'login'
        ? { username: authUsername, password: authPassword }
        : { username: authUsername, email: authEmail, password: authPassword };

      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      const data = await res.json();
      if (data.success && data.data) {
        localStorage.setItem('aegis_token', data.data.token);
        localStorage.setItem('aegis_user', JSON.stringify({
          id: data.data.id,
          username: data.data.username,
          email: data.data.email,
          roles: data.data.roles
        }));
        setCurrentUser(JSON.parse(localStorage.getItem('aegis_user')));
        setAuthPassword('');
        setAuthModalOpen(false);
      } else {
        setAuthError(data.message || 'Authentication failed');
      }
    } catch (err) {
      setAuthError(err.message);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('aegis_token');
    localStorage.removeItem('aegis_user');
    setCurrentUser(null);
  };

  const handleModelSelect = async (modelType) => {
    try {
      const res = await apiFetch(API_BASE + '/ml/select', {
        method: 'POST',
        body: JSON.stringify({ modelType: modelType, datasetType: activeDatasetTab })
      });
      if (res && res.data) {
        setSelectedModelType(res.data.selected_model);
        fetchMlBenchmark(activeDatasetTab);
      }
    } catch (e) {
      console.warn('Model switch error:', e);
    }
  };

  const handleMlPredict = async (e) => {
    e.preventDefault();
    setMlPredicting(true);
    try {
      const res = await apiFetch(API_BASE + '/ml/predict', {
        method: 'POST',
        body: JSON.stringify(mlPacketInput)
      });
      if (res && res.data) {
        setMlPredictionResult(res.data);
      }
    } catch (e) {
      console.warn('Prediction error:', e);
    }
    setMlPredicting(false);
  };

  const triggerPortScanSim = async () => {
    await apiFetch(API_BASE + '/network/simulate?count=15&includeAttack=true', { method: 'POST' });
    fetchOverview();
  };

  const triggerHoneypotSim = async (hpId) => {
    const targetId = hpId || (honeypots[0] ? honeypots[0].id : null);
    if (!targetId) return;
    await apiFetch(API_BASE + '/honeypots/' + targetId + '/simulate-attack', { method: 'POST' });
    fetchOverview();
    fetchTabSpecificData('honeypots');
  };

  const triggerNvdScan = async () => {
    if (!nvdQuery.trim()) return;
    setNvdLoading(true);
    try {
      const res = await apiFetch(API_BASE + '/vulnerabilities/nvd-scan?query=' + encodeURIComponent(nvdQuery) + '&maxResults=6');
      if (res.data) setNvdResults(res.data);
    } catch (e) {}
    setNvdLoading(false);
  };

  const triggerIpAnalyze = async () => {
    if (!ipQuery.trim()) return;
    try {
      const res = await apiFetch(API_BASE + '/threats/analyze-ip/' + encodeURIComponent(ipQuery.trim()));
      if (res.data) setIpAnalysis(res.data);
    } catch (e) {}
  };

  const handleCreateIncident = async (e) => {
    e.preventDefault();
    await apiFetch(API_BASE + '/incidents', {
      method: 'POST',
      body: JSON.stringify(newIncidentData)
    });
    setNewIncidentModal(false);
    setNewIncidentData({ title: '', description: '', severity: 'HIGH', sourceIp: '' });
    fetchTabSpecificData('incidents');
  };

  const handleDeployHoneypot = async (e) => {
    e.preventDefault();
    await apiFetch(API_BASE + '/honeypots/deploy', {
      method: 'POST',
      body: JSON.stringify(newHoneypotData)
    });
    setNewHoneypotModal(false);
    fetchTabSpecificData('honeypots');
  };

  const handleResolveIncident = async (id) => {
    await apiFetch(API_BASE + '/incidents/' + id + '/resolve', {
      method: 'PATCH',
      body: JSON.stringify({ resolutionNotes: 'Resolved by SOC Analyst via Aegis Console.' })
    });
    fetchTabSpecificData('incidents');
  };

  const handleGenerateReport = async () => {
    setGeneratingReport(true);
    try {
      await apiFetch(API_BASE + '/reports/generate', {
        method: 'POST',
        body: JSON.stringify({ reportType: reportTypeSelect, format: 'JSON' })
      });
      fetchTabSpecificData('reports');
    } catch (e) {}
    setGeneratingReport(false);
  };

  return (
    React.createElement('div', { className: 'flex flex-col min-h-screen' },
      // Header
      React.createElement('header', { className: 'border-b border-cyber-border bg-cyber-bg/95 backdrop-blur sticky top-0 z-40 px-6 py-3.5 flex items-center justify-between' },
        React.createElement('div', { className: 'flex items-center space-x-3' },
          React.createElement('div', { className: 'w-10 h-10 rounded-lg bg-cyber-card border border-cyan-500/40 flex items-center justify-center text-xl shadow-lg shadow-cyan-500/20' }, 'ðŸ›¡ï¸'),
          React.createElement('div', null,
            React.createElement('div', { className: 'flex items-center space-x-2' },
              React.createElement('h1', { className: 'text-xl font-bold tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-sky-200 to-indigo-400' },
                'AEGIS', React.createElement('span', { className: 'text-cyan-400' }, 'AI')
              ),
              React.createElement('span', { className: 'px-2 py-0.5 text-[10px] font-semibold uppercase rounded bg-cyan-950/80 text-cyan-400 border border-cyan-800/80' }, 'SOC PLATFORM')
            ),
            React.createElement('p', { className: 'text-xs text-slate-400' }, 'Integrated Cybersecurity Monitoring & Threat Detection Platform')
          )
        ),
        React.createElement('div', { className: 'hidden lg:flex items-center space-x-3 bg-cyber-card/60 px-4 py-1.5 rounded-full border border-cyber-border' },
          React.createElement('div', { className: 'flex items-center space-x-2 text-xs' },
            React.createElement('span', { className: `w-2.5 h-2.5 rounded-full ${wsConnected ? 'bg-emerald-400 shadow-lg shadow-emerald-400/50' : 'bg-red-400'}` }),
            React.createElement('span', { className: 'text-slate-300 font-mono' }, wsConnected ? 'STOMP LIVE' : 'WS CONNECTING...')
          ),
          React.createElement('div', { className: 'h-4 w-px bg-slate-700' }),
          React.createElement('button', { onClick: triggerPortScanSim, className: 'text-xs px-2.5 py-1 rounded bg-amber-500/10 hover:bg-amber-500/20 text-amber-400 border border-amber-500/30 transition' }, 'âš¡ Inject Port Scan'),
          React.createElement('button', { onClick: () => triggerHoneypotSim(), className: 'text-xs px-2.5 py-1 rounded bg-purple-500/10 hover:bg-purple-500/20 text-purple-400 border border-purple-500/30 transition' }, 'ðŸ¯ Probe Honeypot')
        ),
        React.createElement('div', { className: 'flex items-center space-x-3' },
          currentUser ? (
            React.createElement('div', { className: 'flex items-center space-x-3' },
              React.createElement('div', { className: 'text-right hidden sm:block' },
                React.createElement('div', { className: 'text-xs font-semibold text-slate-200' }, currentUser.username),
                React.createElement('div', { className: 'text-[10px] text-cyan-400 font-mono' }, currentUser.roles ? currentUser.roles[0] : 'ROLE_ANALYST')
              ),
              React.createElement('button', { onClick: handleLogout, className: 'text-xs px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition' }, 'Logout')
            )
          ) : (
            React.createElement('button', { onClick: () => setAuthModalOpen(true), className: 'text-xs font-semibold px-4 py-1.5 rounded-lg bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 text-slate-950 transition shadow-lg shadow-cyan-500/20' }, 'SOC Login')
          )
        )
      ),

      // Alert Ticker
      React.createElement('div', { className: 'bg-gradient-to-r from-red-950/40 via-cyber-card to-amber-950/40 border-b border-red-900/40 py-1.5 px-4 flex items-center text-xs' },
        React.createElement('span', { className: 'font-mono text-[11px] font-bold text-red-400 mr-4 shrink-0' }, 'ðŸš¨ LIVE ALERTS:'),
        React.createElement('div', { className: 'overflow-hidden relative w-full font-mono text-[11px] text-slate-300' },
          React.createElement('div', { className: 'ticker-track' },
            alerts.length > 0 ? (
              alerts.map((al, idx) => (
                React.createElement('span', { key: idx, className: 'mr-8 inline-flex items-center' },
                  React.createElement('span', { className: 'text-amber-400 font-semibold mr-1' }, `[${al.severity || 'ALERT'}]`),
                  React.createElement('span', null, al.description || al.title || al.threatType),
                  React.createElement('span', { className: 'text-slate-500 ml-2' }, `(${al.sourceIp || al.attackerIp || 'system'})`)
                )
              ))
            ) : (
              React.createElement('span', null, 'System active. Neural network monitoring & active honeypots listening. No unhandled critical alerts.')
            )
          )
        )
      ),

      // Navigation Bar
      React.createElement('div', { className: 'bg-cyber-card/80 border-b border-cyber-border px-6 flex space-x-1 overflow-x-auto text-xs font-medium' },
        [
          { id: 'overview', label: 'Command Center', icon: 'ðŸ“Š' },
          { id: 'ml', label: 'ML Benchmark & Intelligence', icon: 'ðŸ¤–' },
          { id: 'network', label: 'Network Monitor', icon: 'ðŸŒ' },
          { id: 'threats', label: 'Threat Intelligence', icon: 'âš¡' },
          { id: 'incidents', label: 'Incident Response', icon: 'ðŸš¨' },
          { id: 'honeypots', label: 'Honeypot Decoys', icon: 'ðŸ¯' },
          { id: 'vulnerabilities', label: 'Vulnerabilities & Assets', icon: 'ðŸ›¡ï¸' },
          { id: 'reports', label: 'Security Reports', icon: 'ðŸ“‘' }
        ].map((tab) => (
          React.createElement('button', {
            key: tab.id,
            onClick: () => setActiveTab(tab.id),
            className: `px-4 py-3 border-b-2 flex items-center space-x-2 transition ${
              activeTab === tab.id
                ? 'border-cyan-400 text-cyan-300 bg-cyan-950/30'
                : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`
          },
            React.createElement('span', null, tab.icon),
            React.createElement('span', null, tab.label)
          )
        ))
      ),

      // Main Content Area
      React.createElement('main', { className: 'flex-1 p-6 space-y-6 max-w-7xl mx-auto w-full' },
        // Overview Tab
        activeTab === 'overview' && (
          React.createElement('div', { className: 'space-y-6' },
            React.createElement('div', { className: 'grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4' },
              [
                { label: 'ACTIVE THREATS', value: overview?.activeThreats || 0, color: 'text-amber-400', border: 'border-amber-500/30' },
                { label: 'CRITICAL ALERTS', value: overview?.criticalThreats || 0, color: 'text-red-400', border: 'border-red-500/30' },
                { label: 'OPEN INCIDENTS', value: overview?.openIncidents || 0, color: 'text-purple-400', border: 'border-purple-500/30' },
                { label: 'HONEYPOT ATTACKS', value: overview?.totalHoneypotAttacks || 0, color: 'text-cyan-400', border: 'border-cyan-500/30' },
                { label: 'VULNERABILITIES', value: overview?.totalVulnerabilities || 0, color: 'text-yellow-400', border: 'border-yellow-500/30' },
                { label: '24H PACKETS', value: overview?.packetsCaptured24h || 0, color: 'text-emerald-400', border: 'border-emerald-500/30' }
              ].map((kpi, idx) => (
                React.createElement('div', { key: idx, className: `glass-panel p-4 border ${kpi.border}` },
                  React.createElement('div', { className: 'text-[11px] font-mono text-slate-400 tracking-wider mb-1' }, kpi.label),
                  React.createElement('div', { className: `text-2xl font-bold font-mono ${kpi.color}` }, kpi.value)
                )
              ))
            ),
            React.createElement('div', { className: 'grid grid-cols-1 lg:grid-cols-2 gap-6' },
              React.createElement('div', { className: 'glass-panel p-5' },
                React.createElement('h3', { className: 'text-sm font-semibold text-slate-200 mb-3 flex justify-between' },
                  React.createElement('span', null, 'Network Protocol Breakdown'),
                  React.createElement('span', { className: 'text-xs font-mono text-cyan-400' }, 'Live Traffic')
                ),
                React.createElement('div', { className: 'h-56 relative' },
                  React.createElement('canvas', { id: 'protocolChart' })
                )
              ),
              React.createElement('div', { className: 'glass-panel p-5' },
                React.createElement('h3', { className: 'text-sm font-semibold text-slate-200 mb-3 flex justify-between' },
                  React.createElement('span', null, 'Threat Severity Distribution'),
                  React.createElement('span', { className: 'text-xs font-mono text-amber-400' }, 'Heuristics + ML')
                ),
                React.createElement('div', { className: 'h-56 relative' },
                  React.createElement('canvas', { id: 'severityChart' })
                )
              )
            ),
            React.createElement('div', { className: 'grid grid-cols-1 lg:grid-cols-2 gap-6' },
              React.createElement('div', { className: 'glass-panel p-5 space-y-3' },
                React.createElement('div', { className: 'flex justify-between items-center' },
                  React.createElement('h3', { className: 'text-sm font-semibold text-slate-200' }, 'âš¡ Detected Threats'),
                  React.createElement('button', { onClick: () => setActiveTab('threats'), className: 'text-xs text-cyan-400 hover:underline' }, 'View All â†’')
                ),
                React.createElement('div', { className: 'space-y-2 max-h-72 overflow-y-auto' },
                  threats.slice(0, 6).map((t, i) => (
                    React.createElement('div', { key: t.id || i, className: 'p-2.5 rounded bg-slate-900/60 border border-slate-800 text-xs flex justify-between items-center' },
                      React.createElement('div', null,
                        React.createElement('div', { className: 'flex items-center space-x-2' },
                          React.createElement('span', { className: `px-2 py-0.5 rounded text-[10px] font-mono font-bold badge-${t.severity}` }, t.severity),
                          React.createElement('span', { className: 'font-semibold text-slate-200' }, t.threatType)
                        ),
                        React.createElement('p', { className: 'text-[11px] text-slate-400 mt-1 line-clamp-1' }, t.description)
                      ),
                      React.createElement('div', { className: 'text-right font-mono text-[10px] text-slate-400 shrink-0 ml-3' },
                        React.createElement('div', null, t.sourceIp),
                        React.createElement('div', { className: 'text-slate-500' }, t.detectionSource)
                      )
                    )
                  ))
                )
              ),
              React.createElement('div', { className: 'glass-panel p-5 space-y-3' },
                React.createElement('div', { className: 'flex justify-between items-center' },
                  React.createElement('h3', { className: 'text-sm font-semibold text-slate-200' }, 'ðŸ¯ Honeypot Interaction Stream'),
                  React.createElement('button', { onClick: () => setActiveTab('honeypots'), className: 'text-xs text-cyan-400 hover:underline' }, 'View Decoys â†’')
                ),
                React.createElement('div', { className: 'space-y-2 max-h-72 overflow-y-auto' },
                  honeypotAttacks.slice(0, 6).map((a, i) => (
                    React.createElement('div', { key: a.id || i, className: 'p-2.5 rounded bg-slate-900/60 border border-slate-800 text-xs flex justify-between items-center' },
                      React.createElement('div', null,
                        React.createElement('div', { className: 'flex items-center space-x-2' },
                          React.createElement('span', { className: 'px-2 py-0.5 rounded text-[10px] font-mono bg-purple-900/50 text-purple-300 border border-purple-700/50' }, a.honeypotType || 'DECOY'),
                          React.createElement('span', { className: 'font-mono text-cyan-300' }, a.attackerIp)
                        ),
                        React.createElement('p', { className: 'text-[11px] text-slate-400 font-mono mt-1 line-clamp-1' }, a.commandExecuted || a.payload)
                      ),
                      React.createElement('div', { className: 'text-right font-mono text-[10px] text-slate-500 shrink-0 ml-3' },
                        React.createElement('div', null, `Port ${a.attackerPort || 22}`),
                        React.createElement('div', null, new Date(a.attackTime).toLocaleTimeString())
                      )
                    )
                  ))
                )
              )
            )
          )
        ),

        // ML BENCHMARK & MODEL INTELLIGENCE TAB (WITH ENSEMBLE FOCUS & DATASET SWITCHER)
        activeTab === 'ml' && (
          React.createElement('div', { className: 'space-y-6' },
            // Dataset & Model Switcher Bar
            React.createElement('div', { className: 'glass-panel p-4 flex flex-wrap justify-between items-center gap-3 border border-cyan-500/30' },
              React.createElement('div', { className: 'flex items-center space-x-3' },
                React.createElement('span', { className: 'text-xs font-bold text-slate-200 font-mono' }, 'DATASET BENCHMARK:'),
                React.createElement('div', { className: 'inline-flex rounded-lg p-1 bg-slate-900 border border-slate-800' },
                  React.createElement('button', {
                    onClick: () => setActiveDatasetTab('UNSW_NB15'),
                    className: `text-xs px-3.5 py-1.5 rounded-md font-semibold transition flex items-center space-x-2 ${
                      activeDatasetTab === 'UNSW_NB15'
                        ? 'bg-cyan-600 text-slate-950 shadow-md'
                        : 'text-slate-400 hover:text-slate-200'
                    }`
                  },
                    React.createElement('span', null, 'ðŸ“Š'),
                    React.createElement('span', null, 'UNSW-NB15 (Real Research Dataset)')
                  ),
                  React.createElement('button', {
                    onClick: () => setActiveDatasetTab('SYNTHETIC'),
                    className: `text-xs px-3.5 py-1.5 rounded-md font-semibold transition flex items-center space-x-2 ${
                      activeDatasetTab === 'SYNTHETIC'
                        ? 'bg-cyan-600 text-slate-950 shadow-md'
                        : 'text-slate-400 hover:text-slate-200'
                    }`
                  },
                    React.createElement('span', null, 'ðŸ§ª'),
                    React.createElement('span', null, 'Synthetic Flow (Demo/Dev)')
                  )
                )
              ),
              React.createElement('div', { className: 'flex items-center space-x-3' },
                React.createElement('span', { className: 'text-xs text-slate-300 font-mono' }, 'Active Model:'),
                React.createElement('select', {
                  value: selectedModelType,
                  onChange: (e) => handleModelSelect(e.target.value),
                  className: 'bg-slate-900 text-xs px-3 py-2 rounded border border-cyan-500/50 text-cyan-300 font-mono font-bold focus:outline-none'
                },
                  React.createElement('optgroup', { label: 'ðŸŒ² Ensemble Learning Models (Primary Focus)' },
                    React.createElement('option', { value: 'XGBOOST' }, 'âš¡ XGBoost (Gradient Boosting)'),
                    React.createElement('option', { value: 'RANDOM_FOREST' }, 'ðŸŒ² Random Forest (Bagging)'),
                    React.createElement('option', { value: 'RF_XGB_ENSEMBLE' }, 'ðŸ¤ RF + XGBoost Combined Ensemble (Soft Voting)')
                  ),
                  React.createElement('optgroup', { label: 'ðŸ“ˆ Individual Baseline Models (Reference)' },
                    React.createElement('option', { value: 'DECISION_TREE' }, 'ðŸŒ¿ Decision Tree (CART)'),
                    React.createElement('option', { value: 'SVM' }, 'ðŸŽ¯ Support Vector Machine (RBF)'),
                    React.createElement('option', { value: 'MLP' }, 'ðŸ§  MLP Neural Network')
                  )
                )
              )
            ),

            // Metrics Summary Cards
            React.createElement('div', { className: 'grid grid-cols-1 md:grid-cols-3 gap-4' },
              React.createElement('div', { className: 'glass-panel p-4 border border-amber-500/40' },
                React.createElement('div', { className: 'text-[11px] font-mono text-amber-400 font-bold mb-1' }, 'ðŸ† HIGHEST RANKED MODEL'),
                React.createElement('div', { className: 'text-xl font-bold text-slate-100' }, mlBenchmark?.best_model?.model_name || 'XGBoost'),
                React.createElement('div', { className: 'text-xs font-mono text-slate-400 mt-1 flex space-x-3' },
                  React.createElement('span', null, 'F1-Score: ', React.createElement('strong', { className: 'text-emerald-400' }, mlBenchmark?.best_model?.f1_score || '0.9707')),
                  React.createElement('span', null, 'Recall: ', React.createElement('strong', { className: 'text-cyan-400' }, mlBenchmark?.best_model?.recall || '0.9628'))
                )
              ),
              React.createElement('div', { className: 'glass-panel p-4' },
                React.createElement('div', { className: 'text-[11px] font-mono text-slate-400 mb-1' },
                  activeDatasetTab === 'UNSW_NB15' ? 'DATASET: UNSW-NB15 (Real Literature)' : 'DATASET: synthetic_traffic.csv'
                ),
                React.createElement('div', { className: 'text-lg font-bold text-slate-200' },
                  activeDatasetTab === 'UNSW_NB15' ? '82,332 Full Records (42 Features)' : '1,000 Flow Records (4 Features)'
                ),
                React.createElement('div', { className: 'text-xs text-slate-400 font-mono mt-1' },
                  activeDatasetTab === 'UNSW_NB15'
                    ? '45,332 Attacks (55.1%) | 37,000 Normal (44.9%)'
                    : '494 Attacks (49.4%) | 506 Normal (50.6%)'
                )
              ),
              React.createElement('div', { className: 'glass-panel p-4' },
                React.createElement('div', { className: 'text-[11px] font-mono text-slate-400 mb-1' }, 'ENSEMBLE PARADIGM COMPARISON'),
                React.createElement('div', { className: 'text-sm font-bold text-cyan-300' }, 'Bagging vs. Boosting vs. Fusion'),
                React.createElement('div', { className: 'text-[11px] text-slate-400 mt-1' },
                  'Evaluates variance reduction (RF), bias-variance optimization (XGBoost), and soft-voting fusion.'
                )
              )
            ),

            // UNSW-NB15 Attack Categories Breakdown Badge Bar
            activeDatasetTab === 'UNSW_NB15' && (
              React.createElement('div', { className: 'glass-panel p-4 space-y-2 border border-slate-800' },
                React.createElement('div', { className: 'flex justify-between items-center' },
                  React.createElement('h4', { className: 'text-xs font-bold font-mono text-slate-300 uppercase' }, 'ðŸ›¡ï¸ UNSW-NB15 Multi-Class Attack Categories'),
                  React.createElement('span', { className: 'text-[11px] font-mono text-cyan-400' }, '9 Attack Types + Normal')
                ),
                React.createElement('div', { className: 'flex flex-wrap gap-2 text-xs font-mono' },
                  [
                    { name: 'Normal', count: '37,000', color: 'bg-emerald-950 text-emerald-300 border-emerald-800' },
                    { name: 'Generic', count: '18,871', color: 'bg-cyan-950 text-cyan-300 border-cyan-800' },
                    { name: 'Exploits', count: '11,132', color: 'bg-red-950 text-red-300 border-red-800' },
                    { name: 'Fuzzers', count: '6,062', color: 'bg-amber-950 text-amber-300 border-amber-800' },
                    { name: 'DoS', count: '4,089', color: 'bg-rose-950 text-rose-300 border-rose-800' },
                    { name: 'Reconnaissance', count: '3,496', color: 'bg-purple-950 text-purple-300 border-purple-800' },
                    { name: 'Analysis', count: '677', color: 'bg-indigo-950 text-indigo-300 border-indigo-800' },
                    { name: 'Backdoor', count: '583', color: 'bg-orange-950 text-orange-300 border-orange-800' },
                    { name: 'Shellcode', count: '378', color: 'bg-pink-950 text-pink-300 border-pink-800' },
                    { name: 'Worms', count: '44', color: 'bg-red-900 text-red-200 border-red-600' }
                  ].map((cat, i) => (
                    React.createElement('span', { key: i, className: `px-2.5 py-1 rounded border text-[11px] ${cat.color}` },
                      `${cat.name}: ${cat.count}`
                    )
                  ))
                )
              )
            ),

            // Comparison Table
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'p-4 border-b border-cyber-border flex justify-between items-center' },
                React.createElement('h3', { className: 'text-sm font-bold text-slate-200' },
                  `Ensemble & Baseline Comparison (${activeDatasetTab === 'UNSW_NB15' ? 'UNSW-NB15 Benchmark' : 'Synthetic Flow'})`
                ),
                React.createElement('span', { className: 'text-xs font-mono text-cyan-400' }, 'Live API Data')
              ),
              React.createElement('div', { className: 'overflow-x-auto' },
                React.createElement('table', { className: 'w-full text-left text-xs' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase font-mono border-b border-cyber-border' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'Model Architecture'),
                      React.createElement('th', { className: 'p-3' }, 'Category'),
                      React.createElement('th', { className: 'p-3' }, 'Accuracy'),
                      React.createElement('th', { className: 'p-3' }, 'Precision'),
                      React.createElement('th', { className: 'p-3' }, 'Recall (Attack Catch)'),
                      React.createElement('th', { className: 'p-3' }, 'F1-Score'),
                      React.createElement('th', { className: 'p-3' }, 'Train Time'),
                      React.createElement('th', { className: 'p-3' }, 'Inference Latency'),
                      React.createElement('th', { className: 'p-3' }, 'Status')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60 font-mono text-xs' },
                    mlBenchmark?.models ? (
                      Object.entries(mlBenchmark.models).map(([key, m]) => (
                        React.createElement('tr', {
                          key: key,
                          className: `transition ${selectedModelType === key ? 'bg-cyan-950/40 font-semibold' : 'hover:bg-slate-800/30'}`
                        },
                          React.createElement('td', { className: 'p-3 font-sans' },
                            React.createElement('div', { className: 'text-slate-200 font-bold' }, m.model_name),
                            React.createElement('div', { className: 'text-[10px] text-slate-400 font-mono' }, m.description || key)
                          ),
                          React.createElement('td', { className: 'p-3 font-mono text-[11px] text-cyan-400' }, m.category || 'Classifier'),
                          React.createElement('td', { className: 'p-3 text-slate-200' }, `${(m.accuracy * 100).toFixed(1)}%`),
                          React.createElement('td', { className: 'p-3 text-slate-200' }, `${(m.precision * 100).toFixed(1)}%`),
                          React.createElement('td', { className: 'p-3 text-cyan-300 font-bold' }, `${(m.recall * 100).toFixed(1)}%`),
                          React.createElement('td', { className: 'p-3 text-emerald-400 font-bold' }, m.f1_score?.toFixed(4)),
                          React.createElement('td', { className: 'p-3 text-slate-400' }, `${m.training_time_seconds?.toFixed(3)}s`),
                          React.createElement('td', { className: 'p-3 text-amber-300' }, `${m.inference_latency_ms?.toFixed(3)} ms`),
                          React.createElement('td', { className: 'p-3' },
                            selectedModelType === key
                              ? React.createElement('span', { className: 'px-2 py-0.5 rounded text-[10px] bg-emerald-950 text-emerald-300 border border-emerald-700' }, 'â— ACTIVE')
                              : React.createElement('button', {
                                  onClick: () => handleModelSelect(key),
                                  className: 'text-[11px] px-2 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700'
                                }, 'Select')
                          )
                        )
                      ))
                    ) : (
                      React.createElement('tr', null,
                        React.createElement('td', { colSpan: 9, className: 'p-4 text-center text-slate-400' }, 'Loading ML benchmark metrics...')
                      )
                    )
                  )
                )
              )
            ),

            // Real-Time Flow Predictor Form
            React.createElement('div', { className: 'glass-panel p-5 space-y-4 border border-slate-800' },
              React.createElement('div', { className: 'flex justify-between items-center border-b border-slate-800 pb-3' },
                React.createElement('div', null,
                  React.createElement('h3', { className: 'text-sm font-bold text-slate-100 flex items-center space-x-2' },
                    React.createElement('span', null, 'âš¡'),
                    React.createElement('span', null, 'Real-Time Flow Evaluation Playground')
                  ),
                  React.createElement('p', { className: 'text-xs text-slate-400' }, 'Test packet flow parameters to verify live inference and confidence scoring.')
                ),
                React.createElement('span', { className: 'text-xs font-mono text-cyan-400 bg-cyan-950/60 px-2.5 py-1 rounded border border-cyan-800' },
                  `Active: ${selectedModelType}`
                )
              ),
              React.createElement('form', { onSubmit: handleMlPredict, className: 'grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 text-xs' },
                React.createElement('div', null,
                  React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Packet Size (Bytes)'),
                  React.createElement('input', {
                    type: 'number',
                    required: true,
                    value: mlPacketInput.packet_size,
                    onChange: (e) => setMlPacketInput({ ...mlPacketInput, packet_size: parseInt(e.target.value) || 0 }),
                    className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                  })
                ),
                React.createElement('div', null,
                  React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Transport Protocol'),
                  React.createElement('select', {
                    value: mlPacketInput.protocol,
                    onChange: (e) => setMlPacketInput({ ...mlPacketInput, protocol: e.target.value }),
                    className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                  },
                    React.createElement('option', { value: 'TCP' }, 'TCP (6)'),
                    React.createElement('option', { value: 'UDP' }, 'UDP (17)'),
                    React.createElement('option', { value: 'ICMP' }, 'ICMP (1)')
                  )
                ),
                React.createElement('div', null,
                  React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Connection Duration (s)'),
                  React.createElement('input', {
                    type: 'number',
                    step: '0.01',
                    required: true,
                    value: mlPacketInput.duration,
                    onChange: (e) => setMlPacketInput({ ...mlPacketInput, duration: parseFloat(e.target.value) || 0 }),
                    className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                  })
                ),
                React.createElement('div', null,
                  React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Frequency (pkts/30s)'),
                  React.createElement('input', {
                    type: 'number',
                    required: true,
                    value: mlPacketInput.frequency,
                    onChange: (e) => setMlPacketInput({ ...mlPacketInput, frequency: parseInt(e.target.value) || 0 }),
                    className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                  })
                ),
                React.createElement('div', { className: 'flex items-end' },
                  React.createElement('button', {
                    type: 'submit',
                    disabled: mlPredicting,
                    className: 'w-full py-2 rounded bg-gradient-to-r from-cyan-500 to-blue-600 text-slate-950 font-bold hover:opacity-90 transition'
                  }, mlPredicting ? 'Evaluating...' : 'Evaluate Packet')
                )
              ),

              mlPredictionResult && (
                React.createElement('div', { className: 'p-4 rounded bg-slate-900/90 border border-slate-800 flex flex-wrap justify-between items-center gap-4 mt-3' },
                  React.createElement('div', { className: 'flex items-center space-x-3' },
                    React.createElement('span', {
                      className: `px-3 py-1 rounded text-xs font-mono font-bold ${
                        mlPredictionResult.label === 'ATTACK'
                          ? 'bg-red-950 text-red-300 border border-red-700'
                          : 'bg-emerald-950 text-emerald-300 border border-emerald-700'
                      }`
                    }, mlPredictionResult.label),
                    React.createElement('span', { className: 'text-xs text-slate-300' },
                      'Severity: ', React.createElement('strong', { className: mlPredictionResult.severity === 'HIGH' || mlPredictionResult.severity === 'CRITICAL' ? 'text-red-400' : 'text-emerald-400' }, mlPredictionResult.severity)
                    ),
                    React.createElement('span', { className: 'text-xs text-slate-300 font-mono' },
                      'Confidence: ', React.createElement('strong', { className: 'text-cyan-300' }, `${(mlPredictionResult.confidence * 100).toFixed(1)}%`)
                    )
                  ),
                  React.createElement('div', { className: 'text-xs font-mono text-slate-400' },
                    `Model: ${mlPredictionResult.model_used} | Dataset: ${mlPredictionResult.dataset_used}`
                  )
                )
              )
            )
          )
        ),

        // Network Tab
        activeTab === 'network' && (
          React.createElement('div', { className: 'space-y-4' },
            React.createElement('div', { className: 'flex justify-between items-center glass-panel p-4' },
              React.createElement('div', null,
                React.createElement('h2', { className: 'text-base font-bold text-slate-100' }, 'Live Network Packet Sniffer'),
                React.createElement('p', { className: 'text-xs text-slate-400' }, 'Pcap4J Interface Streamer & Anomaly Ingestion Pipeline')
              ),
              React.createElement('button', { onClick: triggerPortScanSim, className: 'text-xs px-3 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-semibold transition' }, 'Generate Traffic Burst')
            ),
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'overflow-x-auto max-h-[600px]' },
                React.createElement('table', { className: 'w-full text-left text-xs' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase font-mono border-b border-cyber-border sticky top-0' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'Captured At'),
                      React.createElement('th', { className: 'p-3' }, 'Source IP : Port'),
                      React.createElement('th', { className: 'p-3' }, 'Destination IP : Port'),
                      React.createElement('th', { className: 'p-3' }, 'Protocol'),
                      React.createElement('th', { className: 'p-3' }, 'Packet Size'),
                      React.createElement('th', { className: 'p-3' }, 'Flags'),
                      React.createElement('th', { className: 'p-3' }, 'Status')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60 font-mono text-[11px]' },
                    networkEvents.map((e, idx) => (
                      React.createElement('tr', { key: e.id || idx, className: 'hover:bg-slate-800/30 transition' },
                        React.createElement('td', { className: 'p-3 text-slate-400' }, new Date(e.capturedAt).toLocaleTimeString()),
                        React.createElement('td', { className: 'p-3 text-cyan-300' }, `${e.sourceIp}:${e.sourcePort || '-'}`),
                        React.createElement('td', { className: 'p-3 text-slate-300' }, `${e.destinationIp}:${e.destinationPort || '-'}`),
                        React.createElement('td', { className: 'p-3 font-bold text-amber-300' }, e.protocol),
                        React.createElement('td', { className: 'p-3 text-slate-400' }, `${e.packetSize} B`),
                        React.createElement('td', { className: 'p-3 text-slate-500' }, e.flags || 'NONE'),
                        React.createElement('td', { className: 'p-3 text-emerald-400' }, e.status || 'Captured')
                      )
                    ))
                  )
                )
              )
            )
          )
        ),

        // Threats Tab
        activeTab === 'threats' && (
          React.createElement('div', { className: 'space-y-6' },
            React.createElement('div', { className: 'glass-panel p-4 flex flex-wrap items-center gap-3' },
              React.createElement('span', { className: 'text-xs font-semibold text-slate-300' }, 'IP Reputation Inspector:'),
              React.createElement('input', {
                type: 'text',
                placeholder: 'Enter IP (e.g. 185.220.101.5)',
                value: ipQuery,
                onChange: (e) => setIpQuery(e.target.value),
                className: 'bg-slate-900 text-xs px-3 py-1.5 rounded border border-slate-700 text-slate-200 w-64 focus:outline-none focus:border-cyan-400'
              }),
              React.createElement('button', { onClick: triggerIpAnalyze, className: 'text-xs px-3 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-semibold transition' }, 'Analyze IP'),
              ipAnalysis && (
                React.createElement('div', { className: 'flex items-center space-x-3 ml-auto text-xs font-mono bg-slate-900/80 px-3 py-1.5 rounded border border-slate-700' },
                  React.createElement('span', null, 'IP: ', React.createElement('strong', { className: 'text-cyan-300' }, ipAnalysis.ipAddress)),
                  React.createElement('span', null, 'Reputation: ', React.createElement('strong', { className: ipAnalysis.reputation === 'MALICIOUS' ? 'text-red-400' : 'text-emerald-400' }, ipAnalysis.reputation)),
                  React.createElement('span', null, 'Threats Logged: ', React.createElement('strong', null, ipAnalysis.threatCount))
                )
              )
            ),
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'p-4 border-b border-cyber-border flex justify-between items-center' },
                React.createElement('h3', { className: 'text-sm font-bold text-slate-200' }, 'Threat Alerts & Anomaly Detections'),
                React.createElement('span', { className: 'text-xs font-mono text-slate-400' }, `${threats.length} Recorded`)
              ),
              React.createElement('div', { className: 'overflow-x-auto max-h-[550px]' },
                React.createElement('table', { className: 'w-full text-left text-xs' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase font-mono border-b border-cyber-border sticky top-0' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'Detected At'),
                      React.createElement('th', { className: 'p-3' }, 'Severity'),
                      React.createElement('th', { className: 'p-3' }, 'Threat Type'),
                      React.createElement('th', { className: 'p-3' }, 'Source IP'),
                      React.createElement('th', { className: 'p-3' }, 'Description'),
                      React.createElement('th', { className: 'p-3' }, 'Engine Source')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60 text-xs' },
                    threats.map((t, idx) => (
                      React.createElement('tr', { key: t.id || idx, className: 'hover:bg-slate-800/30 transition' },
                        React.createElement('td', { className: 'p-3 font-mono text-slate-400' }, new Date(t.detectedAt).toLocaleTimeString()),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('span', { className: `px-2 py-0.5 rounded text-[10px] font-mono font-bold badge-${t.severity}` }, t.severity)
                        ),
                        React.createElement('td', { className: 'p-3 font-semibold text-slate-200' }, t.threatType),
                        React.createElement('td', { className: 'p-3 font-mono text-cyan-300' }, t.sourceIp),
                        React.createElement('td', { className: 'p-3 text-slate-300 max-w-md' }, t.description),
                        React.createElement('td', { className: 'p-3 font-mono text-[11px] text-slate-400' }, t.detectionSource)
                      )
                    ))
                  )
                )
              )
            )
          )
        ),

        // Incidents Tab
        activeTab === 'incidents' && (
          React.createElement('div', { className: 'space-y-4' },
            React.createElement('div', { className: 'flex justify-between items-center glass-panel p-4' },
              React.createElement('div', null,
                React.createElement('h2', { className: 'text-base font-bold text-slate-100' }, 'SOC Incident Management'),
                React.createElement('p', { className: 'text-xs text-slate-400' }, 'Triage, Assignment, and Lifecycle Tracking')
              ),
              React.createElement('button', { onClick: () => setNewIncidentModal(true), className: 'text-xs px-3.5 py-2 rounded bg-gradient-to-r from-red-600 to-rose-700 text-white font-semibold shadow-lg shadow-red-600/20 hover:opacity-90 transition' }, '+ Create Incident')
            ),
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'overflow-x-auto max-h-[550px]' },
                React.createElement('table', { className: 'w-full text-left text-xs' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase font-mono border-b border-cyber-border sticky top-0' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'Created At'),
                      React.createElement('th', { className: 'p-3' }, 'Title & Description'),
                      React.createElement('th', { className: 'p-3' }, 'Severity'),
                      React.createElement('th', { className: 'p-3' }, 'Status'),
                      React.createElement('th', { className: 'p-3' }, 'Source IP'),
                      React.createElement('th', { className: 'p-3' }, 'Assigned Analyst'),
                      React.createElement('th', { className: 'p-3' }, 'Action')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60 text-xs' },
                    incidents.map((inc, idx) => (
                      React.createElement('tr', { key: inc.id || idx, className: 'hover:bg-slate-800/30 transition' },
                        React.createElement('td', { className: 'p-3 font-mono text-slate-400' }, new Date(inc.createdAt).toLocaleDateString()),
                        React.createElement('td', { className: 'p-3 max-w-sm' },
                          React.createElement('div', { className: 'font-semibold text-slate-200' }, inc.title),
                          React.createElement('div', { className: 'text-[11px] text-slate-400 line-clamp-1' }, inc.description)
                        ),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('span', { className: `px-2 py-0.5 rounded text-[10px] font-mono font-bold badge-${inc.severity}` }, inc.severity)
                        ),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('span', { className: `px-2 py-0.5 rounded text-[10px] font-mono status-${inc.status}` }, inc.status)
                        ),
                        React.createElement('td', { className: 'p-3 font-mono text-cyan-300' }, inc.sourceIp || 'N/A'),
                        React.createElement('td', { className: 'p-3 text-slate-300' }, inc.assignedAnalystName || 'Unassigned'),
                        React.createElement('td', { className: 'p-3' },
                          inc.status !== 'RESOLVED' && inc.status !== 'CLOSED' && (
                            React.createElement('button', { onClick: () => handleResolveIncident(inc.id), className: 'text-[11px] px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-slate-950 font-semibold transition' }, 'Resolve')
                          )
                        )
                      )
                    ))
                  )
                )
              )
            )
          )
        ),

        // Honeypots Tab
        activeTab === 'honeypots' && (
          React.createElement('div', { className: 'space-y-6' },
            React.createElement('div', { className: 'flex justify-between items-center glass-panel p-4' },
              React.createElement('div', null,
                React.createElement('h2', { className: 'text-base font-bold text-slate-100' }, 'Defensive Honeypot Traps'),
                React.createElement('p', { className: 'text-xs text-slate-400' }, 'Multi-Protocol Deception Sensors (SSH, HTTP, FTP, SMTP, TELNET, RDP)')
              ),
              React.createElement('button', { onClick: () => setNewHoneypotModal(true), className: 'text-xs px-3.5 py-2 rounded bg-purple-600 hover:bg-purple-500 text-white font-semibold transition' }, '+ Deploy New Decoy')
            ),
            React.createElement('div', { className: 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4' },
              honeypots.map((hp) => (
                React.createElement('div', { key: hp.id, className: 'glass-panel p-4 border border-purple-500/30 space-y-3 relative overflow-hidden' },
                  React.createElement('div', { className: 'flex justify-between items-center' },
                    React.createElement('span', { className: 'px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-purple-950 text-purple-300 border border-purple-800' }, hp.type),
                    React.createElement('span', { className: `text-[10px] font-mono font-semibold ${hp.status === 'ATTACKED' ? 'text-amber-400' : 'text-emerald-400'}` }, `â— ${hp.status}`)
                  ),
                  React.createElement('div', null,
                    React.createElement('h4', { className: 'font-bold text-slate-200 text-sm' }, hp.name),
                    React.createElement('p', { className: 'text-xs font-mono text-slate-400 mt-0.5' }, 'Port: ', React.createElement('strong', { className: 'text-cyan-400' }, hp.port))
                  ),
                  React.createElement('div', { className: 'text-xs font-mono text-slate-300 bg-slate-900/60 p-2 rounded flex justify-between' },
                    React.createElement('span', null, 'Total Attacks:'),
                    React.createElement('span', { className: 'font-bold text-purple-300' }, hp.totalAttacks)
                  ),
                  React.createElement('button', { onClick: () => triggerHoneypotSim(hp.id), className: 'w-full text-xs py-1.5 rounded bg-purple-600/20 hover:bg-purple-600/40 text-purple-300 border border-purple-500/40 transition' }, 'Simulate Attacker Probe')
                )
              ))
            ),
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'p-4 border-b border-cyber-border' },
                React.createElement('h3', { className: 'text-sm font-bold text-slate-200' }, 'Recent Honeypot Attacker Payload Logs')
              ),
              React.createElement('div', { className: 'overflow-x-auto max-h-[400px]' },
                React.createElement('table', { className: 'w-full text-left text-xs font-mono' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase border-b border-cyber-border sticky top-0' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'Timestamp'),
                      React.createElement('th', { className: 'p-3' }, 'Honeypot'),
                      React.createElement('th', { className: 'p-3' }, 'Attacker IP : Port'),
                      React.createElement('th', { className: 'p-3' }, 'Executed Command / Payload'),
                      React.createElement('th', { className: 'p-3' }, 'Severity')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60 text-xs' },
                    honeypotAttacks.map((att, idx) => (
                      React.createElement('tr', { key: att.id || idx, className: 'hover:bg-slate-800/30 transition' },
                        React.createElement('td', { className: 'p-3 text-slate-400' }, new Date(att.attackTime).toLocaleTimeString()),
                        React.createElement('td', { className: 'p-3 text-purple-300 font-semibold' }, `${att.honeypotName} (${att.honeypotType})`),
                        React.createElement('td', { className: 'p-3 text-cyan-300' }, `${att.attackerIp}:${att.attackerPort || 22}`),
                        React.createElement('td', { className: 'p-3 text-slate-200' }, att.commandExecuted || att.payload),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('span', { className: 'px-2 py-0.5 rounded text-[10px] badge-HIGH font-bold' }, att.severity)
                        )
                      )
                    ))
                  )
                )
              )
            )
          )
        ),

        // Vulnerabilities Tab
        activeTab === 'vulnerabilities' && (
          React.createElement('div', { className: 'space-y-6' },
            React.createElement('div', { className: 'glass-panel p-4 space-y-3' },
              React.createElement('h3', { className: 'text-sm font-bold text-slate-200' }, 'Live NIST National Vulnerability Database (NVD) Scanner'),
              React.createElement('div', { className: 'flex gap-2' },
                React.createElement('input', {
                  type: 'text',
                  value: nvdQuery,
                  onChange: (e) => setNvdQuery(e.target.value),
                  placeholder: 'Enter software (e.g. Apache, Log4j, OpenSSH)...',
                  className: 'bg-slate-900 text-xs px-3 py-2 rounded border border-slate-700 text-slate-200 flex-1 focus:outline-none focus:border-cyan-400'
                }),
                React.createElement('button', { onClick: triggerNvdScan, disabled: nvdLoading, className: 'text-xs px-4 py-2 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-semibold transition' }, nvdLoading ? 'Querying NVD...' : 'Scan CVEs')
              ),
              nvdResults.length > 0 && (
                React.createElement('div', { className: 'grid grid-cols-1 md:grid-cols-2 gap-3 mt-3' },
                  nvdResults.map((r, i) => (
                    React.createElement('div', { key: i, className: 'p-3 rounded bg-slate-900/90 border border-slate-800 text-xs space-y-1' },
                      React.createElement('div', { className: 'flex justify-between items-center font-mono' },
                        React.createElement('strong', { className: 'text-cyan-300' }, r.cveId),
                        React.createElement('span', { className: `px-2 py-0.5 rounded text-[10px] font-bold badge-${r.severity}` }, `${r.severity} (${r.cvssScore ? 'CVSS ' + r.cvssScore : 'N/A'})`)
                      ),
                      React.createElement('p', { className: 'text-slate-300 text-[11px] line-clamp-2' }, r.description)
                    )
                  ))
                )
              )
            ),
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'p-4 border-b border-cyber-border' },
                React.createElement('h3', { className: 'text-sm font-bold text-slate-200' }, 'Monitored Infrastructure Assets')
              ),
              React.createElement('div', { className: 'overflow-x-auto' },
                React.createElement('table', { className: 'w-full text-left text-xs' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase font-mono border-b border-cyber-border' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'Asset Name'),
                      React.createElement('th', { className: 'p-3' }, 'IP Address'),
                      React.createElement('th', { className: 'p-3' }, 'Hostname'),
                      React.createElement('th', { className: 'p-3' }, 'Operating System'),
                      React.createElement('th', { className: 'p-3' }, 'Asset Type'),
                      React.createElement('th', { className: 'p-3' }, 'Criticality')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60' },
                    assets.map((a, idx) => (
                      React.createElement('tr', { key: a.id || idx, className: 'hover:bg-slate-800/30' },
                        React.createElement('td', { className: 'p-3 font-semibold text-slate-200' }, a.name),
                        React.createElement('td', { className: 'p-3 font-mono text-cyan-300' }, a.ipAddress),
                        React.createElement('td', { className: 'p-3 text-slate-400' }, a.hostname || '-'),
                        React.createElement('td', { className: 'p-3 text-slate-300' }, a.os || '-'),
                        React.createElement('td', { className: 'p-3 text-slate-300' }, a.assetType || 'Server'),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('span', { className: `px-2 py-0.5 rounded text-[10px] font-mono badge-${a.criticality}` }, a.criticality)
                        )
                      )
                    ))
                  )
                )
              )
            ),
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'p-4 border-b border-cyber-border' },
                React.createElement('h3', { className: 'text-sm font-bold text-slate-200' }, 'Tracked Vulnerabilities')
              ),
              React.createElement('div', { className: 'overflow-x-auto' },
                React.createElement('table', { className: 'w-full text-left text-xs' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase font-mono border-b border-cyber-border' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'CVE ID'),
                      React.createElement('th', { className: 'p-3' }, 'Affected Asset'),
                      React.createElement('th', { className: 'p-3' }, 'Severity (CVSS)'),
                      React.createElement('th', { className: 'p-3' }, 'CWE Category'),
                      React.createElement('th', { className: 'p-3' }, 'Status'),
                      React.createElement('th', { className: 'p-3' }, 'Remediation Guide')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60' },
                    vulnerabilities.map((v, idx) => (
                      React.createElement('tr', { key: v.id || idx, className: 'hover:bg-slate-800/30' },
                        React.createElement('td', { className: 'p-3 font-mono font-bold text-cyan-300' }, v.cveId),
                        React.createElement('td', { className: 'p-3 text-slate-200' }, v.assetName),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('span', { className: `px-2 py-0.5 rounded text-[10px] font-mono font-bold badge-${v.severity}` }, `${v.severity} (${v.cvssScore})`)
                        ),
                        React.createElement('td', { className: 'p-3 text-slate-400 font-mono text-[11px]' }, v.cweCategory || '-'),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('span', { className: 'px-2 py-0.5 rounded text-[10px] font-mono bg-slate-800 text-slate-300' }, v.status)
                        ),
                        React.createElement('td', { className: 'p-3 text-slate-300 max-w-xs line-clamp-1' }, v.remediation || 'Upgrade software package.')
                      )
                    ))
                  )
                )
              )
            )
          )
        ),

        // Reports Tab
        activeTab === 'reports' && (
          React.createElement('div', { className: 'space-y-6' },
            React.createElement('div', { className: 'glass-panel p-4 flex flex-wrap justify-between items-center gap-4' },
              React.createElement('div', null,
                React.createElement('h2', { className: 'text-base font-bold text-slate-100' }, 'Security Reports & Compliance Audits'),
                React.createElement('p', { className: 'text-xs text-slate-400' }, 'Generate Executive Summaries and Threat Reports')
              ),
              React.createElement('div', { className: 'flex items-center space-x-3' },
                React.createElement('select', {
                  value: reportTypeSelect,
                  onChange: (e) => setReportTypeSelect(e.target.value),
                  className: 'bg-slate-900 text-xs px-3 py-2 rounded border border-slate-700 text-slate-200'
                },
                  React.createElement('option', { value: 'DAILY_SUMMARY' }, 'Daily Security Summary'),
                  React.createElement('option', { value: 'THREAT_ANALYSIS' }, 'Threat Analysis Report'),
                  React.createElement('option', { value: 'INCIDENT_SUMMARY' }, 'Incident Response Audit'),
                  React.createElement('option', { value: 'HONEYPOT_ATTACK_REPORT' }, 'Honeypot Attack Intelligence'),
                  React.createElement('option', { value: 'VULNERABILITY_ASSESSMENT' }, 'Vulnerability Assessment')
                ),
                React.createElement('button', {
                  onClick: handleGenerateReport,
                  disabled: generatingReport,
                  className: 'text-xs px-4 py-2 rounded bg-gradient-to-r from-cyan-500 to-blue-600 text-slate-950 font-bold transition'
                }, generatingReport ? 'Generating...' : 'Generate Report')
              )
            ),
            React.createElement('div', { className: 'glass-panel overflow-hidden' },
              React.createElement('div', { className: 'p-4 border-b border-cyber-border' },
                React.createElement('h3', { className: 'text-sm font-bold text-slate-200' }, 'Generated Reports Archive')
              ),
              React.createElement('div', { className: 'overflow-x-auto' },
                React.createElement('table', { className: 'w-full text-left text-xs' },
                  React.createElement('thead', { className: 'bg-slate-900/80 text-slate-400 uppercase font-mono border-b border-cyber-border' },
                    React.createElement('tr', null,
                      React.createElement('th', { className: 'p-3' }, 'Generated At'),
                      React.createElement('th', { className: 'p-3' }, 'Report Title'),
                      React.createElement('th', { className: 'p-3' }, 'Type'),
                      React.createElement('th', { className: 'p-3' }, 'Executive Summary'),
                      React.createElement('th', { className: 'p-3' }, 'Generated By'),
                      React.createElement('th', { className: 'p-3' }, 'Export')
                    )
                  ),
                  React.createElement('tbody', { className: 'divide-y divide-slate-800/60' },
                    reports.map((r, idx) => (
                      React.createElement('tr', { key: r.id || idx, className: 'hover:bg-slate-800/30' },
                        React.createElement('td', { className: 'p-3 font-mono text-slate-400' }, new Date(r.generatedAt).toLocaleString()),
                        React.createElement('td', { className: 'p-3 font-semibold text-slate-200' }, r.title),
                        React.createElement('td', { className: 'p-3 font-mono text-cyan-400' }, r.reportType),
                        React.createElement('td', { className: 'p-3 text-slate-300 max-w-md line-clamp-1' }, r.summary),
                        React.createElement('td', { className: 'p-3 text-slate-400' }, r.generatedByName),
                        React.createElement('td', { className: 'p-3' },
                          React.createElement('a', {
                            href: `${API_BASE}/reports/${r.id}/export`,
                            download: true,
                            className: 'text-xs px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700 transition'
                          }, 'Export JSON')
                        )
                      )
                    ))
                  )
                )
              )
            )
          )
        )
      ),

      // Auth Modal
      authModalOpen && (
        React.createElement('div', { className: 'fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4' },
          React.createElement('div', { className: 'glass-panel p-6 max-w-md w-full border border-cyan-500/40 space-y-4' },
            React.createElement('div', { className: 'flex justify-between items-center border-b border-slate-800 pb-3' },
              React.createElement('h3', { className: 'text-base font-bold text-slate-100 flex items-center space-x-2' },
                React.createElement('span', null, 'ðŸ›¡ï¸'),
                React.createElement('span', null, authMode === 'login' ? 'SOC Analyst Login' : 'Register SOC Operator')
              ),
              React.createElement('button', { onClick: () => setAuthModalOpen(false), className: 'text-slate-400 hover:text-slate-200 text-lg' }, 'Ã—')
            ),
            authError && React.createElement('div', { className: 'p-2.5 rounded bg-red-950/60 border border-red-800/60 text-red-300 text-xs' }, authError),
            React.createElement('form', { onSubmit: handleAuth, className: 'space-y-3 text-xs' },
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Username'),
                React.createElement('input', {
                  type: 'text',
                  required: true,
                  placeholder: 'Enter username',
                  value: authUsername,
                  onChange: (e) => setAuthUsername(e.target.value),
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200 focus:outline-none focus:border-cyan-400'
                })
              ),
              authMode === 'register' && (
                React.createElement('div', null,
                  React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Email'),
                  React.createElement('input', {
                    type: 'email',
                    required: true,
                    placeholder: 'Enter email address',
                    value: authEmail,
                    onChange: (e) => setAuthEmail(e.target.value),
                    className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200 focus:outline-none focus:border-cyan-400'
                  })
                )
              ),
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Password'),
                React.createElement('input', {
                  type: 'password',
                  required: true,
                  placeholder: 'Enter password',
                  value: authPassword,
                  onChange: (e) => setAuthPassword(e.target.value),
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200 focus:outline-none focus:border-cyan-400'
                })
              ),
              React.createElement('button', {
                type: 'submit',
                className: 'w-full py-2.5 rounded bg-gradient-to-r from-cyan-500 to-blue-600 text-slate-950 font-bold hover:opacity-90 transition mt-4'
              }, authMode === 'login' ? 'Authenticate' : 'Create Operator Account')
            ),
            React.createElement('div', { className: 'text-center pt-2' },
              React.createElement('button', {
                onClick: () => setAuthMode(authMode === 'login' ? 'register' : 'login'),
                className: 'text-xs text-cyan-400 hover:underline'
              }, authMode === 'login' ? 'Need an account? Register here' : 'Already have credentials? Login')
            )
          )
        )
      ),

      // Create Incident Modal
      newIncidentModal && (
        React.createElement('div', { className: 'fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4' },
          React.createElement('div', { className: 'glass-panel p-6 max-w-lg w-full border border-red-500/40 space-y-4' },
            React.createElement('div', { className: 'flex justify-between items-center border-b border-slate-800 pb-3' },
              React.createElement('h3', { className: 'text-base font-bold text-slate-100' }, 'Create Security Incident'),
              React.createElement('button', { onClick: () => setNewIncidentModal(false), className: 'text-slate-400 text-lg' }, 'Ã—')
            ),
            React.createElement('form', { onSubmit: handleCreateIncident, className: 'space-y-3 text-xs' },
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Incident Title'),
                React.createElement('input', {
                  type: 'text',
                  required: true,
                  value: newIncidentData.title,
                  onChange: (e) => setNewIncidentData({ ...newIncidentData, title: e.target.value }),
                  placeholder: 'e.g. Suspected Ransomware Activity',
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                })
              ),
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Severity'),
                React.createElement('select', {
                  value: newIncidentData.severity,
                  onChange: (e) => setNewIncidentData({ ...newIncidentData, severity: e.target.value }),
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                },
                  React.createElement('option', { value: 'CRITICAL' }, 'CRITICAL'),
                  React.createElement('option', { value: 'HIGH' }, 'HIGH'),
                  React.createElement('option', { value: 'MEDIUM' }, 'MEDIUM'),
                  React.createElement('option', { value: 'LOW' }, 'LOW')
                )
              ),
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Source IP'),
                React.createElement('input', {
                  type: 'text',
                  value: newIncidentData.sourceIp,
                  onChange: (e) => setNewIncidentData({ ...newIncidentData, sourceIp: e.target.value }),
                  placeholder: 'e.g. 192.168.1.150',
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                })
              ),
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Description & Evidence'),
                React.createElement('textarea', {
                  rows: 3,
                  required: true,
                  value: newIncidentData.description,
                  onChange: (e) => setNewIncidentData({ ...newIncidentData, description: e.target.value }),
                  placeholder: 'Describe detected anomaly...',
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                })
              ),
              React.createElement('button', {
                type: 'submit',
                className: 'w-full py-2.5 rounded bg-red-600 hover:bg-red-500 text-white font-bold transition'
              }, 'Submit Incident')
            )
          )
        )
      ),

      // Deploy Honeypot Modal
      newHoneypotModal && (
        React.createElement('div', { className: 'fixed inset-0 bg-black/75 backdrop-blur-sm z-50 flex items-center justify-center p-4' },
          React.createElement('div', { className: 'glass-panel p-6 max-w-md w-full border border-purple-500/40 space-y-4' },
            React.createElement('div', { className: 'flex justify-between items-center border-b border-slate-800 pb-3' },
              React.createElement('h3', { className: 'text-base font-bold text-slate-100' }, 'Deploy Defensive Honeypot'),
              React.createElement('button', { onClick: () => setNewHoneypotModal(false), className: 'text-slate-400 text-lg' }, 'Ã—')
            ),
            React.createElement('form', { onSubmit: handleDeployHoneypot, className: 'space-y-3 text-xs' },
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Honeypot Decoy Name'),
                React.createElement('input', {
                  type: 'text',
                  required: true,
                  value: newHoneypotData.name,
                  onChange: (e) => setNewHoneypotData({ ...newHoneypotData, name: e.target.value }),
                  placeholder: 'e.g. Telnet IoT Decoy',
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                })
              ),
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Service Type'),
                React.createElement('select', {
                  value: newHoneypotData.type,
                  onChange: (e) => setNewHoneypotData({ ...newHoneypotData, type: e.target.value }),
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                },
                  React.createElement('option', { value: 'SSH' }, 'SSH (Secure Shell Decoy)'),
                  React.createElement('option', { value: 'HTTP' }, 'HTTP (Web Application Lure)'),
                  React.createElement('option', { value: 'FTP' }, 'FTP (File Transfer Decoy)'),
                  React.createElement('option', { value: 'SMTP' }, 'SMTP (Mail Relay Decoy)'),
                  React.createElement('option', { value: 'TELNET' }, 'TELNET (IoT Device Lure)'),
                  React.createElement('option', { value: 'RDP' }, 'RDP (Remote Desktop Decoy)')
                )
              ),
              React.createElement('div', null,
                React.createElement('label', { className: 'block text-slate-400 mb-1' }, 'Listen Port'),
                React.createElement('input', {
                  type: 'number',
                  required: true,
                  value: newHoneypotData.port,
                  onChange: (e) => setNewHoneypotData({ ...newHoneypotData, port: parseInt(e.target.value) }),
                  className: 'w-full bg-slate-900 px-3 py-2 rounded border border-slate-700 text-slate-200'
                })
              ),
              React.createElement('button', {
                type: 'submit',
                className: 'w-full py-2.5 rounded bg-purple-600 hover:bg-purple-500 text-white font-bold transition'
              }, 'Deploy Decoy')
            )
          )
        )
      )
    )
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(React.createElement(AegisApp));