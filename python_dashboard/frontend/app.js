// Chart initialization
Chart.defaults.color = '#7d8590';
Chart.defaults.font.family = "'Inter', sans-serif";

const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 0 },
    scales: {
        x: { display: false },
        y: { beginAtZero: true, max: 100 }
    },
    plugins: { legend: { display: false } },
    elements: {
        line: { tension: 0.4, borderWidth: 2 },
        point: { radius: 0 }
    }
};

const MAX_DATA_POINTS = 60; // 5 mins at 5s interval

let timeLabels = [];
let cpuData = [];
let memData = [];
let gpuData = [];

// Init Charts
const ctxCpu = document.getElementById('cpuChart').getContext('2d');
const cpuChart = new Chart(ctxCpu, {
    type: 'line',
    data: {
        labels: timeLabels,
        datasets: [{
            data: cpuData,
            borderColor: '#2f81f7',
            backgroundColor: 'rgba(47, 129, 247, 0.1)',
            fill: true
        }]
    },
    options: commonOptions
});

const ctxMem = document.getElementById('memChart').getContext('2d');
const memChart = new Chart(ctxMem, {
    type: 'line',
    data: {
        labels: timeLabels,
        datasets: [{
            data: memData,
            borderColor: '#d29922',
            backgroundColor: 'rgba(210, 153, 34, 0.1)',
            fill: true
        }]
    },
    options: commonOptions
});

// WebSocket Connection
const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${wsProtocol}//${window.location.host}/ws/metrics`;
let ws;

function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function connect() {
    ws = new WebSocket(wsUrl);
    
    ws.onopen = () => {
        const el = document.getElementById('connection-status');
        el.textContent = 'Connected';
        el.className = 'status connected';
    };
    
    ws.onclose = () => {
        const el = document.getElementById('connection-status');
        el.textContent = 'Disconnected';
        el.className = 'status disconnected';
        setTimeout(connect, 3000); // Reconnect
    };
    
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        updateDashboard(data);
    };
}

// Keep track of current modal application
let currentModalApp = null;
let allProcs = [];

function updateDashboard(data) {
    const sys = data.system;
    
    // Top Stats
    document.getElementById('cpu-value').textContent = sys.cpu.total.toFixed(1) + '%';
    document.getElementById('cpu-bar').style.width = sys.cpu.total + '%';
    
    document.getElementById('mem-value').textContent = sys.memory.percent.toFixed(1) + '%';
    document.getElementById('mem-bar').style.width = sys.memory.percent + '%';
    
    document.getElementById('load-value').textContent = sys.load['1m'].toFixed(2);
    document.getElementById('health-value').textContent = sys.health_score + '/100';

    // Charts
    const timeStr = new Date(data.timestamp).toLocaleTimeString();
    timeLabels.push(timeStr);
    cpuData.push(sys.cpu.total);
    memData.push(sys.memory.percent);
    
    if (timeLabels.length > MAX_DATA_POINTS) {
        timeLabels.shift();
        cpuData.shift();
        memData.shift();
    }
    
    cpuChart.update();
    memChart.update();

    // GPU Handling (Optional depending on platform)
    if (data.gpu && data.gpu.supported) {
        document.getElementById('gpu-placeholder').style.display = 'none';
        const c = document.getElementById('gpuChart');
        c.style.display = 'block';
        // Initialize GPU chart if not exist (skipped for brevity, but you get the idea)
    }

    // Process Lists
    allProcs = data.top_cpu.concat(data.top_mem); // Hacky save for modal click handler
    updateProcessList('top-cpu-list', data.top_cpu, p => p.cpu_percent.toFixed(1) + '%');
    updateProcessList('top-mem-list', data.top_mem, p => formatBytes(p.memory_rss));

    // Anomalies
    updateAnomalyPanel(data.anomaly);
    
    // If modal is open, refresh it
    if (currentModalApp) {
        const proc = allProcs.find(p => p.name === currentModalApp);
        if (proc) openModal(proc);
    }
}

function updateProcessList(elementId, procs, valFormatter) {
    const ul = document.getElementById(elementId);
    ul.innerHTML = '';
    procs.forEach((p, index) => {
        const li = document.createElement('li');
        li.innerHTML = `<span class="app-name">${index + 1}. ${p.name}</span> <span class="app-val">${valFormatter(p)}</span>`;
        li.onclick = () => openModal(p);
        ul.appendChild(li);
    });
}

function updateAnomalyPanel(anomaly) {
    const panel = document.getElementById('anomaly-content');
    if (anomaly && anomaly.detected) {
        panel.className = 'anomaly-content alert';
        panel.innerHTML = `
            <span class="anomaly-tag">${anomaly.severity}</span>
            <p><strong>App:</strong> ${anomaly.application}</p>
            <p><strong>Score:</strong> ${anomaly.score}</p>
            <p><strong>Reason:</strong> ${anomaly.reason}</p>
        `;
        // Play sound if critical
        if (anomaly.severity === 'CRITICAL' || anomaly.severity === 'HIGH') {
            const audio = document.getElementById('alert-sound');
            // Un-comment to enable audio (browsers block auto-play until interaction)
            // audio.play().catch(e => {}); 
        }
    } else {
        panel.className = 'anomaly-content normal';
        panel.innerHTML = '<p>System is operating normally.</p>';
    }
}

// Modal Logic
function openModal(proc) {
    currentModalApp = proc.name;
    document.getElementById('modal-app-name').textContent = `Application: ${proc.name}`;
    document.getElementById('modal-app-pids').textContent = proc.pids.slice(0, 5).join(', ') + (proc.pids.length > 5 ? '...' : '');
    document.getElementById('modal-app-cpu').textContent = proc.cpu_percent.toFixed(1) + '%';
    document.getElementById('modal-app-mem').textContent = formatBytes(proc.memory_rss);
    document.getElementById('modal-app-threads').textContent = proc.threads;
    document.getElementById('modal-app-read').textContent = formatBytes(proc.disk_read_bytes) + '/s';
    document.getElementById('modal-app-write').textContent = formatBytes(proc.disk_write_bytes) + '/s';
    
    document.getElementById('app-modal').classList.add('visible');
}

function closeModal() {
    currentModalApp = null;
    document.getElementById('app-modal').classList.remove('visible');
}

// Initial connection
connect();
