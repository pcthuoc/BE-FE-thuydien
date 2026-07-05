/**
 * workbench.js — Station workbench page logic
 * Expects data attributes on #wb-data:
 *   data-station-id, data-last-readings (JSON), data-debug-on, data-csrf, data-cmd-url
 */
(function() {
    var dataEl = document.getElementById('wb-data');
    if (!dataEl) return;

    var STATION_ID = parseInt(dataEl.dataset.stationId, 10);
    var CSRF_TOKEN = dataEl.dataset.csrf;
    var CMD_URL = dataEl.dataset.cmdUrl;
    window.STATION_ID = STATION_ID;

    /* ── Populate initial values from DB ─────── */
    var lastReadings = JSON.parse(dataEl.dataset.lastReadings || '{}');
    function _setReadout(el, v) {
        if (!el) return;
        var tag = (el.tagName || '').toUpperCase();
        if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') {
            el.value = v;
        } else {
            el.textContent = v;
        }
    }
    for (var group in lastReadings) {
        var channels = lastReadings[group];
        for (var ch in channels) {
            var v = channels[ch];
            var rawEl = document.getElementById('raw-' + group + '-' + ch);
            var realEl = document.getElementById('real-' + group + '-' + ch);
            var tsEl = document.getElementById('ts-' + group + '-' + ch);
            if (rawEl && v.raw !== null && v.raw !== undefined) _setReadout(rawEl, v.raw);
            if (realEl && v.real !== null && v.real !== undefined) _setReadout(realEl, v.real);
            if (tsEl && v.ts) _setReadout(tsEl, v.ts);
            // Cũng set tooltip ts trên ô raw/real để user hover thấy thời gian
            if (v.ts) {
                if (rawEl) rawEl.title = '⏱ ' + v.ts;
                if (realEl) realEl.title = '⏱ ' + v.ts;
            }
        }
    }

    /* ── Panel switching ─────────────────────────── */
    var menuItems = document.querySelectorAll('.wb-menu-item[data-panel]');
    var panels = document.querySelectorAll('.wb-panel');

    function switchPanel(panelId) {
        menuItems.forEach(function(m) {
            m.classList.toggle('active', m.getAttribute('data-panel') === panelId);
        });
        panels.forEach(function(p) {
            p.classList.toggle('active', p.id === panelId);
        });
    }

    menuItems.forEach(function(item) {
        item.addEventListener('click', function() {
            var target = item.getAttribute('data-panel');
            switchPanel(target);
            sessionStorage.setItem('wb_active_panel_' + STATION_ID, target);
        });
    });

    var savedPanel = sessionStorage.getItem('wb_active_panel_' + STATION_ID);
    if (savedPanel && document.getElementById(savedPanel)) {
        switchPanel(savedPanel);
    }

    /* ── Calc mode toggle ────────────────────────── */
    document.querySelectorAll('.wb-calc-mode').forEach(function(sel) {
        function toggle() {
            var sid = sel.getAttribute('data-sid');
            var card = sel.closest('.card') || document;
            var w = card.querySelector('.wb-mode-weight[data-sid="' + sid + '"]');
            var i = card.querySelector('.wb-mode-interp[data-sid="' + sid + '"]');
            if (sel.value === 'interpolation_2point') {
                if (w) w.classList.add('d-none');
                if (i) i.classList.remove('d-none');
            } else {
                if (w) w.classList.remove('d-none');
                if (i) i.classList.add('d-none');
            }
        }
        toggle();
        sel.addEventListener('change', toggle);
    });

    /* ── Toast helper ────────────────────────────── */
    function showToast(text, level) {
        var container = document.getElementById('toast-container');
        var cls = (level && level.indexOf('error') !== -1) ? 'alert-danger' :
                  (level && level.indexOf('warning') !== -1) ? 'alert-warning' : 'alert-success';
        var div = document.createElement('div');
        div.className = 'alert ' + cls + ' fade show';
        div.textContent = text;
        container.appendChild(div);
        setTimeout(function() { div.remove(); }, 4000);
    }
    window.showToast = showToast;

    /* ── AJAX form submit ────────────────────────── */
    document.querySelectorAll('.wb-ajax-form').forEach(function(form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = form.querySelector('[type="submit"]');
            if (btn) btn.disabled = true;
            var needReload = form.getAttribute('data-reload') === 'true';

            fetch(window.location.href, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                body: new FormData(form)
            })
            .then(function(r) { return r.json(); })
            .then(function(data) {
                (data.messages || []).forEach(function(m) {
                    showToast(m.text, m.level);
                });
                var actionField = form.querySelector('[name="action"]');
                if (actionField && actionField.value === 'toggle_debug') {
                    window.__debugOn = !window.__debugOn;
                    if (btn) {
                        if (window.__debugOn) {
                            btn.classList.remove('btn-outline-secondary');
                            btn.classList.add('btn-danger');
                            btn.innerHTML = '<i class="fas fa-bug mr-1"></i>Debug: ON';
                        } else {
                            btn.classList.remove('btn-danger');
                            btn.classList.add('btn-outline-secondary');
                            btn.innerHTML = '<i class="fas fa-bug mr-1"></i>Debug: OFF';
                        }
                    }
                }
                var modal = form.closest('.modal');
                if (modal) {
                    var instance = bootstrap.Modal.getInstance(modal);
                    if (instance) instance.hide();
                }
            })
            .catch(function() { showToast('Lỗi kết nối server.', 'error'); })
            .finally(function() {
                if (btn) btn.disabled = false;
                if (needReload) {
                    setTimeout(function() { window.location.reload(); }, 500);
                }
            });
        });
    });

    /* ── Delete sensor helper ────────────────────── */
    window.wbDeleteSensor = function(sensorId, sensorName, busName) {
        if (!confirm('Xóa sensor "' + sensorName + '"?')) return;
        document.getElementById('wb-del-sid').value = sensorId;
        document.getElementById('wb-del-bus').value = busName;
        var form = document.getElementById('wb-delete-form');
        form.dispatchEvent(new Event('submit', {bubbles: true, cancelable: true}));
    };

    /* ── WebSocket: live sensor data ─────────────── */
    if (typeof wsSubscribe === 'function') {
        wsSubscribe(STATION_ID);
    }
    document.addEventListener('ws:open', function() {
        if (typeof wsSubscribe === 'function') {
            wsSubscribe(STATION_ID);
        }
    });

    document.addEventListener('ws:sensor_data', function(e) {
        var d = e.detail;
        if (d.station_id !== STATION_ID) return;

        /* ── Cập nhật trạng thái online + thời gian ── */
        var badge = document.getElementById('status-badge');
        var lastSeen = document.getElementById('last-seen-text');
        if (badge) {
            badge.textContent = 'Online';
            badge.className = 'badge bg-success';
            badge.style.cssText = 'font-size:0.9rem; padding: 6px 14px;';
        }
        if (lastSeen) {
            var now = new Date();
            var dd = String(now.getDate()).padStart(2, '0');
            var mm = String(now.getMonth() + 1).padStart(2, '0');
            var hh = String(now.getHours()).padStart(2, '0');
            var mi = String(now.getMinutes()).padStart(2, '0');
            var timeStr = dd + '/' + mm + ' ' + hh + ':' + mi;
            lastSeen.textContent = timeStr;
            var infoCell = document.getElementById('info-last-seen');
            if (infoCell) infoCell.textContent = timeStr;
        }

        var data = d.data || {};
        var groupMap = {
            'analog': 'analog', 'encoder': 'encoder', 'di': 'di',
            'rs485_1': 'rs485_1', 'rs485_2': 'rs485_2',
            'tcp': 'tcp', 'iec62056': 'iec62056'
        };
        for (var group in data) {
            var prefix = groupMap[group];
            if (!prefix) continue;
            var channels = data[group];
            for (var ch in channels) {
                var val = channels[ch];
                var rawEl = document.getElementById('raw-' + prefix + '-' + ch);
                var realEl = document.getElementById('real-' + prefix + '-' + ch);
                var tsEl = document.getElementById('ts-' + prefix + '-' + ch);
                if (val === null) {
                    if (rawEl) _setReadout(rawEl, 'ERR');
                    if (realEl) _setReadout(realEl, 'ERR');
                    if (tsEl) _setReadout(tsEl, '--');
                } else if (val) {
                    if (rawEl) _setReadout(rawEl, val.raw !== null && val.raw !== undefined ? val.raw : '--');
                    if (realEl) _setReadout(realEl, val.real !== null && val.real !== undefined ? val.real : '--');
                    if (tsEl && val.ts) _setReadout(tsEl, val.ts);
                    // Update tooltip ts trên ô raw/real
                    if (val.ts) {
                        if (rawEl) rawEl.title = '⏱ ' + val.ts;
                        if (realEl) realEl.title = '⏱ ' + val.ts;
                    }
                }
            }
        }
    });

    /* ── Auto-off debug khi rời trang ─────────── */
    window.__debugOn = dataEl.dataset.debugOn === 'true';

    window.addEventListener('beforeunload', function() {
        if (!window.__debugOn) return;
        var fd = new FormData();
        fd.append('action', 'disable_debug');
        fd.append('csrfmiddlewaretoken', CSRF_TOKEN);
        navigator.sendBeacon(window.location.href, fd);
    });

    /* ── Remote CMD ──────────────────────────────── */
    window.sendCmd = function(cmd, extra) {
        var confirmMsg = {
            'reset': 'Xác nhận khởi động lại thiết bị?',
            'set_wifi': 'Cập nhật WiFi cho thiết bị?',
            'set_mqtt': 'Cập nhật MQTT broker cho thiết bị?',
        };
        if (!confirm(confirmMsg[cmd] || 'Gửi lệnh?')) return;

        var payload = Object.assign({cmd: cmd}, extra);

        if (cmd === 'set_wifi' && !extra.ssid) {
            alert('Vui lòng nhập SSID'); return;
        }
        if (cmd === 'set_mqtt' && !extra.host) {
            alert('Vui lòng nhập Host/IP'); return;
        }

        var resultEl = document.getElementById('cmd-result');
        resultEl.style.display = 'block';
        resultEl.innerHTML = '<span class="text-muted"><i class="fas fa-spinner fa-spin mr-1"></i>Đang gửi...</span>';

        fetch(CMD_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': CSRF_TOKEN,
            },
            body: JSON.stringify(payload),
        })
        .then(function(r) { return r.json(); })
        .then(function(data) {
            if (data.ok) {
                resultEl.innerHTML = '<span class="text-success"><i class="fas fa-check-circle mr-1"></i>Lệnh <strong>' + cmd + '</strong> đã gửi thành công.</span>';
            } else {
                resultEl.textContent = data.error || 'Lỗi không xác định';
            }
        })
        .catch(function() {
            resultEl.innerHTML = '<span class="text-danger"><i class="fas fa-times-circle mr-1"></i>Lỗi kết nối server.</span>';
        });
    };

    /* ── OTA Firmware ──────────────────────────────── */
    var uploadForm = document.getElementById('ota-upload-form');
    if (uploadForm) {
        uploadForm.addEventListener('submit', function(e) {
            e.preventDefault();
            var btn = document.getElementById('btn-upload-fw');
            btn.disabled = true;
            btn.innerHTML = '<i class="fas fa-spinner fa-spin mr-1"></i>Uploading...';

            fetch(window.location.href, {
                method: 'POST',
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                body: new FormData(uploadForm)
            })
            .then(function(r) { return r.json(); })
            .then(function(data) {
                (data.messages || []).forEach(function(m) { showToast(m.text, m.level); });
                if (data.firmware) {
                    var fw = data.firmware;
                    var infoEl = document.getElementById('fw-upload-info');
                    var infoText = 'Đã upload lúc ' + fw.uploaded_at + ' — SHA256: ' + fw.checksum.substring(0, 16) + '…';
                    if (infoEl) {
                        infoEl.textContent = '';
                        var icon = document.createElement('i');
                        icon.className = 'fas fa-check-circle text-success mr-1';
                        infoEl.appendChild(icon);
                        infoEl.appendChild(document.createTextNode(infoText));
                    }
                    var otaBtn = document.getElementById('btn-ota-update');
                    if (otaBtn) otaBtn.disabled = false;
                }
            })
            .catch(function() { showToast('Lỗi upload firmware.', 'error'); })
            .finally(function() {
                btn.disabled = false;
                btn.innerHTML = '<i class="fas fa-upload mr-1"></i>Upload';
            });
        });
    }

    /* Console log helper */
    var consoleEl = document.getElementById('ota-console-lines');
    function otaLog(text, color) {
        if (!consoleEl) return;
        var now = new Date();
        var ts = now.toLocaleTimeString('vi-VN', {hour:'2-digit', minute:'2-digit', second:'2-digit'});
        var div = document.createElement('div');
        div.style.color = color || '#d4d4d4';
        div.textContent = '> [' + ts + '] ' + text;
        consoleEl.appendChild(div);
        var container = document.getElementById('ota-console');
        if (container) container.scrollTop = container.scrollHeight;
    }
    window.otaLog = otaLog;

    /* Listen for OTA WebSocket events */
    document.addEventListener('ws:ota_log', function(e) {
        var d = e.detail;
        if (d.station_id !== STATION_ID) return;

        var colorMap = {
            'downloading': '#569cd6', 'flashing': '#dcdcaa',
            'rebooting': '#ce9178', 'done': '#6a9955',
            'failed': '#f44747', 'pending': '#808080', 'sent': '#808080',
        };
        otaLog(d.message, colorMap[d.ota_status] || '#d4d4d4');

        var btn = document.getElementById('btn-ota-update');
        if (btn && (d.ota_status === 'done' || d.ota_status === 'failed')) {
            btn.disabled = false;
            btn.innerHTML = '<i class="fas fa-cloud-download-alt mr-1"></i>Cập nhật OTA';
        }
    });

    window.startOtaUpdate = function() {
        var modal = document.getElementById('modal-ota-confirm');
        if (modal) new bootstrap.Modal(modal).show();
    };

    window.doOtaUpdate = function() {
        var modalEl = document.getElementById('modal-ota-confirm');
        var modal = bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();

        var btn = document.getElementById('btn-ota-update');
        btn.disabled = true;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin mr-1"></i>Đang gửi...';
        otaLog('Đang gửi lệnh OTA update...', '#808080');

        var fd = new FormData();
        fd.append('action', 'ota_update');
        fd.append('csrfmiddlewaretoken', CSRF_TOKEN);

        fetch(window.location.href, {
            method: 'POST',
            headers: { 'X-Requested-With': 'XMLHttpRequest' },
            body: fd
        })
        .then(function(r) {
            if (!r.ok) { otaLog('Server trả lỗi HTTP ' + r.status, '#f44747'); }
            return r.json();
        })
        .then(function(data) {
            (data.messages || []).forEach(function(m) { showToast(m.text, m.level); });
        })
        .catch(function(err) {
            otaLog('LỖI: Không thể kết nối server. (' + err.message + ')', '#f44747');
            btn.disabled = false;
            btn.innerHTML = '<i class="fas fa-cloud-download-alt mr-1"></i>Cập nhật OTA';
        });
    };

})();
