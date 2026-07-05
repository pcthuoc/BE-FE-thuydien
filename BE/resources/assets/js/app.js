/**
 * app.js — Global scripts for IoT Monitor
 * Loaded on every page via base.html
 */

/* ── Fix: cleanup modal backdrop on close ────────── */
document.addEventListener('hidden.bs.modal', function() {
    if (!document.querySelector('.modal.show')) {
        document.querySelectorAll('.modal-backdrop').forEach(function(el) { el.remove(); });
        document.body.classList.remove('modal-open');
        document.body.style.paddingRight = '';
    }
}, true);

/* ── WebSocket real-time connection ──────────────── */
(function() {
    var wsProtocol = window.location.protocol === 'https:' ? 'wss://' : 'ws://';
    var wsUrl = wsProtocol + window.location.host + '/ws/stations/';
    var ws = null;
    var reconnectDelay = 1000;

    function connect() {
        ws = new WebSocket(wsUrl);

        ws.onopen = function() {
            console.log('[WS] Connected');
            reconnectDelay = 1000;
            document.dispatchEvent(new CustomEvent('ws:open', {detail: {ws: ws}}));
        };

        ws.onmessage = function(event) {
            var data = JSON.parse(event.data);
            document.dispatchEvent(new CustomEvent('ws:message', {detail: data}));
            if (data.type) {
                document.dispatchEvent(new CustomEvent('ws:' + data.type, {detail: data}));
            }
        };

        ws.onclose = function() {
            console.log('[WS] Disconnected, reconnecting in', reconnectDelay, 'ms');
            setTimeout(connect, reconnectDelay);
            reconnectDelay = Math.min(reconnectDelay * 2, 30000);
        };

        ws.onerror = function(err) {
            console.error('[WS] Error', err);
            ws.close();
        };
    }

    window.wsSubscribe = function(stationId) {
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({action: 'subscribe', station_id: stationId}));
        }
    };

    window.wsSend = function(obj) {
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify(obj));
        }
    };

    connect();
})();
