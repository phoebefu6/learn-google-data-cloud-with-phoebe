/* One question, many answers. Invented sales, added up under every meaning that nobody has written down. */
(function () {
  /* Sales after the discount, in million dollars, per region. Order: March, April, May, June. */
  var SALES = { Singapore: [6.1, 6.6, 7.4, 8.3], Johor: [3.2, 3.1, 3.6, 4.2], Batam: [1.9, 2.2, 2.1, 2.8] };
  var SHOPS = { Singapore: 0.52, Johor: 0.18, Batam: 0 };   /* the part that Pellworth's own shops bought */
  var LINES = { year: [0, 1], own: [0, 1], area: [0, 1], cut: [0, 1] };   /* 0 is what Pellworth means */
  function sum(m) {
    var months = m.year ? [1, 2, 3] : [0, 1, 2], total = 0;
    ["Singapore", "Johor", "Batam"].slice(0, m.area ? 2 : 3).forEach(function (r) {
      months.forEach(function (i) { total += SALES[r][i] * (m.own ? 1 : 1 - SHOPS[r]); });
    });
    return Math.round(total * (m.cut ? 1 / 0.92 : 1) * 10) / 10;   /* before an 8% discount */
  }
  function answers(written) {
    var out = [{}];
    Object.keys(LINES).forEach(function (k) {
      var next = [];
      out.forEach(function (m) { (written[k] ? [0] : LINES[k]).forEach(function (v) { var c = Object.assign({}, m); c[k] = v; next.push(c); }); });
      out = next;
    });
    return out.map(sum).sort(function (a, b) { return a - b; });
  }
  if (typeof module !== "undefined") { module.exports = { answers: answers }; return; }
  var root = document.getElementById("onequestion");
  if (!root) return;
  function pick(k, label, line) {
    return "<label>" + label + '<select data-k="' + k + '"><option value="">nobody wrote it down</option><option value="1">' + line + "</option></select></label>";
  }
  root.innerHTML = "<h4>How many answers are left?</h4>" + '<div class="cost-grid">' +
    pick("year", "When is the second quarter?", "March to May") + pick("own", "Do our own shops count as customers?", "no, leave them out") +
    pick("area", "Which regions are the Straits area?", "Singapore, Johor and Batam") + pick("cut", "Is value_cents before the discount?", "no, after it") + "</div>" +
    '<ul class="tiles moves"></ul><div class="cost-out" aria-live="polite"></div><p class="cost-foot">Added up in your browser from invented sales. Each open line has two possible meanings here. In real life there can be more.</p>';
  function tile(cls, big, small) { return '<li class="' + cls + '"><strong>' + big + "</strong>" + small + "</li>"; }
  function draw() {
    var w = {};
    root.querySelectorAll("select").forEach(function (s) { w[s.getAttribute("data-k")] = !!s.value; });
    var a = answers(w), low = a[0], high = a[a.length - 1];
    var left = Object.keys(w).filter(function (k) { return !w[k]; }).length;
    root.querySelector(".tiles").innerHTML = tile(a.length > 1 ? "new" : "old", a.length, a.length > 1 ? "possible answers" : "answer") +
      tile("old", "$" + low.toFixed(1) + " M", "the lowest") + tile("old", "$" + high.toFixed(1) + " M", "the highest") +
      tile(left ? "new" : "old", left, left === 1 ? "line is missing" : "lines are missing");
    root.querySelector(".cost-out").innerHTML = a.length > 1 ?
      "<strong>The highest is " + (high / low).toFixed(1) + " times the lowest.</strong> Every one of these queries runs without an error." :
      "<strong>One question, one answer.</strong> Now the agent has nothing left to guess.";
  }
  root.addEventListener("change", draw);
  draw();
})();
