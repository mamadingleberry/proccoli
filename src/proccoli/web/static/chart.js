// The usage chart: each device's line from 0 to 100 %, over the chosen
// range, on a <canvas>. Gaps (nothing recorded) are left empty.

const PAD = { left: 44, right: 12, top: 10, bottom: 26 };

function css(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function timeLabel(ms, rangeMs) {
  const d = new Date(ms);
  if (rangeMs > 2 * 86400e3) {
    return d.toLocaleDateString(undefined, { weekday: "short", day: "numeric" });
  }
  return d.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
}

// series: [{ color, points: [[timeMs, percent or null], ...] }]
export function drawChart(canvas, startMs, endMs, series) {
  const ratio = window.devicePixelRatio || 1;
  const width = canvas.clientWidth;
  const height = canvas.clientHeight || 320;
  if (canvas.width !== Math.round(width * ratio)) canvas.width = Math.round(width * ratio);
  if (canvas.height !== Math.round(height * ratio)) canvas.height = Math.round(height * ratio);
  const g = canvas.getContext("2d");
  g.setTransform(ratio, 0, 0, ratio, 0, 0);
  g.clearRect(0, 0, width, height);
  const w = width - PAD.left - PAD.right;
  const h = height - PAD.top - PAD.bottom;
  const x = (t) => PAD.left + ((t - startMs) / (endMs - startMs)) * w;
  const y = (v) => PAD.top + h - (Math.max(0, Math.min(100, v)) / 100) * h;

  g.font = "12px system-ui, sans-serif";
  g.fillStyle = css("--dim");
  g.strokeStyle = css("--line");
  g.lineWidth = 1;
  g.textAlign = "right";
  g.textBaseline = "middle";
  for (const v of [0, 25, 50, 75, 100]) {
    g.beginPath();
    g.moveTo(PAD.left, Math.round(y(v)) + 0.5);
    g.lineTo(PAD.left + w, Math.round(y(v)) + 0.5);
    g.stroke();
    g.fillText(`${v} %`, PAD.left - 6, y(v));
  }
  g.textAlign = "center";
  g.textBaseline = "top";
  const ticks = 5;
  for (let i = 0; i <= ticks; i++) {
    const t = startMs + ((endMs - startMs) * i) / ticks;
    g.textAlign = i === 0 ? "left" : i === ticks ? "right" : "center";
    g.fillText(i === ticks ? "now" : timeLabel(t, endMs - startMs), x(t), PAD.top + h + 6);
  }

  g.lineWidth = 2;
  g.lineJoin = "round";
  for (const s of series) {
    g.strokeStyle = s.color;
    g.beginPath();
    let drawing = false;
    for (const [t, v] of s.points) {
      if (v === null || v === undefined || t < startMs) {
        drawing = false;
        continue;
      }
      if (drawing) g.lineTo(x(t), y(v));
      else g.moveTo(x(t), y(v));
      drawing = true;
    }
    g.stroke();
  }
}
