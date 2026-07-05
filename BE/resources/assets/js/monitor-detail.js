// monitor-detail.js — Realtime WebSocket update cho trang /monitor/

const CV_DOM = {
  "Q_vao_ho":   { summary: ".summary-qvao",    rows: [{ val: ".row-qvao-val",      time: ".row-qvao-time",      dec: 2 }] },
  "Q_vao_tbt":  {                               rows: [{ val: ".row-qvaotbt-val",   time: ".row-qvaotbt-time",   dec: 2 }] },
  "Q_vao_dubao":{ rows: [{ val: ".row-qvaodb-val",    time: ".row-qvaodb-time",    dec: 3 }] },
  "Z_ho":       { summary: ".summary-zho",     rows: [{ val: ".row-zho-val",       time: ".row-zho-time",       dec: 3 }] },
  "V_ho":       {                               rows: [{ val: ".row-vho-val",       time: ".row-vho-time",       dec: 0 }] },
  "Z_haluu":    {                               rows: [{ val: ".row-zhaluu-val",    time: ".row-zhaluu-time",    dec: 3 }] },
  "Q_H1":       {                               rows: [{ val: ".row-qh1-val",       time: ".row-qh1-time",       dec: 3 }] },
  "Q_H2":       {                               rows: [{ val: ".row-qh2-val",       time: ".row-qh2-time",       dec: 3 }] },
  "Q_phat":     { summary: ".summary-qphat" },
  "Q_tran_td":  {                               rows: [{ val: ".row-qtd-val",       time: ".row-qtd-time",       dec: 3 }] },
  "A_XTT_xa":   {                               rows: [{ val: ".row-axtt-val",      time: ".row-axtt-time",      dec: 3 }] },
  "Q_XTT_xa":   { summary: ".summary-qxtt",   rows: [{ val: ".row-qxtt-val",       time: ".row-qxtt-time",      dec: 3 }] },
  "A_XTT_tt":   {                               rows: [{ val: ".row-axtttt-val",    time: ".row-axtttt-time",    dec: 3 }] },
  "Q_XTT_tt":   { summary: ".summary-qxtttt", rows: [{ val: ".row-qxtttt-val",     time: ".row-qxtttt-time",    dec: 3 }] },
  "Q_xa":       { summary: ".summary-qxa" },
  "Mua_1":      {                               rows: [{ val: ".row-mua1-val",      time: ".row-mua1-time",      dec: 0 }] },
  "Mua_2":      {                               rows: [{ val: ".row-mua2-val",      time: ".row-mua2-time",      dec: 0 }] },
};

function fmtNum(v, dec) {
  if (v === null || v === undefined) return "--";
  return parseFloat(v).toFixed(dec);
}

function fmtTime(iso) {
  if (!iso) return "--";
  const d = new Date(iso);
  const pad = n => String(n).padStart(2, "0");
  return `${pad(d.getDate())}/${pad(d.getMonth()+1)}/${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

// Đánh dấu phần tử nháy đỏ khi giá trị null / chưa tính được
function setValNull(el, isNull) {
  if (!el) return;
  if (isNull) {
    el.classList.add("val-null");
  } else {
    el.classList.remove("val-null");
  }
}

function applySnapshot(values) {
  for (const [code, cfg] of Object.entries(CV_DOM)) {
    const v = values[code];

    if (cfg.summary) {
      const el = document.querySelector(cfg.summary);
      if (el) {
        if (!v || v.value === null || v.value === undefined) {
          el.textContent = "--";
          setValNull(el, true);
        } else {
          el.textContent = parseFloat(v.value).toLocaleString("vi-VN", { maximumFractionDigits: 3 });
          setValNull(el, false);
        }
      }
    }

    if (cfg.rows) {
      cfg.rows.forEach(r => {
        const valEl  = document.querySelector(r.val);
        const timeEl = document.querySelector(r.time);
        if (!v || v.value === null || v.value === undefined) {
          if (valEl)  { valEl.textContent  = "--"; setValNull(valEl, true); }
          if (timeEl) { timeEl.textContent = "--"; }
        } else {
          if (valEl)  { valEl.textContent  = fmtNum(v.value, r.dec); setValNull(valEl, false); }
          if (timeEl) { timeEl.textContent = fmtTime(v.time); }
        }
      });
    }
  }

  // Q nhà máy tổng = Q_H1 + Q_H2 (fallback nếu Q_phat chưa có)
  const qh1   = values["Q_H1"]?.value ?? 0;
  const qh2   = values["Q_H2"]?.value ?? 0;
  const qphat = values["Q_phat"]?.value ?? (qh1 + qh2);
  const sumEl = document.querySelector(".summary-qphat");
  if (sumEl) sumEl.textContent = parseFloat(qphat).toLocaleString("vi-VN", { maximumFractionDigits: 3, minimumFractionDigits: 3 });

  // Nhấp nháy chỉ báo cập nhật
  const dot = document.getElementById("ws-live-dot");
  if (dot) {
    dot.classList.add("live-pulse");
    setTimeout(() => dot.classList.remove("live-pulse"), 1200);
  }
}

// Khi load trang: quét các phần tử đang hiển thị "--" và đánh dấu nháy đỏ
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".data-value, .summary-value, .column-value").forEach(el => {
    if (el.textContent.trim() === "--") setValNull(el, true);
  });
});

(function initWS() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  const url = `${proto}://${location.host}/ws/stations/`;
  let ws, retryDelay = 3000;

  function connect() {
    ws = new WebSocket(url);

    ws.onopen = () => {
      retryDelay = 3000;
      const dot = document.getElementById("ws-live-dot");
      if (dot) { dot.style.background = "#28a745"; dot.title = "Realtime: kết nối"; }
    };

    ws.onmessage = (e) => {
      try {
        const msg = JSON.parse(e.data);
        if (msg.type === "sensor_data" && msg.data?.type === "calculated_snapshot") {
          applySnapshot(msg.data.values);
        }
      } catch (err) {}
    };

    ws.onclose = () => {
      const dot = document.getElementById("ws-live-dot");
      if (dot) { dot.style.background = "#dc3545"; dot.title = "Realtime: mất kết nối"; }
      setTimeout(connect, retryDelay);
      retryDelay = Math.min(retryDelay * 2, 30000);
    };

    ws.onerror = () => ws.close();
  }

  connect();
})();
