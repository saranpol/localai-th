// Cost calculator: own hardware vs a monthly subscription. Data is inlined by build.py as window.CALC.
(function () {
  const D = window.CALC; if (!D) return;
  const $ = (id) => document.getElementById(id);
  const fmt = (n) => Math.round(n).toLocaleString('th-TH');
  const hw = $('c-hw'), price = $('c-price'), months = $('c-months'), resale = $('c-resale'),
        hours = $('c-hours'), watts = $('c-watts'), rate = $('c-rate'), sub = $('c-sub');
  D.hardware.forEach((h, i) => hw.add(new Option(h.label, i)));
  D.subs.forEach((s, i) => sub.add(new Option(s.name + ' (฿' + fmt(s.thb) + '/เดือน)', i)));
  sub.value = String(D.subs.findIndex((s) => s.id === 'chatgpt-plus'));
  rate.value = D.rate;
  function pick() { const h = D.hardware[+hw.value]; price.value = h.price; watts.value = h.watts; calc(); }
  function calc() {
    const p = +price.value || 0, m = Math.max(1, +months.value || 36), r = Math.min(90, Math.max(0, +resale.value || 0)) / 100;
    const w = +watts.value || 0, hrs = +hours.value || 0, kwh = +rate.value || 0;
    const s = D.subs[+sub.value];
    const hwMonth = p * (1 - r) / m;
    const elecMonth = w * hrs * 30 / 1000 * kwh;
    const local = hwMonth + elecMonth;
    $('r-hw').textContent = '฿' + fmt(hwMonth);
    $('r-elec').textContent = '฿' + fmt(elecMonth);
    $('r-local').textContent = '฿' + fmt(local);
    $('r-sub').textContent = '฿' + fmt(s.thb);
    const saving = s.thb - elecMonth;
    let v;
    if (p === 0) v = 'ใช้เครื่องที่มีอยู่: จ่ายแค่ค่าไฟราว ฿' + fmt(elecMonth) + ' ต่อเดือน ถูกกว่า ' + s.name + ' แน่นอน แต่โมเดลที่รันได้จะเก่งน้อยกว่า ดูผลวัดก่อนตัดสินใจ';
    else if (saving <= 0) v = 'ไม่มีวันคุ้ม: ค่าไฟต่อเดือนสูงกว่าค่าสมาชิก ' + s.name + ' อยู่แล้ว';
    else {
      const be = p * (1 - r) / saving;
      v = (be <= m ? 'คืนทุนในราว ' : 'ไม่คืนทุนภายใน ' + m + ' เดือน: ต้องใช้ราว ') + fmt(be) + ' เดือน (' + (be / 12).toFixed(1) + ' ปี) เมื่อเทียบกับจ่าย ' + s.name + ' ทุกเดือน';
    }
    $('r-verdict').textContent = v;
  }
  hw.addEventListener('change', pick);
  [price, months, resale, hours, watts, rate, sub].forEach((el) => el.addEventListener('input', calc));
  sub.addEventListener('change', calc);
  pick();
})();
