// Replays a real answer we recorded, at the speed we measured on our Mac. Data: window.REPLAY.
(function () {
  const R = window.REPLAY; if (!R) return;
  const box = document.querySelector('.replay'); if (!box) return;
  const out = box.querySelector('.out'), bar = box.querySelector('.bar'), meter = box.querySelector('.meter');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let timer = null, run = 0;
  function play(i) {
    const r = R[i];
    bar.querySelectorAll('button').forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
    meter.innerHTML = '<span><b>' + r.cps + '</b> ตัวอักษรไทย/วินาที</span><span><b>' + r.tps + '</b> โทเคน/วินาที</span><span>เริ่มตอบหลัง ' + r.first + ' วินาที</span>';
    clearTimeout(timer); const me = ++run; out.textContent = '';
    if (reduce) { out.textContent = r.text; return; }
    const chars = Array.from(r.text), per = 1000 / (chars.length / r.genS);
    let k = 0, t0 = null;
    function step(ts) {
      if (me !== run) return;
      if (t0 === null) t0 = ts;
      const n = Math.min(chars.length, Math.floor((ts - t0) / per));
      if (n > k) { out.textContent = chars.slice(0, n).join(''); k = n; }
      if (k < chars.length) requestAnimationFrame(step);
    }
    timer = setTimeout(() => requestAnimationFrame(step), r.first * 1000);
  }
  R.forEach((r, i) => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = r.label;
    b.addEventListener('click', () => play(i)); bar.appendChild(b);
  });
  play(0);
})();
