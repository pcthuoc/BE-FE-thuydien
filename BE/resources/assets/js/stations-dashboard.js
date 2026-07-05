/**
 * stations-dashboard.js — Stations dashboard live monitoring
 * Uses global WebSocket from app.js (ws:sensor_data, ws:station_status events)
 * No duplicate WS connection — listens to custom events from app.js
 */
(function() {
    /* ── Filter buttons ──────────────────────────── */
    var filterBtns = document.querySelectorAll('.filter-btn');
    var stationItems = document.querySelectorAll('.station-item');

    filterBtns.forEach(function(btn) {
        btn.addEventListener('click', function() {
            filterBtns.forEach(function(b) { b.classList.remove('active'); });
            btn.classList.add('active');
            var filter = btn.dataset.filter;
            stationItems.forEach(function(item) {
                if (filter === 'all' || item.dataset.status === filter) {
                    item.style.display = '';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    });

    /* ── Subscribe all stations via global WS ────── */
    var stationIds = [];
    document.querySelectorAll('[data-station-id]').forEach(function(el) {
        var sid = parseInt(el.dataset.stationId, 10);
        if (sid && stationIds.indexOf(sid) === -1) stationIds.push(sid);
    });

    function subscribeAll() {
        stationIds.forEach(function(sid) {
            if (typeof wsSubscribe === 'function') wsSubscribe(sid);
        });
    }

    subscribeAll();
    document.addEventListener('ws:open', subscribeAll);

    /* ── Handle live sensor data (XSS-safe: textContent only) ── */
    document.addEventListener('ws:sensor_data', function(e) {
        var d = e.detail;
        var stationId = d.station_id;
        var data = d.data || {};

        var consoles = document.querySelectorAll('#console-' + stationId);
        if (!consoles.length) return;

        /* Remove "Chờ dữ liệu..." placeholder */
        consoles.forEach(function(c) {
            var placeholder = c.querySelector('.console-line[style]');
            if (placeholder && placeholder.textContent.indexOf('Chờ dữ liệu') !== -1) {
                placeholder.remove();
            }
        });

        var now = new Date();
        var ts = now.toTimeString().slice(0, 8);

        /* Build console lines — matches server-rendered format exactly */
        var lines = [];
        for (var groupType in data) {
            var sensors = data[groupType];
            if (!sensors || typeof sensors !== 'object') continue;
            for (var channelCode in sensors) {
                var values = sensors[channelCode];
                if (!values) continue;
                var rawVal = (values.raw !== null && values.raw !== undefined) ? values.raw : '--';
                var realVal = (values.real !== null && values.real !== undefined)
                    ? Number(values.real).toFixed(4) : '--';
                var unit = values.unit || '';

                var line = document.createElement('div');
                line.className = 'console-line new';

                /* Build spans same as Django template:
                   <span class="c-ts">HH:mm:ss</span> <span class="c-type">type</span>/... */
                var tsSpan = document.createElement('span');
                tsSpan.className = 'c-ts';
                tsSpan.textContent = ts;
                line.appendChild(tsSpan);
                line.appendChild(document.createTextNode(' '));

                var typeSpan = document.createElement('span');
                typeSpan.className = 'c-type';
                typeSpan.textContent = groupType;
                line.appendChild(typeSpan);
                line.appendChild(document.createTextNode('/'));

                var chSpan = document.createElement('span');
                chSpan.className = 'c-ch';
                chSpan.textContent = channelCode;
                line.appendChild(chSpan);
                line.appendChild(document.createTextNode(' '));

                var rawSpan = document.createElement('span');
                rawSpan.className = 'c-raw';
                rawSpan.textContent = 'raw=' + rawVal;
                line.appendChild(rawSpan);
                line.appendChild(document.createTextNode(' '));

                var arrowSpan = document.createElement('span');
                arrowSpan.className = 'c-arrow';
                arrowSpan.textContent = '→';
                line.appendChild(arrowSpan);
                line.appendChild(document.createTextNode(' '));

                var realSpan = document.createElement('span');
                realSpan.className = 'c-real';
                realSpan.textContent = realVal;
                line.appendChild(realSpan);
                line.appendChild(document.createTextNode(' '));

                var unitSpan = document.createElement('span');
                unitSpan.className = 'c-unit';
                unitSpan.textContent = unit;
                line.appendChild(unitSpan);

                lines.push(line);
            }
        }

        if (!lines.length) return;

        /* Separator line */
        var sep = document.createElement('div');
        sep.className = 'console-line';
        var sepSpan = document.createElement('span');
        sepSpan.className = 'c-arrow';
        sepSpan.textContent = '── ' + ts + ' ─────────────────────';
        sep.appendChild(sepSpan);

        consoles.forEach(function(container) {
            if (container.children.length > 0) {
                container.insertBefore(sep.cloneNode(true), container.firstChild);
            }
            for (var i = lines.length - 1; i >= 0; i--) {
                container.insertBefore(lines[i].cloneNode(true), container.firstChild);
            }
            while (container.children.length > 50) {
                container.removeChild(container.lastChild);
            }
        });

        /* Update status → online */
        var els = document.querySelectorAll('[data-station-id="' + stationId + '"]');
        els.forEach(function(el) {
            var card = el.classList.contains('station-card') ? el : el.querySelector('.station-card');
            if (!card) return;
            var header = card.querySelector('.card-header-gradient');
            if (header) {
                header.classList.remove('offline', 'warning');
                header.classList.add('online');
            }
            var badge = card.querySelector('.badge');
            if (badge) {
                var dot = badge.querySelector('.status-indicator');
                if (dot) {
                    dot.classList.remove('offline', 'warning');
                    dot.classList.add('online');
                }
                if (badge.lastChild) badge.lastChild.textContent = ' Online';
            }
            if (el.classList.contains('station-item')) el.dataset.status = 'online';
        });
    });

    /* ── Handle station status ──────────────────── */
    document.addEventListener('ws:station_status', function(e) {
        var d = e.detail;
        var stationId = d.station_id;
        var status = d.status || (d.online ? 'online' : 'offline');
        var cards = document.querySelectorAll('[data-station-id="' + stationId + '"].station-card');
        cards.forEach(function(card) {
            var header = card.querySelector('.card-header-gradient');
            if (header) {
                header.classList.remove('online', 'offline', 'warning');
                header.classList.add(status);
            }
            var item = card.closest('.station-item');
            if (item) item.dataset.status = status;
        });
    });
})();
