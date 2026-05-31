#!/usr/bin/env python3
"""
XHTTP User Management UI
Displays multiple config links with data limits
"""

import json
import os
import uuid
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from socketserver import ThreadingMixIn
import urllib.parse

USERS_DIR = "/etc/xhttp-users"
STATE_FILE = "/etc/xhttp-installer/info.env"

class UserManagementHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.serve_ui()
        elif self.path == '/api/users':
            self.serve_users()
        elif self.path.startswith('/api/link/'):
            self.serve_link()
        else:
            self.send_error(404)
    
    def serve_ui(self):
        html = """
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>XHTTP User Management</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        h1 {
            text-align: center;
            margin-bottom: 30px;
            font-size: 2em;
            color: #00d4ff;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        .stat-value {
            font-size: 2em;
            color: #00d4ff;
            font-weight: bold;
        }
        .stat-label {
            color: #aaa;
            margin-top: 5px;
        }
        .users-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }
        .user-card {
            background: rgba(255,255,255,0.1);
            padding: 20px;
            border-radius: 10px;
            border: 1px solid rgba(255,255,255,0.2);
        }
        .user-name {
            font-size: 1.3em;
            color: #00d4ff;
            margin-bottom: 10px;
        }
        .user-uuid {
            font-family: monospace;
            font-size: 0.9em;
            color: #aaa;
            word-break: break-all;
            margin-bottom: 10px;
        }
        .user-limit {
            margin-bottom: 10px;
        }
        .limit-bar {
            height: 10px;
            background: rgba(255,255,255,0.2);
            border-radius: 5px;
            overflow: hidden;
            margin-top: 5px;
        }
        .limit-fill {
            height: 100%;
            background: linear-gradient(90deg, #00d4ff, #00ff88);
            transition: width 0.3s;
        }
        .btn {
            display: inline-block;
            padding: 10px 20px;
            background: #00d4ff;
            color: #1a1a2e;
            text-decoration: none;
            border-radius: 5px;
            margin-top: 10px;
            cursor: pointer;
            border: none;
            font-size: 1em;
        }
        .btn:hover {
            background: #00ff88;
        }
        .btn-copy {
            background: #ff6b6b;
            color: #fff;
        }
        .btn-copy:hover {
            background: #ff8787;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 XHTTP User Management</h1>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value" id="total-users">0</div>
                <div class="stat-label">Total Users</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="total-limit">0 GB</div>
                <div class="stat-label">Total Limit</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="total-used">0 GB</div>
                <div class="stat-label">Total Used</div>
            </div>
        </div>
        
        <div class="users-grid" id="users-grid">
            <!-- Users will be loaded here -->
        </div>
    </div>
    
    <script>
        async function loadUsers() {
            const response = await fetch('/api/users');
            const data = await response.json();
            
            document.getElementById('total-users').textContent = data.total_users;
            document.getElementById('total-limit').textContent = data.total_limit_gb + ' GB';
            document.getElementById('total-used').textContent = data.total_used_gb.toFixed(2) + ' GB';
            
            const grid = document.getElementById('users-grid');
            grid.innerHTML = '';
            
            data.users.forEach(user => {
                const usedPercent = user.limit_gb > 0 ? (user.used_gb / user.limit_gb * 100) : 0;
                const card = document.createElement('div');
                card.className = 'user-card';
                card.innerHTML = `
                    <div class="user-name">${user.name}</div>
                    <div class="user-uuid">${user.uuid}</div>
                    <div class="user-limit">
                        <div>Used: ${user.used_gb.toFixed(2)} GB / ${user.limit_gb} GB</div>
                        <div class="limit-bar">
                            <div class="limit-fill" style="width: ${usedPercent}%"></div>
                        </div>
                    </div>
                    <button class="btn" onclick="copyLink('${user.uuid}', '${user.name}')">📋 Copy Link</button>
                    <button class="btn btn-copy" onclick="showQr('${user.uuid}', '${user.name}')">📱 Show QR</button>
                `;
                grid.appendChild(card);
            });
        }
        
        async function copyLink(uuid, name) {
            const response = await fetch(`/api/link/${uuid}`);
            const data = await response.json();
            await navigator.clipboard.writeText(data.link);
            alert('Link copied for ' + name);
        }
        
        async function showQr(uuid, name) {
            const response = await fetch(`/api/link/${uuid}`);
            const data = await response.json();
            const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent(data.link)}`;
            window.open(qrUrl, '_blank');
        }
        
        loadUsers();
        setInterval(loadUsers, 30000); // Refresh every 30 seconds
    </script>
</body>
</html>
"""
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def serve_users(self):
        users = []
        total_limit = 0
        total_used = 0
        
        if os.path.exists(USERS_DIR):
            for filename in os.listdir(USERS_DIR):
                if filename.endswith('.json'):
                    with open(os.path.join(USERS_DIR, filename)) as f:
                        user = json.load(f)
                        users.append(user)
                        total_limit += user['limit_gb']
                        total_used += user['used_bytes'] / (1024**3)
        
        # Add admin user
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE) as f:
                for line in f:
                    if line.startswith('INBOUND_UUID='):
                        admin_uuid = line.split('=')[1].strip().strip('"')
                        users.insert(0, {
                            'name': 'admin',
                            'uuid': admin_uuid,
                            'limit_gb': 0,
                            'limit_bytes': 0,
                            'used_bytes': 0,
                            'used_gb': 0
                        })
                        break
        
        response = {
            'total_users': len(users),
            'total_limit_gb': total_limit,
            'total_used_gb': total_used,
            'users': users
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())
    
    def serve_link(self):
        uuid = self.path.split('/')[-1]
        
        if not os.path.exists(STATE_FILE):
            self.send_error(404)
            return
        
        # Load state
        state = {}
        with open(STATE_FILE) as f:
            for line in f:
                if '=' in line:
                    key, value = line.split('=', 1)
                    state[key.strip()] = value.strip().strip('"')
        
        vercel_host = state.get('VERCEL_HOST', '')
        public_path = state.get('PUBLIC_PATH', '/api')
        platform = state.get('CFG_PLATFORM', 'vercel')
        xpadding = state.get('XPADDING', '100-1000')
        
        encoded_path = urllib.parse.quote(public_path, safe='')
        extra_json = f'{{"xPaddingBytes":"{xpadding}"}}'
        encoded_extra = urllib.parse.quote(extra_json, safe='')
        
        link = f"vless://{uuid}@{vercel_host}:443?encryption=none&security=tls&sni={vercel_host}&fp=chrome&alpn=h2%2Chttp%2F1.1&insecure=0&allowInsecure=0&type=xhttp&host={vercel_host}&path={encoded_path}&mode=auto&extra={encoded_extra}#XHTTP-{platform}"
        
        response = {'link': link}
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

if __name__ == '__main__':
    server = ThreadedHTTPServer(('0.0.0.0', 8080), UserManagementHandler)
    print('User Management UI running on http://0.0.0.0:8080')
    server.serve_forever()
