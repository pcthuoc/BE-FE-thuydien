/**
 * calculated-list.js — Config modal logic for calculated values page
 */
(function() {
    function el(id) { return document.getElementById(id); }

    function loadSensors(stationId, targetSelectId, keepFirst, selectedValue) {
        var select = el(targetSelectId);
        var firstOption = keepFirst
            ? '<option value="">-- Không cần --</option>'
            : '<option value="">-- Chọn sensor --</option>';

        if (!stationId) {
            select.innerHTML = '<option value="">-- Chọn trạm trước --</option>';
            return;
        }

        fetch('/api/stations/' + stationId + '/sensors/')
            .then(function(resp) { return resp.json(); })
            .then(function(data) {
                select.innerHTML = firstOption;
                data.groups.forEach(function(group) {
                    var optgroup = document.createElement('optgroup');
                    optgroup.label = group.label;
                    group.sensors.forEach(function(s) {
                        var opt = document.createElement('option');
                        opt.value = String(s.id);
                        opt.textContent = s.code + ' - ' + s.name + (s.unit ? ' (' + s.unit + ')' : '');
                        optgroup.appendChild(opt);
                    });
                    select.appendChild(optgroup);
                });
                if (selectedValue) {
                    select.value = String(selectedValue);
                }
            });
    }

    el('add_turbine_station').addEventListener('change', function() {
        loadSensors(this.value, 'add_turbine_sensor', false, null);
    });

    el('add_rain_station').addEventListener('change', function() {
        loadSensors(this.value, 'add_rain_sensor', false, null);
    });

    el('config_source_station').addEventListener('change', function() {
        loadSensors(this.value, 'config_source_sensor', false, null);
    });

    el('config_secondary_station').addEventListener('change', function() {
        loadSensors(this.value, 'config_secondary_sensor', true, null);
    });

    // Listen to modal open and read data attributes from trigger button
    var configModal = el('configModal');
    if (configModal) {
        configModal.addEventListener('show.bs.modal', function(event) {
            var btn = event.relatedTarget;
            if (!btn) return;

            var calcId = btn.getAttribute('data-calc-id');
            var code = btn.getAttribute('data-code');
            var name = btn.getAttribute('data-name');
            var method = btn.getAttribute('data-method');
            var sourceSensorId = btn.getAttribute('data-source-sensor');
            var secondarySensorId = btn.getAttribute('data-secondary-sensor');
            var tableId = btn.getAttribute('data-table');
            var formula = btn.getAttribute('data-formula');
            var sourceStationId = btn.getAttribute('data-source-station');
            var secondaryStationId = btn.getAttribute('data-secondary-station');
            var sourceCalculatedId = btn.getAttribute('data-source-calculated');
            var secondaryCalculatedId = btn.getAttribute('data-secondary-calculated');

            el('config_calc_id').value = calcId;
            el('config_title').textContent = name + ' (' + code + ')';
            el('config_cv_name').value = name;

            // Hide all panels first
            el('config-interpolation').style.display = 'none';
            el('config-formula').style.display = 'none';
            el('config-auto').style.display = 'none';
            el('config-balance-fields').style.display = 'none';
            el('config-moving-avg-source').style.display = 'none';
            el('config-sum').style.display = 'none';

            // Disable all competing selects to prevent duplicate POST values
            el('config_source_calculated').disabled = true;
            el('config_secondary_calculated').disabled = true;
            el('config_balance_source').disabled = true;
            el('config_moving_avg_source').disabled = true;

            if (method === 'formula') {
                el('config-formula').style.display = '';
                el('config_submit_btn').style.display = '';
                el('config_source_calculated').disabled = false;
                el('config_secondary_calculated').disabled = false;
                if (sourceCalculatedId) el('config_source_calculated').value = sourceCalculatedId;
                if (secondaryCalculatedId) el('config_secondary_calculated').value = secondaryCalculatedId;

            } else if (method === 'balance') {
                el('config-auto').style.display = '';
                el('config-balance-fields').style.display = '';
                el('config_balance_source').disabled = false;
                el('config_submit_btn').style.display = '';
                if (sourceCalculatedId) el('config_balance_source').value = sourceCalculatedId;
                el('config_balance_formula').value = formula || '';

            } else if (method === 'moving_avg') {
                el('config-auto').style.display = '';
                el('config-moving-avg-source').style.display = '';
                el('config_submit_btn').style.display = '';
                el('config_moving_avg_source').disabled = false;
                if (sourceCalculatedId) el('config_moving_avg_source').value = sourceCalculatedId;

            } else if (method === 'sum') {
                el('config-sum').style.display = '';
                el('config_submit_btn').style.display = '';
                var sumFormula = btn.getAttribute('data-sum-formula') || '';
                el('config_sum_formula').value = sumFormula;

            } else {
                // interpolation / direct
                el('config-interpolation').style.display = '';
                el('config_submit_btn').style.display = '';

                if (sourceStationId) {
                    el('config_source_station').value = sourceStationId;
                    loadSensors(sourceStationId, 'config_source_sensor', false, sourceSensorId);
                } else {
                    el('config_source_station').value = '';
                    el('config_source_sensor').innerHTML = '<option value="">-- Chọn trạm trước --</option>';
                }

                if (secondaryStationId) {
                    el('config_secondary_station').value = secondaryStationId;
                    loadSensors(secondaryStationId, 'config_secondary_sensor', true, secondarySensorId);
                } else {
                    el('config_secondary_station').value = '';
                    el('config_secondary_sensor').innerHTML = '<option value="">-- Không cần --</option>';
                }

                el('config_interpolation_table').value = tableId || '';
            }
        });
    }
})();

function appendSumCode(code) {
    var input = document.getElementById('config_sum_formula');
    if (!input) return;
    var current = input.value.trim();
    var parts = current ? current.split(',').map(function(s) { return s.trim(); }) : [];
    if (parts.indexOf(code) === -1) {
        parts.push(code);
        input.value = parts.join(',');
    }
}

