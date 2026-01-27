from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse
import subprocess
import asyncio

app = FastAPI()

HTML = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Système Intelligent de Monitoring de Parking</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary-color: #2563eb;
            --primary-dark: #1e40af;
            --secondary-color: #64748b;
            --success-color: #10b981;
            --warning-color: #f59e0b;
            --error-color: #ef4444;
            --background: #f8fafc;
            --surface: #ffffff;
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --border-color: #e2e8f0;
            --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
            --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
            --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            background-color: var(--background);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
            padding: 20px;
        }

        .wrapper {
            max-width: 1400px;
            margin: 0 auto;
        }

        /* Header Section */
        .header {
            background: var(--surface);
            border-radius: 12px;
            padding: 32px;
            margin-bottom: 24px;
            box-shadow: var(--shadow-md);
            border: 1px solid var(--border-color);
        }

        .header-content {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 20px;
        }

        .logo-section {
            display: flex;
            align-items: center;
            gap: 16px;
        }

        .logo {
            width: 56px;
            height: 56px;
            background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 28px;
            box-shadow: var(--shadow-md);
        }

        .title-group h1 {
            font-size: 24px;
            font-weight: 700;
            color: var(--text-primary);
            margin-bottom: 4px;
            letter-spacing: -0.5px;
        }

        .subtitle {
            font-size: 14px;
            color: var(--text-secondary);
            font-weight: 400;
        }

        .header-stats {
            display: flex;
            gap: 24px;
        }

        .stat-item {
            text-align: center;
        }

        .stat-value {
            font-size: 24px;
            font-weight: 700;
            color: var(--primary-color);
            display: block;
        }

        .stat-label {
            font-size: 12px;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 500;
        }

        /* Main Content Grid */
        .content-grid {
            display: grid;
            grid-template-columns: 1fr 350px;
            gap: 24px;
            margin-bottom: 24px;
        }

        @media (max-width: 1024px) {
            .content-grid {
                grid-template-columns: 1fr;
            }
        }

        /* Card Styles */
        .card {
            background: var(--surface);
            border-radius: 12px;
            padding: 24px;
            box-shadow: var(--shadow-md);
            border: 1px solid var(--border-color);
        }

        .card-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
            padding-bottom: 16px;
            border-bottom: 2px solid var(--border-color);
        }

        .card-title {
            font-size: 16px;
            font-weight: 600;
            color: var(--text-primary);
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .card-title-icon {
            font-size: 20px;
        }

        /* Status Badge */
        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .status-badge.disconnected {
            background: #fee2e2;
            color: #991b1b;
        }

        .status-badge.connected {
            background: #d1fae5;
            color: #065f46;
        }

        .status-badge.running {
            background: #fef3c7;
            color: #92400e;
        }

        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }

        .status-badge.disconnected .status-dot {
            background: #dc2626;
        }

        .status-badge.connected .status-dot {
            background: #10b981;
        }

        .status-badge.running .status-dot {
            background: #f59e0b;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        /* Control Panel */
        .control-panel {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
            gap: 12px;
        }

        .btn {
            padding: 12px 20px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            box-shadow: var(--shadow-sm);
            font-family: inherit;
        }

        .btn:active {
            transform: translateY(1px);
        }

        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none !important;
        }

        .btn-primary {
            background: var(--primary-color);
            color: white;
        }

        .btn-primary:hover:not(:disabled) {
            background: var(--primary-dark);
            box-shadow: var(--shadow-md);
        }

        .btn-danger {
            background: var(--error-color);
            color: white;
        }

        .btn-danger:hover:not(:disabled) {
            background: #dc2626;
            box-shadow: var(--shadow-md);
        }

        .btn-secondary {
            background: var(--secondary-color);
            color: white;
        }

        .btn-secondary:hover:not(:disabled) {
            background: #475569;
            box-shadow: var(--shadow-md);
        }

        /* Console/Terminal */
        .terminal {
            background: #0f172a;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: var(--shadow-lg);
            border: 1px solid #1e293b;
        }

        .terminal-header {
            background: #1e293b;
            padding: 12px 16px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid #334155;
        }

        .terminal-title {
            font-size: 12px;
            font-weight: 600;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .terminal-controls {
            display: flex;
            gap: 6px;
        }

        .terminal-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
        }

        .terminal-dot.red { background: #ef4444; }
        .terminal-dot.yellow { background: #f59e0b; }
        .terminal-dot.green { background: #10b981; }

        .terminal-body {
            padding: 16px;
            height: 450px;
            overflow-y: auto;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 13px;
            line-height: 1.7;
            color: #e2e8f0;
        }

        .terminal-body::-webkit-scrollbar {
            width: 8px;
        }

        .terminal-body::-webkit-scrollbar-track {
            background: #1e293b;
        }

        .terminal-body::-webkit-scrollbar-thumb {
            background: #475569;
            border-radius: 4px;
        }

        .terminal-body::-webkit-scrollbar-thumb:hover {
            background: #64748b;
        }

        .log-entry {
            margin-bottom: 8px;
            padding: 6px 10px;
            border-radius: 4px;
            display: flex;
            align-items: flex-start;
            gap: 10px;
            border-left: 3px solid transparent;
            transition: background 0.2s;
        }

        .log-entry:hover {
            background: rgba(255, 255, 255, 0.03);
        }

        .log-timestamp {
            color: #64748b;
            font-size: 11px;
            min-width: 75px;
            font-weight: 500;
        }

        .log-message {
            flex: 1;
            word-wrap: break-word;
        }

        .log-entry.info {
            border-left-color: #3b82f6;
            color: #93c5fd;
        }

        .log-entry.success {
            border-left-color: #10b981;
            color: #6ee7b7;
        }

        .log-entry.warning {
            border-left-color: #f59e0b;
            color: #fcd34d;
        }

        .log-entry.error {
            border-left-color: #ef4444;
            color: #fca5a5;
        }

        /* Info Panel */
        .info-section {
            margin-bottom: 20px;
            padding-bottom: 20px;
            border-bottom: 1px solid var(--border-color);
        }

        .info-section:last-child {
            border-bottom: none;
            margin-bottom: 0;
            padding-bottom: 0;
        }

        .info-title {
            font-size: 12px;
            font-weight: 600;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 12px;
        }

        .info-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            font-size: 14px;
        }

        .info-label {
            color: var(--text-secondary);
            font-weight: 500;
        }

        .info-value {
            color: var(--text-primary);
            font-weight: 600;
        }

        .metric-card {
            background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
            padding: 16px;
            border-radius: 8px;
            margin-bottom: 12px;
            border: 1px solid #bae6fd;
        }

        .metric-label {
            font-size: 12px;
            color: #0369a1;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }

        .metric-value {
            font-size: 28px;
            font-weight: 700;
            color: #0c4a6e;
            display: flex;
            align-items: baseline;
            gap: 6px;
        }

        .metric-unit {
            font-size: 14px;
            font-weight: 500;
            color: #0369a1;
        }

        /* Empty State */
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: var(--text-secondary);
        }

        .empty-state-icon {
            font-size: 48px;
            margin-bottom: 16px;
            opacity: 0.5;
        }

        .empty-state-text {
            font-size: 14px;
            font-weight: 500;
        }

        /* Footer */
        .footer {
            text-align: center;
            padding: 24px;
            color: var(--text-secondary);
            font-size: 13px;
        }

        /* Animations */
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .log-entry {
            animation: fadeIn 0.3s ease;
        }
    </style>
</head>
<body>
    <div class="wrapper">
        <!-- Header -->
        <div class="header">
            <div class="header-content">
                <div class="logo-section">
                    <div class="logo">🅿️</div>
                    <div class="title-group">
                        <h1>Système Intelligent de Monitoring de Parking</h1>
                        <p class="subtitle">Plateforme de surveillance et d'analyse en temps réel</p>
                    </div>
                </div>
                <div class="header-stats">
                    <div class="stat-item">
                        <span class="stat-value" id="uptime">00:00:00</span>
                        <span class="stat-label">Durée</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-value" id="logCount">0</span>
                        <span class="stat-label">Événements</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Main Content -->
        <div class="content-grid">
            <!-- Terminal Section -->
            <div>
                <div class="terminal">
                    <div class="terminal-header">
                        <span class="terminal-title">📟 Console de monitoring</span>
                        <div class="terminal-controls">
                            <div class="terminal-dot red"></div>
                            <div class="terminal-dot yellow"></div>
                            <div class="terminal-dot green"></div>
                        </div>
                    </div>
                    <div class="terminal-body" id="terminal">
                        <div class="empty-state">
                            <div class="empty-state-icon">💤</div>
                            <div class="empty-state-text">En attente de démarrage du système...</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Control Panel -->
            <div>
                <!-- Status Card -->
                <div class="card" style="margin-bottom: 24px;">
                    <div class="card-header">
                        <h3 class="card-title">
                            <span class="card-title-icon">📊</span>
                            Statut du système
                        </h3>
                        <span class="status-badge disconnected" id="statusBadge">
                            <span class="status-dot"></span>
                            Arrêté
                        </span>
                    </div>
                    <div class="control-panel">
                        <button class="btn btn-primary" id="startBtn" onclick="startMonitoring()">
                            ▶️ Démarrer
                        </button>
                        <button class="btn btn-danger" id="stopBtn" onclick="stopMonitoring()" disabled>
                            ⏹️ Arrêter
                        </button>
                        <button class="btn btn-secondary" onclick="clearTerminal()">
                            🗑️ Effacer
                        </button>
                    </div>
                </div>

                <!-- Info Card -->
                <div class="card">
                    <div class="card-header">
                        <h3 class="card-title">
                            <span class="card-title-icon">ℹ️</span>
                            Informations système
                        </h3>
                    </div>
                    
                    <div class="info-section">
                        <div class="info-title">Configuration</div>
                        <div class="info-item">
                            <span class="info-label">Serveur WebSocket</span>
                            <span class="info-value">localhost:8000</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Protocole</span>
                            <span class="info-value">WS</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Endpoint</span>
                            <span class="info-value">/ws</span>
                        </div>
                    </div>

                    <div class="info-section">
                        <div class="info-title">Métriques temps réel</div>
                        <div class="metric-card">
                            <div class="metric-label">Messages reçus</div>
                            <div class="metric-value">
                                <span id="messageCount">0</span>
                                <span class="metric-unit">msg</span>
                            </div>
                        </div>
                        <div class="metric-card">
                            <div class="metric-label">Dernière activité</div>
                            <div class="metric-value" style="font-size: 16px;" id="lastActivity">
                                Aucune
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Footer -->
        <div class="footer">
            <p>Système Intelligent de Monitoring de Parking © 2026 | Version 1.0.0</p>
        </div>
    </div>

    <script>
        let ws = null;
        let isRunning = false;
        let logCount = 0;
        let messageCount = 0;
        let startTime = null;
        let uptimeInterval = null;

        // Update status badge
        function updateStatus(status, text) {
            const badge = document.getElementById('statusBadge');
            badge.className = `status-badge ${status}`;
            badge.innerHTML = `<span class="status-dot"></span>${text}`;
        }

        // Update button states
        function updateButtons(running) {
            document.getElementById('startBtn').disabled = running;
            document.getElementById('stopBtn').disabled = !running;
        }

        // Add log entry
        function addLog(message, type = 'info') {
            const terminal = document.getElementById('terminal');
            
            // Remove empty state if exists
            const emptyState = terminal.querySelector('.empty-state');
            if (emptyState) {
                emptyState.remove();
            }

            const timestamp = new Date().toLocaleTimeString('fr-FR');
            const logEntry = document.createElement('div');
            logEntry.className = `log-entry ${type}`;
            logEntry.innerHTML = `
                <span class="log-timestamp">${timestamp}</span>
                <span class="log-message">${message}</span>
            `;
            
            terminal.appendChild(logEntry);
            terminal.scrollTop = terminal.scrollHeight;
            
            logCount++;
            messageCount++;
            document.getElementById('logCount').textContent = logCount;
            document.getElementById('messageCount').textContent = messageCount;
            document.getElementById('lastActivity').textContent = timestamp;
        }

        // Clear terminal
        function clearTerminal() {
            const terminal = document.getElementById('terminal');
            terminal.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">💤</div>
                    <div class="empty-state-text">En attente de démarrage du système...</div>
                </div>
            `;
            logCount = 0;
            messageCount = 0;
            document.getElementById('logCount').textContent = '0';
            document.getElementById('messageCount').textContent = '0';
            document.getElementById('lastActivity').textContent = 'Aucune';
        }

        // Update uptime
        function updateUptime() {
            if (!startTime) return;
            
            const elapsed = Math.floor((Date.now() - startTime) / 1000);
            const hours = Math.floor(elapsed / 3600);
            const minutes = Math.floor((elapsed % 3600) / 60);
            const seconds = elapsed % 60;
            
            document.getElementById('uptime').textContent = 
                `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
        }

        // Start monitoring
        function startMonitoring() {
            addLog('🔄 Initialisation de la connexion WebSocket...', 'info');
            updateStatus('running', 'Connexion...');
            
            startTime = Date.now();
            uptimeInterval = setInterval(updateUptime, 1000);
            
            ws = new WebSocket('ws://localhost:8000/ws');
            
            ws.onopen = function() {
                addLog('✅ Connexion établie avec succès', 'success');
                addLog('🚀 Démarrage du système de monitoring...', 'info');
                updateStatus('connected', 'Actif');
                isRunning = true;
                updateButtons(true);
                ws.send('start');
            };
            
            ws.onmessage = function(event) {
                const message = event.data;
                let logType = 'info';
                
                // Determine log type based on message content
                if (message.includes('❌') || message.toLowerCase().includes('erreur') || message.toLowerCase().includes('error')) {
                    logType = 'error';
                } else if (message.includes('⚠️') || message.toLowerCase().includes('attention') || message.toLowerCase().includes('warning')) {
                    logType = 'warning';
                } else if (message.includes('✅') || message.toLowerCase().includes('succès') || message.toLowerCase().includes('success')) {
                    logType = 'success';
                }
                
                addLog(message, logType);
            };
            
            ws.onerror = function(error) {
                addLog('❌ Erreur de connexion : Impossible de joindre le serveur WebSocket', 'error');
                addLog('ℹ️ Vérifiez que le serveur FastAPI est démarré sur le port 8000', 'warning');
                updateStatus('disconnected', 'Erreur');
                isRunning = false;
                updateButtons(false);
                clearInterval(uptimeInterval);
            };
            
            ws.onclose = function() {
                addLog('🔌 Connexion fermée - Système arrêté', 'info');
                updateStatus('disconnected', 'Arrêté');
                isRunning = false;
                updateButtons(false);
                clearInterval(uptimeInterval);
            };
        }

        // Stop monitoring
        function stopMonitoring() {
            if (ws && ws.readyState === WebSocket.OPEN) {
                addLog('⏹️ Arrêt du monitoring en cours...', 'warning');
                ws.close();
                clearInterval(uptimeInterval);
            }
        }

        // Initialize on load
        window.addEventListener('load', function() {
            updateButtons(false);
            addLog('💡 Système prêt. Cliquez sur "Démarrer" pour lancer le monitoring.', 'info');
        });

        // Cleanup on page unload
        window.addEventListener('beforeunload', function() {
            if (ws && ws.readyState === WebSocket.OPEN) {
                ws.close();
            }
            clearInterval(uptimeInterval);
        });
    </script>
</body>
</html>
"""

@app.get("/")
async def get():
    return HTMLResponse(HTML)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    try:
        data = await websocket.receive_text()
        if data == "start":
            # Exécuter projet.py et envoyer l'output en temps réel
            process = subprocess.Popen(
                ['python', 'parking.py'],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            # Lire l'output ligne par ligne
            for line in process.stdout:
                await websocket.send_text(line.strip())
            
            process.wait()
            await websocket.send_text(f"Code de sortie: {process.returncode}")
            
    except Exception as e:
        await websocket.send_text(f"Erreur: {str(e)}")
    finally:
        await websocket.close()

# Pour lancer: uvicorn methode2_fastapi:app --reload --port 8000