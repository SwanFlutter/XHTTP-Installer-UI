/* ═══════════════════════════════════════════════════════════════
   Spiritus Relay App Logic
   ═══════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {
    const btnLoad = document.getElementById('btn-load');
    const subInput = document.getElementById('sub-input');
    const userCard = document.getElementById('user-card');
    const configsContainer = document.getElementById('configs-container');
    const configsList = document.getElementById('configs-list');

    // Load saved data if any
    const savedSub = localStorage.getItem('spiritus_sub');
    if (savedSub) {
        subInput.value = savedSub;
        handleLoad();
    }

    btnLoad.addEventListener('click', handleLoad);

    async function handleLoad() {
        const value = subInput.value.trim();
        if (!value) return;

        localStorage.setItem('spiritus_sub', value);

        if (value.startsWith('vless://') || value.startsWith('vmess://') || value.startsWith('trojan://')) {
            renderDirectLink(value);
        } else if (value.startsWith('http')) {
            await fetchSubscription(value);
        } else {
            alert('Invalid link format. Please enter a proxy link or a sub-url.');
        }
    }

    async function fetchSubscription(url) {
        try {
            // Attempt to fetch as JSON (Spiritus/3X-UI format)
            const response = await fetch(url);
            if (!response.ok) throw new Error('Network response was not ok');

            const data = await response.json();
            renderUserStats(data.user || data);
            renderConfigs(data.links || []);
        } catch (err) {
            console.error('Fetch error:', err);
            // Fallback: treat as a Base64 subscription list if possible
            alert('Failed to fetch JSON data. Make sure the link is a valid API endpoint or supports CORS.');
        }
    }

    function renderUserStats(user) {
        if (!user) return;
        userCard.classList.remove('hidden');

        const used = (user.traffic_used_gb || 0).toFixed(2);
        const limit = (user.traffic_limit_gb || 0).toFixed(1);
        const pct = limit > 0 ? Math.min(100, (used / limit * 100).toFixed(1)) : 0;

        document.getElementById('stat-used').textContent = `${used} GB`;
        document.getElementById('stat-limit').textContent = `${limit} GB`;

        const daysLeft = calculateDaysLeft(user.expire_at);
        const daysEl = document.getElementById('stat-days');
        daysEl.textContent = daysLeft;
        daysEl.style.color = daysLeft < 3 ? 'var(--red)' : (daysLeft < 7 ? 'var(--yellow)' : 'var(--green)');

        document.getElementById('traffic-pct-text').textContent = `${pct}% consumed`;
        document.getElementById('traffic-expiry-text').textContent = `Expires: ${user.expire_at ? user.expire_at.split('T')[0] : 'Never'}`;
        document.getElementById('traffic-fill').style.width = `${pct}%`;

        if (pct > 85) document.getElementById('traffic-fill').style.background = 'var(--red)';
        else if (pct > 60) document.getElementById('traffic-fill').style.background = 'var(--yellow)';
    }

    function renderConfigs(links) {
        configsContainer.classList.remove('hidden');
        configsList.innerHTML = '';

        const linksArray = Array.isArray(links) ? links : Object.values(links);

        linksArray.forEach(link => {
            const item = createConfigItem(link);
            configsList.appendChild(item);
        });
    }

    function renderDirectLink(link) {
        userCard.classList.add('hidden');
        configsContainer.classList.remove('hidden');
        configsList.innerHTML = '';
        const item = createConfigItem(link);
        configsList.appendChild(item);
    }

    function createConfigItem(link) {
        const div = document.createElement('div');
        div.className = 'config-item';

        const parsed = parseProxyLink(link);

        div.innerHTML = `
            <div class="config-info">
                <div class="config-name">${parsed.name}</div>
                <div class="config-type">${parsed.type} • ${parsed.transport}</div>
            </div>
            <div class="config-actions">
                <button class="btn-icon" title="Copy Link" onclick="copyToClipboard('${link}')">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
                </button>
                <button class="btn-icon" title="Show QR" onclick="showQr('${link}')">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect><path d="M7 17h.01"></path><path d="M17 17h.01"></path><path d="M7 7h.01"></path><path d="M17 7h.01"></path></svg>
                </button>
            </div>
        `;
        return div;
    }

    function parseProxyLink(link) {
        try {
            const url = new URL(link);
            const type = url.protocol.replace(':', '').toUpperCase();
            const name = decodeURIComponent(url.hash.replace('#', '')) || 'Unnamed Config';
            const transport = url.searchParams.get('type') || 'tcp';
            return { type, name, transport };
        } catch (e) {
            return { type: 'PROXY', name: 'Unknown', transport: '—' };
        }
    }

    function calculateDaysLeft(expiry) {
        if (!expiry) return '∞';
        const diff = new Date(expiry) - new Date();
        const days = Math.ceil(diff / (1000 * 60 * 60 * 24));
        return days > 0 ? days : 0;
    }
});

// Global Helpers
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Link copied to clipboard!');
    });
}

function showQr(link) {
    const modal = document.getElementById('qr-modal');
    const qrContainer = document.getElementById('qr-code');
    qrContainer.innerHTML = '';

    modal.style.display = 'flex';

    try {
        const qr = qrcode(0, 'M');
        qr.addData(link);
        qr.make();
        qrContainer.innerHTML = qr.createSvgTag(6, 0);
    } catch (e) {
        qrContainer.innerHTML = '<p style="color:red">QR Generation Error</p>';
    }
}

function closeModal() {
    document.getElementById('qr-modal').style.display = 'none';
}
