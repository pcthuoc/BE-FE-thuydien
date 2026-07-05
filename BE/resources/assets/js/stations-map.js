/**
 * stations-map.js — Stations map page (MapLibre GL + Goong tiles + Watershed zones)
 *
 * Expects:
 *   <script id="stations-data" type="application/json">...</script>  (Django json_script)
 *   window.__MAP_CFG = { k: "goong_maptiles_key" }  (inline config)
 */
(function() {
    var stationsEl = document.getElementById('stations-data');
    if (!stationsEl) return;

    var mapKey = (window.__MAP_CFG || {}).k || '';
    var stations = JSON.parse(stationsEl.textContent || '[]');

    /* ── Helpers ──────────────────────────────────── */
    function esc(str) {
        var d = document.createElement('div');
        d.textContent = str;
        return d.innerHTML;
    }

    function getCsrf() {
        var parts = document.cookie.split(';');
        for (var i = 0; i < parts.length; i++) {
            var c = parts[i].trim();
            if (c.indexOf('csrftoken=') === 0) return c.substring(10);
        }
        return '';
    }

    function wsApi(url, method, body) {
        var opts = {
            method: method || 'GET',
            headers: {'X-CSRFToken': getCsrf()}
        };
        if (body) {
            opts.headers['Content-Type'] = 'application/json';
            opts.body = JSON.stringify(body);
        }
        return fetch(url, opts).then(function(r) { return r.json(); });
    }

    /* ── Watershed state ─────────────────────────── */
    var _map = null;
    var wsZones = [];
    var wsColor = '#ef4444';
    var wsDrawPts = [];
    var wsDrawing = false;
    var wsMousePos = null;
    var _wsPendingCoords = null;
    var _markerJustClicked = false;  // flag: vừa click trạm → bỏ qua fill layer click

    window.pickWsColor = function(el) {
        document.querySelectorAll('.ws-color-opt').forEach(function(e) { e.classList.remove('sel'); });
        el.classList.add('sel');
        wsColor = el.dataset.color;
    };

    function renderWsZonesList() {
        var el = document.getElementById('ws-zones-list');
        if (!wsZones.length) {
            el.textContent = '';
            var empty = document.createElement('div');
            empty.style.cssText = 'font-size:11px;color:#999;text-align:center;padding:3px 0 5px';
            empty.textContent = 'Chưa có vùng nào';
            el.appendChild(empty);
            return;
        }
        el.textContent = '';
        wsZones.forEach(function(z, i) {
            var item = document.createElement('div');
            item.className = 'ws-zone-item';

            var dot = document.createElement('div');
            dot.className = 'ws-color-dot';
            dot.style.background = z.color;
            item.appendChild(dot);

            var name = document.createElement('span');
            name.className = 'ws-zone-name';
            name.title = z.name;
            name.textContent = z.name;
            item.appendChild(name);

            var btn = document.createElement('button');
            btn.className = 'ws-del-btn';
            btn.title = 'Xóa';
            btn.textContent = '\u00d7';
            btn.setAttribute('data-idx', i);
            btn.addEventListener('click', function() {
                deleteWsZone(parseInt(this.getAttribute('data-idx'), 10));
            });
            item.appendChild(btn);

            el.appendChild(item);
        });
    }

    function renderWsLayer(idx, coords, name, color, zoneId) {
        var map = _map; if (!map) return;
        var sid = 'ws-src-' + idx;
        var fillId = 'ws-fill-' + idx;
        var lineId = 'ws-line-' + idx;
        [fillId, lineId].forEach(function(id) { if (map.getLayer(id)) map.removeLayer(id); });
        if (map.getSource(sid)) map.removeSource(sid);
        map.addSource(sid, { type: 'geojson', data: { type: 'Feature', properties: { name: name }, geometry: { type: 'Polygon', coordinates: [coords] } } });
        map.addLayer({ id: fillId, type: 'fill', source: sid, paint: { 'fill-color': color, 'fill-opacity': 0.15 } });
        map.addLayer({ id: lineId, type: 'line', source: sid, paint: { 'line-color': color, 'line-width': 2, 'line-dasharray': [5, 3] } });
        if (zoneId) {
            map.on('click', fillId, function(e) {
                if (_fpMode) return;
                if (_markerJustClicked) { _markerJustClicked = false; return; }
                if (_activePopup) { _activePopup.remove(); _activePopup = null; }
                openWeatherPanel(zoneId, name);
            });
            // Tắt double-click zoom khi con trỏ nằm trong vùng lưu vực
            map.on('mouseenter', fillId, function() {
                if (!_fpMode) map.getCanvas().style.cursor = 'pointer';
                map.doubleClickZoom.disable();
            });
            map.on('mouseleave', fillId, function() {
                if (!_fpMode && !wsDrawing) map.getCanvas().style.cursor = '';
                if (!wsDrawing) map.doubleClickZoom.enable();
            });
        }
    }

    function clearWsLayers() {
        var map = _map; if (!map) return;
        wsZones.forEach(function(_, i) {
            ['ws-fill-' + i, 'ws-line-' + i].forEach(function(id) { if (map.getLayer(id)) map.removeLayer(id); });
            if (map.getSource('ws-src-' + i)) map.removeSource('ws-src-' + i);
        });
    }

    function loadWsZones() {
        wsApi('/api/watershed/').then(function(data) {
            wsZones = data.zones || [];
            wsZones.forEach(function(z, i) {
                renderWsLayer(i, z.coordinates, z.name, z.color, z.id);
            });
            renderWsZonesList();

            // Auto-zoom to watershed bounds on initial load
            var allCoords = [];
            wsZones.forEach(function(z) {
                if (z.coordinates && z.coordinates.length) {
                    z.coordinates.forEach(function(pt) { allCoords.push(pt); });
                }
            });
            if (allCoords.length > 0) {
                var bounds = new maplibregl.LngLatBounds();
                allCoords.forEach(function(pt) { bounds.extend(pt); });
                _map.fitBounds(bounds, { padding: 80, maxZoom: 13, duration: 800 });
            }
        }).catch(function(err) {
            console.error('[Map] loadWsZones failed:', err);
        });
    }

    var _wsDeleteIdx = null;

    function deleteWsZone(idx) {
        var zone = wsZones[idx];
        _wsDeleteIdx = idx;
        document.getElementById('ws-del-name').textContent = zone.name;
        new bootstrap.Modal(document.getElementById('wsDeleteModal')).show();
    }

    window._wsConfirmDelete = function() {
        var idx = _wsDeleteIdx;
        if (idx === null) return;
        var modalEl = document.getElementById('wsDeleteModal');
        var inst = bootstrap.Modal.getInstance(modalEl);
        if (inst) inst.hide();
        var zone = wsZones[idx];
        wsApi('/api/watershed/' + zone.id + '/', 'DELETE').then(function() {
            clearWsLayers();
            wsZones.splice(idx, 1);
            wsZones.forEach(function(z, i) { renderWsLayer(i, z.coordinates, z.name, z.color, z.id); });
            renderWsZonesList();
            _wsDeleteIdx = null;
        });
    };

    function onWsMove(e) { wsMousePos = [e.lngLat.lng, e.lngLat.lat]; updateWsTmp(); }
    function onWsClick(e) { wsDrawPts.push([e.lngLat.lng, e.lngLat.lat]); updateWsTmp(); }
    function onWsDblClick() { if (wsDrawPts.length > 0) wsDrawPts.pop(); if (wsDrawPts.length >= 3) finishDrawWs(); }

    function updateWsTmp() {
        var map = _map; if (!map || !map.getSource('ws-tmp')) return;
        var feats = [];
        wsDrawPts.forEach(function(pt) { feats.push({ type: 'Feature', geometry: { type: 'Point', coordinates: pt } }); });
        if (wsDrawPts.length >= 2) {
            var lc = wsDrawPts.slice(); if (wsMousePos) lc.push(wsMousePos);
            feats.push({ type: 'Feature', geometry: { type: 'LineString', coordinates: lc } });
        }
        if (wsDrawPts.length >= 3) {
            var pc = wsDrawPts.slice(); if (wsMousePos) pc.push(wsMousePos); pc.push(wsDrawPts[0]);
            feats.push({ type: 'Feature', geometry: { type: 'Polygon', coordinates: [pc] } });
        }
        map.getSource('ws-tmp').setData({ type: 'FeatureCollection', features: feats });
        map.setPaintProperty('ws-tmp-fill', 'fill-color', wsColor);
        map.setPaintProperty('ws-tmp-line', 'line-color', wsColor);
        map.setPaintProperty('ws-tmp-pts', 'circle-color', wsColor);
    }

    window.startDrawWs = function() {
        var map = _map; if (!map) return;
        wsDrawing = true; wsDrawPts = []; wsMousePos = null;
        document.getElementById('ws-normal-mode').style.display = 'none';
        document.getElementById('ws-draw-mode').style.display = '';
        map.getCanvas().style.cursor = 'crosshair';
        map.doubleClickZoom.disable();
        if (!map.getSource('ws-tmp')) {
            map.addSource('ws-tmp', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
            map.addLayer({ id: 'ws-tmp-fill', type: 'fill', source: 'ws-tmp', filter: ['==', '$type', 'Polygon'], paint: { 'fill-color': wsColor, 'fill-opacity': 0.12 } });
            map.addLayer({ id: 'ws-tmp-line', type: 'line', source: 'ws-tmp', paint: { 'line-color': wsColor, 'line-width': 2 } });
            map.addLayer({ id: 'ws-tmp-pts', type: 'circle', source: 'ws-tmp', filter: ['==', '$type', 'Point'], paint: { 'circle-radius': 4, 'circle-color': wsColor, 'circle-stroke-width': 2, 'circle-stroke-color': '#fff' } });
        }
        map.on('click', onWsClick);
        map.on('mousemove', onWsMove);
        map.on('dblclick', onWsDblClick);
    };

    window.finishDrawWs = function() {
        if (wsDrawPts.length < 3) { alert('Cần ít nhất 3 điểm'); return; }
        _wsPendingCoords = wsDrawPts.slice();
        _wsPendingCoords.push(wsDrawPts[0]);
        var input = document.getElementById('ws-name-input');
        input.value = 'Lưu vực ' + (wsZones.length + 1);
        var modal = new bootstrap.Modal(document.getElementById('wsNameModal'));
        modal.show();
        setTimeout(function() { input.focus(); input.select(); }, 300);
        input.onkeydown = function(e) { if (e.key === 'Enter') { e.preventDefault(); wsConfirmModal(); } };
    }

    window._wsConfirmModal = function() {
        var name = document.getElementById('ws-name-input').value.trim();
        if (!name) { document.getElementById('ws-name-input').focus(); return; }
        var modalEl = document.getElementById('wsNameModal');
        var inst = bootstrap.Modal.getInstance(modalEl);
        if (inst) inst.hide();
        wsApi('/api/watershed/', 'POST', {
            name: name,
            color: wsColor,
            coordinates: _wsPendingCoords,
        }).then(function(zone) {
            if (zone.error) { alert('Lỗi: ' + zone.error); return; }
            wsZones.push(zone);
            renderWsLayer(wsZones.length - 1, zone.coordinates, zone.name, zone.color, zone.id);
            renderWsZonesList();
            cancelDrawWs();
            _wsPendingCoords = null;
        });
    };

    window._wsCancelModal = function() {
        _wsPendingCoords = null;
    };

    window.cancelDrawWs = function() {
        var map = _map;
        wsDrawing = false; wsDrawPts = []; wsMousePos = null;
        if (map) {
            map.off('click', onWsClick); map.off('mousemove', onWsMove); map.off('dblclick', onWsDblClick);
            map.getCanvas().style.cursor = ''; map.doubleClickZoom.enable();
            if (map.getSource('ws-tmp')) map.getSource('ws-tmp').setData({ type: 'FeatureCollection', features: [] });
        }
        document.getElementById('ws-normal-mode').style.display = '';
        document.getElementById('ws-draw-mode').style.display = 'none';
    };

    /* ── Map init ─────────────────────────────────── */
    var styles = {
        'Vệ tinh': 'https://tiles.goong.io/assets/goong_satellite.json?api_key=' + mapKey,
        'Bản đồ': 'https://tiles.goong.io/assets/goong_map_web.json?api_key=' + mapKey,
        'Tối giản': 'https://tiles.goong.io/assets/goong_map_highlight.json?api_key=' + mapKey,
    };

    var map = new maplibregl.Map({
        container: 'map',
        style: styles['Vệ tinh'],
        center: [106.0, 16.5],
        zoom: 5.5
    });
    _map = map;

    if (stations.length > 0) {
        var bounds = new maplibregl.LngLatBounds();
        stations.forEach(function(s) { bounds.extend([s.lng, s.lat]); });
        map.fitBounds(bounds, { padding: 80, maxZoom: 9 });
    }

    /* ── Active popup tracker ─────────────────────── */
    var _activePopup = null;
    var _allMarkerItems = []; // [{s, popup, labelEl}]
    var _latestDataCache = {}; // cache API result per station id

    function popupLoadingHTML(s) {
        return '<div class="station-popup"><h6>' + esc(s.name) + '</h6><div class="info-row text-muted"><i class="fas fa-spinner fa-spin mr-1"></i> Đang tải...</div></div>';
    }

    function popupDetailHTML(s, data) {
        var rows = '';
        if (data && data.values && data.values.length) {
            data.values.forEach(function(v) {
                if (v.value === null || v.value === undefined) return;
                rows += '<div class="info-row"><span class="text-muted" style="font-size:11px">' + esc(v.name || v.code) + ':</span> <strong>' + v.value + '</strong><span class="ml-1 text-muted" style="font-size:11px">' + esc(v.unit) + '</span></div>';
            });
        }
        var ts = (data && data.last_ts) ? '<div class="info-row text-muted" style="font-size:11px"><i class="fas fa-clock mr-1"></i>' + esc(data.last_ts) + '</div>' : '';
        return '<div class="station-popup">' +
            '<h6>' + esc(s.name) + '</h6>' +
            ts +
            (rows || '<div class="info-row text-muted" style="font-size:11px">Chưa có dữ liệu sensor</div>') +
            '<div class="mt-2 text-center">' +
                '<a href="/stations/' + parseInt(s.id, 10) + '/workbench/" class="btn btn-sm btn-outline-primary w-100" style="font-size:11px"><i class="fas fa-info-circle mr-1"></i>Xem chi tiết</a>' +
            '</div>' +
        '</div>';
    }

    function fetchAndShowDetail(s, popup) {
        if (_latestDataCache[s.id]) {
            popup.setHTML(popupDetailHTML(s, _latestDataCache[s.id]));
            return;
        }
        popup.setHTML(popupLoadingHTML(s));
        fetch('/api/stations/' + parseInt(s.id, 10) + '/latest/')
            .then(function(r) { return r.json(); })
            .then(function(data) {
                _latestDataCache[s.id] = data;
                popup.setHTML(popupDetailHTML(s, data));
            })
            .catch(function() {
                popup.setHTML(popupDetailHTML(s, null));
            });
    }

    function addMarkers() {
        _allMarkerItems = [];
        stations.forEach(function(s) {
            // Wrapper: label trên, dot dưới — luôn sát nhau bằng pixel cố định
            var el = document.createElement('div');
            el.className = 'station-marker ' + s.status;

            var labelEl = document.createElement('div');
            labelEl.className = 'station-marker__label';
            labelEl.textContent = s.name;

            var dotEl = document.createElement('div');
            dotEl.className = 'station-marker__dot';

            el.appendChild(labelEl);
            el.appendChild(dotEl);

            // Popup chi tiết (chỉ mở khi click)
            var popup = new maplibregl.Popup({
                offset: [0, -32],  // trên đỉnh dot (dot 24px + label ~24px + gap 4px)
                maxWidth: '300px',
                closeButton: true,
                closeOnClick: false
            });

            el.addEventListener('mousedown', function() {
                _markerJustClicked = true;
                setTimeout(function() { _markerJustClicked = false; }, 500);
            });
            el.addEventListener('click', function(e) {
                e.stopPropagation();
                closeWeatherPanel();

                // Đóng popup trạm khác, hiện lại label của nó
                if (_activePopup && _activePopup !== popup) {
                    _allMarkerItems.forEach(function(item) {
                        if (item.popup === _activePopup) item.labelEl.style.display = '';
                    });
                    _activePopup.remove();
                    _activePopup = null;
                }

                // Toggle: đang mở → đóng
                if (popup.isOpen()) {
                    popup.remove();
                    _activePopup = null;
                    labelEl.style.display = '';
                    return;
                }

                // Ẩn label, đánh dấu active
                labelEl.style.display = 'none';
                _activePopup = popup;

                // Khi popup đóng bằng nút X → hiện lại label
                popup.once('close', function() {
                    labelEl.style.display = '';
                    if (_activePopup === popup) _activePopup = null;
                });

                var ZOOM_DETAIL = 12;
                function openPopupAtStation() {
                    popup.setLngLat([s.lng, s.lat]).addTo(map);
                    fetchAndShowDetail(s, popup);
                }

                if (map.getZoom() < ZOOM_DETAIL) {
                    map.flyTo({ center: [s.lng, s.lat], zoom: ZOOM_DETAIL, speed: 1.8 });
                    map.once('moveend', openPopupAtStation);
                } else {
                    map.easeTo({ center: [s.lng, s.lat], speed: 1.2 });
                    openPopupAtStation();
                }
            });

            var marker = new maplibregl.Marker({ element: el, anchor: 'bottom' })
                .setLngLat([s.lng, s.lat])
                .addTo(map);  // KHÔNG dùng setPopup — tự quản lý popup

            _allMarkerItems.push({ s: s, popup: popup, labelEl: labelEl });
        });
    }

    addMarkers();

    map.addControl(new maplibregl.NavigationControl(), 'top-left');

    var switcher = document.getElementById('style-switcher');
    if (switcher) {
        switcher.addEventListener('change', function() {
            var newStyle = styles[this.value];
            if (newStyle) {
                map.setStyle(newStyle);
                map.once('idle', function() {
                    addMarkers();
                    wsZones.forEach(function(z, i) {
                        renderWsLayer(i, z.coordinates, z.name, z.color, z.id);
                    });
                });
            }
        });
    }

    map.on('load', loadWsZones);

    /* ── Weather forecast panel ─────────────────────────────── */

    var MODEL_NAMES = {
        NEMSGLOBAL: 'NEMS', NEMSGLOBAL_E: 'NEMS-E', AS01: 'AS01',
        IFS025: 'ECMWF', ICON: 'ICON', GFS05: 'GFS',
        MFGLOBAL: 'ARPEGE', UMGLOBAL10: 'UM', GEM15: 'GEM',
        AIFS025: 'AIFS', IFSHRES: 'IFS HRES',
    };

    function precipColor(mm) {
        if (mm <= 0)   return '#ffffff';
        if (mm < 0.1)  return '#e8f5ff';
        if (mm < 0.5)  return '#b3d9ff';   // xanh nhạt
        if (mm < 1)    return '#70b8ff';   // xanh
        if (mm < 2)    return '#40c0c8';   // cyan
        if (mm < 5)    return '#36b37e';   // xanh lá
        if (mm < 10)   return '#abcc46';   // xanh vàng
        if (mm < 20)   return '#ffe818';   // vàng
        if (mm < 50)   return '#ff8c00';   // cam
        if (mm < 100)  return '#e8001e';   // đỏ
        return '#7d0012';                  // đỏ đậm
    }
    function precipTextColor(mm) {
        if (mm <= 0) return '#9ca3af';
        if (mm < 0.5) return '#1f2937';
        if (mm < 10) return '#1f2937';
        return '#fff';
    }

    var _wpZoneId = null, _wpZoneName = '', _wpFullData = null;
    var _fpMode = false, _fpClickHandler = null;
    var _fpMarkers = {};  // { zoneId: maplibregl.Marker } — chấm xanh điểm dự báo từng zone

    function openWeatherPanel(zoneId, zoneName) {
        _wpZoneId = zoneId;
        _wpZoneName = zoneName;
        _wpFullData = null;
        document.getElementById('wp-zone-name').textContent = zoneName;
        document.getElementById('wp-coords').textContent = '';
        document.getElementById('wp-tabs').style.display = 'none';
        document.getElementById('wp-table-container').style.display = 'none';
        var loadEl = document.getElementById('wp-loading');
        loadEl.textContent = 'Đang tải dữ liệu dự báo...';
        loadEl.style.display = '';
        document.getElementById('weather-panel').style.display = 'flex';

        wsApi('/api/watershed/' + zoneId + '/weather/').then(function(data) {
            if (data.error) { loadEl.textContent = 'Lỗi: ' + data.error; return; }
            _wpFullData = data;
            if (data.forecast_lat != null && data.forecast_lon != null) {
                document.getElementById('wp-coords').textContent =
                    parseFloat(data.forecast_lat).toFixed(5) + '°N, ' +
                    parseFloat(data.forecast_lon).toFixed(5) + '°E  (điểm dự báo)';
                _showFpMarker(zoneId, data.forecast_lon, data.forecast_lat);
            } else {
                document.getElementById('wp-coords').textContent = 'Dùng centroid lưu vực';
            }
            loadEl.style.display = 'none';
            document.getElementById('wp-table-container').style.display = '';
            _renderWeatherContinuous(data);
        }).catch(function(e) {
            loadEl.textContent = 'Không thể lấy dữ liệu dự báo.';
            console.error('[Weather]', e);
        });
    }

    function _fmtDay(ds) {
        var d = new Date(ds + 'T00:00:00');
        var names = ['CN','T2','T3','T4','T5','T6','T7'];
        return names[d.getDay()] + ' ' + d.getDate() + '/' + (d.getMonth() + 1);
    }

    function _renderWeatherContinuous(data) {
        var allTimes = data.time || [];
        var modelsArr = data.models || [];
        var precipMM = data.precipitation || [];

        // Filter: show from current hour onward
        var now = new Date();
        var curStr = now.getFullYear() + '-' +
            String(now.getMonth() + 1).padStart(2, '0') + '-' +
            String(now.getDate()).padStart(2, '0') + ' ' +
            String(now.getHours()).padStart(2, '0');
        var startIdx = 0;
        for (var si = 0; si < allTimes.length; si++) {
            if (allTimes[si] >= curStr) { startIdx = si; break; }
        }
        var filteredIdxs = [];
        for (var fi = startIdx; fi < allTimes.length; fi++) filteredIdxs.push(fi);
        if (!filteredIdxs.length) return;

        // Group into day spans for header
        var dayGroups = [];
        filteredIdxs.forEach(function(i, ci) {
            var d = allTimes[i].split(' ')[0];
            var last = dayGroups[dayGroups.length - 1];
            if (!last || last.date !== d) dayGroups.push({ date: d, count: 1, firstCI: ci });
            else last.count++;
        });

        var container = document.getElementById('wp-table-container');
        container.innerHTML = '';
        var tbl = document.createElement('table');
        tbl.className = 'wp-table';

        // ── thead row 1: Ngày (spanning) ──
        var thead = tbl.createTHead();
        var dateRow = thead.insertRow();
        var thModel = document.createElement('th');
        thModel.className = 'wp-col-model';
        thModel.rowSpan = 2;
        thModel.textContent = 'Mô hình';
        dateRow.appendChild(thModel);
        dayGroups.forEach(function(g, gi) {
            var th = document.createElement('th');
            th.colSpan = g.count;
            th.style.cssText = 'text-align:center;padding:4px 6px;background:#f1f5f9;font-weight:700;font-size:11px;white-space:nowrap;';
            if (gi > 0) th.style.borderLeft = '2px solid #94a3b8';
            th.textContent = _fmtDay(g.date);
            dateRow.appendChild(th);
        });

        // ── thead row 2: Giờ ──
        var hourRow = thead.insertRow();
        filteredIdxs.forEach(function(i, ci) {
            var isNewDay = ci > 0 && allTimes[i].split(' ')[0] !== allTimes[filteredIdxs[ci - 1]].split(' ')[0];
            var h = (allTimes[i].split(' ')[1] || '').substr(0, 2);
            var th = document.createElement('th');
            th.style.cssText = 'text-align:center;min-width:26px;font-weight:500;font-size:10px;';
            if (isNewDay) th.style.borderLeft = '2px solid #94a3b8';
            th.textContent = h;
            hourRow.appendChild(th);
        });

        // ── tbody: model rows ──
        var tbody = tbl.createTBody();
        var sumRow = filteredIdxs.map(function() { return 0; });

        modelsArr.forEach(function(key, mi) {
            var row = Array.isArray(precipMM[mi]) ? precipMM[mi] : [];
            var tr = tbody.insertRow();
            var tdL = tr.insertCell();
            tdL.className = 'wp-row-label';
            tdL.textContent = MODEL_NAMES[key] || key;
            filteredIdxs.forEach(function(hi, ci) {
                var val = row[hi] != null ? +row[hi] : 0;
                sumRow[ci] += val;
                var isNewDay = ci > 0 && allTimes[hi].split(' ')[0] !== allTimes[filteredIdxs[ci - 1]].split(' ')[0];
                var td = tr.insertCell();
                td.style.padding = '2px 1px';
                if (isNewDay) td.style.borderLeft = '2px solid #94a3b8';
                var cell = document.createElement('div');
                cell.className = 'wp-cell';
                cell.style.background = precipColor(val);
                cell.style.color = precipTextColor(val);
                if (val >= 0.05) cell.textContent = val.toFixed(1);
                cell.title = (MODEL_NAMES[key] || key) + ' ' + allTimes[hi] + ': ' + val.toFixed(2) + ' mm';
                td.appendChild(cell);
            });
        });

        // ── Average row ──
        var nModels = modelsArr.length || 1;
        var trA = tbody.insertRow();
        trA.style.borderTop = '2px solid #cbd5e1';
        var tdAL = trA.insertCell();
        tdAL.className = 'wp-row-label';
        tdAL.style.fontWeight = '700';
        tdAL.textContent = 'Trung bình';
        filteredIdxs.forEach(function(hi, ci) {
            var val = sumRow[ci] / nModels;
            var isNewDay = ci > 0 && allTimes[hi].split(' ')[0] !== allTimes[filteredIdxs[ci - 1]].split(' ')[0];
            var td = trA.insertCell();
            td.style.padding = '2px 1px';
            if (isNewDay) td.style.borderLeft = '2px solid #94a3b8';
            var cell = document.createElement('div');
            cell.className = 'wp-cell';
            cell.style.background = precipColor(val);
            cell.style.color = precipTextColor(val);
            if (val >= 0.05) cell.textContent = val.toFixed(1);
            cell.title = 'Trung bình ' + allTimes[hi] + ': ' + val.toFixed(2) + ' mm';
            td.appendChild(cell);
        });

        container.appendChild(tbl);

        // Scroll so current hour is near left edge (first column visible)
        container.scrollLeft = 0;
    }

    window.closeWeatherPanel = function() {
        document.getElementById('weather-panel').style.display = 'none';
        // Ẩn chấm xanh điểm dự báo khi đóng panel
        if (_wpZoneId && _fpMarkers[_wpZoneId]) {
            _fpMarkers[_wpZoneId].remove();
            delete _fpMarkers[_wpZoneId];
        }
        _wpZoneId = null; _wpFullData = null;
        stopForecastPointMode();
    };

    function _showFpMarker(zoneId, lng, lat) {
        var map = _map; if (!map) return;
        // Xóa marker cũ của zone này nếu có
        if (_fpMarkers[zoneId]) { _fpMarkers[zoneId].remove(); }
        var el = document.createElement('div');
        el.style.cssText = 'width:12px;height:12px;border-radius:50%;background:#3b82f6;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,0.5)';
        _fpMarkers[zoneId] = new maplibregl.Marker({ element: el }).setLngLat([lng, lat]).addTo(map);
    }

    window.startForecastPointMode = function() {
        if (!_wpZoneId) return;
        var map = _map; if (!map) return;
        _fpMode = true;
        map.getCanvas().style.cursor = 'crosshair';
        var btn = document.getElementById('wp-btn-pin');
        btn.textContent = '✕ Hủy'; btn.style.background = '#ef4444';
        btn.onclick = stopForecastPointMode;
        _fpClickHandler = function(e) {
            var lng = e.lngLat.lng, lat = e.lngLat.lat;
            stopForecastPointMode();
            _showFpMarker(_wpZoneId, lng, lat);
            wsApi('/api/watershed/' + _wpZoneId + '/', 'PATCH', { forecast_lat: lat, forecast_lon: lng })
            .then(function(res) {
                if (res.error) { console.error('[FP]', res.error); return; }
                var z = wsZones.find(function(x) { return x.id === _wpZoneId; });
                if (z) { z.forecast_lat = lat; z.forecast_lon = lng; }
                document.getElementById('wp-coords').textContent =
                    lat.toFixed(5) + '°N, ' + lng.toFixed(5) + '°E  (điểm dự báo)';
                var loadEl = document.getElementById('wp-loading');
                loadEl.textContent = 'Đang tải dự báo tại điểm mới...';
                loadEl.style.display = '';
                document.getElementById('wp-table-container').style.display = 'none';
                document.getElementById('wp-tabs').style.display = 'none';
                wsApi('/api/watershed/' + _wpZoneId + '/weather/?force=1').then(function(data) {
                    if (data.error) { loadEl.textContent = 'Lỗi: ' + data.error; return; }
                    _wpFullData = data;
                    loadEl.style.display = 'none';
                    document.getElementById('wp-table-container').style.display = '';
                    _renderWeatherContinuous(data);
                }).catch(function(e) {
                    loadEl.textContent = 'Không thể tải dự báo mới.';
                    console.error('[Weather re-fetch]', e);
                });
            });
        };
        map.on('click', _fpClickHandler);
    };

    function stopForecastPointMode() {
        if (!_fpMode) return;
        _fpMode = false;
        var map = _map;
        if (map) {
            map.getCanvas().style.cursor = '';
            if (_fpClickHandler) { map.off('click', _fpClickHandler); _fpClickHandler = null; }
        }
        var btn = document.getElementById('wp-btn-pin');
        if (btn) { btn.textContent = '✎ Chấm điểm dự báo'; btn.style.background = ''; btn.onclick = window.startForecastPointMode; }
    }

})();
