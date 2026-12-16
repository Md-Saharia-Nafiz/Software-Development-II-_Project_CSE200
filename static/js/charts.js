/*
 * charts.js — BloodLink offline chart engine
 *
 * The Java version loaded Chart.js from the internet (CDN). A desktop app must
 * also work without internet, so this small file draws the same charts with the
 * HTML5 <canvas> API. It understands the subset of the Chart.js config that
 * monthly-analysis.js uses:
 *     type: "line"     (smooth curve, filled area, points)
 *     type: "doughnut" (cutout ring with legend on the right)
 *     type: "bar"      (with options.indexAxis = "y" for horizontal bars)
 * Hovering a point or bar shows a tooltip.
 */
(function (global) {
  "use strict";

  const FONT = "'Segoe UI', Arial, sans-serif";
  const TEXT = "#5b6478";
  const GRID = "#eceef3";

  function niceMax(v) {
    if (v <= 5) return 5;
    const pow = Math.pow(10, Math.floor(Math.log10(v)));
    const n = v / pow;
    const step = n <= 1 ? 1 : n <= 2 ? 2 : n <= 5 ? 5 : 10;
    return step * pow;
  }

  function hexToRgba(hex, alpha) {
    if (!hex || hex[0] !== "#") return hex;
    let h = hex.slice(1);
    if (h.length === 8) { alpha = parseInt(h.slice(6, 8), 16) / 255; h = h.slice(0, 6); }
    if (h.length === 3) h = h.split("").map(c => c + c).join("");
    const n = parseInt(h, 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${alpha})`;
  }

  function roundRect(ctx, x, y, w, h, r) {
    r = Math.max(0, Math.min(r, w / 2, h / 2));
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function ellipsis(ctx, text, maxWidth) {
    text = String(text);
    if (ctx.measureText(text).width <= maxWidth) return text;
    while (text.length > 1 && ctx.measureText(text + "…").width > maxWidth) text = text.slice(0, -1);
    return text + "…";
  }

  class Chart {
    constructor(canvas, config) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.config = config;
      this.hit = [];          // hover targets
      this.hover = null;
      canvas.addEventListener("mousemove", e => this._onMove(e));
      canvas.addEventListener("mouseleave", () => { this.hover = null; this.draw(); });
      if (global.ResizeObserver) {
        new ResizeObserver(() => this.draw()).observe(canvas.parentElement || canvas);
      } else {
        global.addEventListener("resize", () => this.draw());
      }
      this.draw();
    }

    _onMove(e) {
      const r = this.canvas.getBoundingClientRect();
      const x = e.clientX - r.left, y = e.clientY - r.top;
      let found = null;
      for (const h of this.hit) {
        if (h.test(x, y)) { found = h; break; }
      }
      if (found !== this.hover) { this.hover = found; this.draw(); }
    }

    _setup() {
      const parent = this.canvas.parentElement;
      const w = parent ? parent.clientWidth : 400;
      const h = parent ? parent.clientHeight : 260;
      const dpr = global.devicePixelRatio || 1;
      this.canvas.width = Math.max(1, Math.round(w * dpr));
      this.canvas.height = Math.max(1, Math.round(h * dpr));
      this.canvas.style.width = w + "px";
      this.canvas.style.height = h + "px";
      this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      this.ctx.clearRect(0, 0, w, h);
      this.w = w; this.h = h;
    }

    draw() {
      this._setup();
      this.hit = [];
      const t = this.config.type;
      if (t === "line") this._line();
      else if (t === "doughnut") this._doughnut();
      else if (t === "bar") this._hbar();
      if (this.hover) this._tooltip(this.hover);
    }

    _legend(items, y) {
      const ctx = this.ctx;
      ctx.font = `10px ${FONT}`;
      const widths = items.map(i => ctx.measureText(i.label).width + 22);
      let x = (this.w - widths.reduce((a, b) => a + b, 0)) / 2;
      items.forEach((it, i) => {
        ctx.fillStyle = it.color;
        ctx.beginPath(); ctx.arc(x + 5, y, 4, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = TEXT; ctx.textBaseline = "middle"; ctx.textAlign = "left";
        ctx.fillText(it.label, x + 13, y);
        x += widths[i];
      });
    }

    _axisTitle(text, x, y, rotate) {
      if (!text) return;
      const ctx = this.ctx;
      ctx.save();
      ctx.font = `10px ${FONT}`; ctx.fillStyle = TEXT; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.translate(x, y);
      if (rotate) ctx.rotate(-Math.PI / 2);
      ctx.fillText(text, 0, 0);
      ctx.restore();
    }

    _scaleTitle(axis) {
      const s = ((this.config.options || {}).scales || {})[axis] || {};
      return s.title && s.title.display ? s.title.text : "";
    }

    // ---------------- LINE ----------------
    _line() {
      const ctx = this.ctx;
      const labels = this.config.data.labels;
      const ds = this.config.data.datasets[0];
      const values = ds.data.map(Number);
      const pad = { l: 46, r: 26, t: 12, b: 58 };
      const pw = this.w - pad.l - pad.r, ph = this.h - pad.t - pad.b;
      const max = niceMax(Math.max(1, ...values));
      const steps = 5;

      ctx.font = `10px ${FONT}`;
      for (let i = 0; i <= steps; i++) {
        const v = (max / steps) * i;
        const y = pad.t + ph - (v / max) * ph;
        ctx.strokeStyle = GRID; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(pad.l, y); ctx.lineTo(pad.l + pw, y); ctx.stroke();
        ctx.fillStyle = TEXT; ctx.textAlign = "right"; ctx.textBaseline = "middle";
        ctx.fillText(Number.isInteger(v) ? v : v.toFixed(1), pad.l - 6, y);
      }
      const pts = values.map((v, i) => ({
        x: pad.l + (labels.length === 1 ? pw / 2 : (pw * i) / (labels.length - 1)),
        y: pad.t + ph - (v / max) * ph, v, label: labels[i]
      }));
      ctx.fillStyle = TEXT; ctx.textAlign = "center"; ctx.textBaseline = "top";
      pts.forEach(p => ctx.fillText(p.label, p.x, pad.t + ph + 6));

      const path = new Path2D();
      pts.forEach((p, i) => {
        if (i === 0) { path.moveTo(p.x, p.y); return; }
        const p0 = pts[i - 1], dx = (p.x - p0.x) * 0.4;
        path.bezierCurveTo(p0.x + dx, p0.y, p.x - dx, p.y, p.x, p.y);
      });
      if (ds.fill) {
        const area = new Path2D(path);
        area.lineTo(pts[pts.length - 1].x, pad.t + ph);
        area.lineTo(pts[0].x, pad.t + ph);
        area.closePath();
        ctx.fillStyle = hexToRgba(ds.backgroundColor, 0.13);
        ctx.fill(area);
      }
      ctx.strokeStyle = ds.borderColor; ctx.lineWidth = ds.borderWidth || 2.5;
      ctx.stroke(path);

      pts.forEach(p => {
        const active = this.hover && this.hover.p === p;
        ctx.fillStyle = ds.pointBackgroundColor || ds.borderColor;
        ctx.beginPath(); ctx.arc(p.x, p.y, active ? 6 : 4, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.5; ctx.stroke();
        this.hit.push({ p, test: (x) => Math.abs(x - p.x) < Math.max(12, pw / labels.length / 2),
                        x: p.x, y: p.y, title: p.label, text: `${ds.label}: ${p.v}`, color: ds.borderColor });
      });

      this._axisTitle(this._scaleTitle("x"), pad.l + pw / 2, pad.t + ph + 26);
      this._axisTitle(this._scaleTitle("y"), 11, pad.t + ph / 2, true);
      this._legend([{ label: ds.label, color: ds.borderColor }], this.h - 9);
    }

    // ---------------- DOUGHNUT ----------------
    _doughnut() {
      const ctx = this.ctx;
      const labels = this.config.data.labels;
      const ds = this.config.data.datasets[0];
      const values = ds.data.map(Number);
      const total = values.reduce((a, b) => a + b, 0) || 1;
      const legendW = 90;
      const cx = (this.w - legendW) / 2, cy = this.h / 2;
      const outer = Math.max(20, Math.min(cx, cy) - 10);
      const cutout = parseFloat((this.config.options || {}).cutout || "62%") / 100;
      const inner = outer * cutout;
      let a = -Math.PI / 2;

      values.forEach((v, i) => {
        const slice = (v / total) * Math.PI * 2;
        const color = ds.backgroundColor[i % ds.backgroundColor.length];
        const active = this.hover && this.hover.i === i;
        const r = active ? outer + 5 : outer;
        if (slice > 0) {
          ctx.beginPath();
          ctx.arc(cx, cy, r, a, a + slice);
          ctx.arc(cx, cy, inner, a + slice, a, true);
          ctx.closePath();
          ctx.fillStyle = color; ctx.fill();
          ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke();
        }
        const start = a, end = a + slice;
        this.hit.push({
          i, color, title: labels[i], text: `${labels[i]}: ${v}`,
          x: cx + Math.cos((start + end) / 2) * outer, y: cy + Math.sin((start + end) / 2) * outer,
          test: (x, y) => {
            if (slice <= 0) return false;
            const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy);
            if (d < inner || d > outer + 5) return false;
            let ang = Math.atan2(dy, dx);
            while (ang < -Math.PI / 2) ang += Math.PI * 2;
            return ang >= start && ang < end;
          }
        });
        a += slice;
      });

      ctx.font = `bold 22px ${FONT}`; ctx.fillStyle = "#253047";
      ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(values.reduce((p, c) => p + c, 0), cx, cy - 6);
      ctx.font = `10px ${FONT}`; ctx.fillStyle = TEXT;
      ctx.fillText("donors", cx, cy + 13);

      ctx.font = `10px ${FONT}`;
      const lx = this.w - legendW + 6;
      const startY = cy - (labels.length * 18) / 2 + 9;
      labels.forEach((l, i) => {
        ctx.fillStyle = ds.backgroundColor[i % ds.backgroundColor.length];
        ctx.beginPath(); ctx.arc(lx + 4, startY + i * 18, 4, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = TEXT; ctx.textAlign = "left"; ctx.textBaseline = "middle";
        ctx.fillText(`${l}  (${values[i]})`, lx + 13, startY + i * 18);
      });
    }

    // ---------------- HORIZONTAL BAR ----------------
    _hbar() {
      const ctx = this.ctx;
      const labels = this.config.data.labels;
      const ds = this.config.data.datasets[0];
      const values = ds.data.map(Number);
      ctx.font = `10px ${FONT}`;
      const labelW = Math.min(this.w * 0.38, Math.max(...labels.map(l => ctx.measureText(String(l)).width), 30) + 10);
      const pad = { l: labelW + 26, r: 18, t: 8, b: 56 };
      const pw = this.w - pad.l - pad.r, ph = this.h - pad.t - pad.b;
      const max = niceMax(Math.max(1, ...values));
      const steps = 5;

      for (let i = 0; i <= steps; i++) {
        const v = (max / steps) * i, x = pad.l + (v / max) * pw;
        ctx.strokeStyle = GRID; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(x, pad.t); ctx.lineTo(x, pad.t + ph); ctx.stroke();
        ctx.fillStyle = TEXT; ctx.textAlign = "center"; ctx.textBaseline = "top";
        ctx.fillText(Number.isInteger(v) ? v : v.toFixed(1), x, pad.t + ph + 5);
      }
      const slot = ph / Math.max(1, labels.length);
      const barH = Math.min(ds.maxBarThickness || 38, slot * 0.7);
      values.forEach((v, i) => {
        const y = pad.t + slot * i + (slot - barH) / 2;
        const bw = (v / max) * pw;
        const active = this.hover && this.hover.i === i;
        ctx.fillStyle = active ? hexToRgba(ds.backgroundColor, 0.8) : ds.backgroundColor;
        roundRect(ctx, pad.l, y, Math.max(bw, 2), barH, ds.borderRadius || 6);
        ctx.fill();
        ctx.fillStyle = TEXT; ctx.textAlign = "right"; ctx.textBaseline = "middle";
        ctx.fillText(ellipsis(ctx, labels[i], labelW), pad.l - 6, y + barH / 2);
        this.hit.push({ i, color: ds.backgroundColor, title: labels[i], text: `${ds.label}: ${v}`,
                        x: pad.l + bw, y: y + barH / 2,
                        test: (x, yy) => yy >= y && yy <= y + barH && x >= pad.l && x <= pad.l + pw });
      });

      this._axisTitle(this._scaleTitle("x"), pad.l + pw / 2, pad.t + ph + 26);
      this._axisTitle(this._scaleTitle("y"), 11, pad.t + ph / 2, true);
      this._legend([{ label: ds.label, color: ds.backgroundColor }], this.h - 9);
    }

    _tooltip(h) {
      const ctx = this.ctx;
      ctx.font = `bold 11px ${FONT}`;
      const tw = Math.max(ctx.measureText(String(h.title)).width, ctx.measureText(h.text).width) + 20;
      const th = 40;
      let x = h.x + 10, y = h.y - th - 8;
      if (x + tw > this.w) x = h.x - tw - 10;
      if (x < 0) x = 4;
      if (y < 0) y = h.y + 10;
      ctx.fillStyle = "rgba(37,48,71,.92)";
      roundRect(ctx, x, y, tw, th, 6); ctx.fill();
      ctx.fillStyle = "#fff"; ctx.textAlign = "left"; ctx.textBaseline = "top";
      ctx.fillText(String(h.title), x + 10, y + 7);
      ctx.font = `11px ${FONT}`;
      ctx.fillStyle = h.color; ctx.fillRect(x + 10, y + 25, 8, 8);
      ctx.fillStyle = "#fff"; ctx.fillText(h.text, x + 23, y + 23);
    }
  }

  global.Chart = Chart;
})(window);
