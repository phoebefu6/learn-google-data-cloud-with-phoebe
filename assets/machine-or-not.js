/* Where did the money go? One machine that is always on, beside paying for each run. Prices: Iowa, 25 December 2026. */
(function () {
  var MACHINE = 0.13402284 + 4 * 0.01;               // dollars an hour
  var RUN = 12 * 0.06 + 1200 * 0.000054795;          // dollars an hour while a run lasts: 12 units and 1,200 GB of work space
  function month(minutes, perDay) {
    var busy = minutes * perDay / 1440;
    return { busy: busy, fits: busy <= 1, machine: MACHINE * 730, runs: RUN * Math.max(1, minutes) / 60 * perDay * 30, even: MACHINE / RUN };
  }
  if (typeof module !== "undefined") { module.exports = { month: month }; return; }
  var root = document.getElementById("machineornot");
  if (!root) return;
  function pick(k, o, on) { return '<select data-k="' + k + '">' + o.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === on ? " selected" : "") + ">" + x[1] + "</option>"; }).join("") + "</select>"; }
  function usd(x) { return "$" + (x < 10 ? x.toFixed(2) : Math.round(x).toLocaleString("en-US")); }
  root.innerHTML = "<h4>Where did the money go?</h4>" +
    '<div class="cost-grid"><label>One run takes' + pick("minutes", [[1, "1 minute"], [5, "5 minutes"], [20, "20 minutes"], [60, "1 hour"]], 5) +
    "</label><label>How often" + pick("perday", [[1, "once a night"], [4, "4 times a day"], [24, "every hour"], [96, "every 15 minutes"]], 1) + "</label></div>" +
    '<ul class="lanes money"></ul><p class="lane-key"><span><i class="big"></i>working</span><span><i class="idle"></i>paid, but waiting</span></p>' +
    '<div class="cost-out" aria-live="polite"></div><p class="cost-foot">A simple model of one month: one e2-standard-4 machine with Spark, against the smallest run without a machine (12 CPUs). It gives both the same minutes per run. Storage for your data is the same on both sides, and is left out.</p>';
  function val(k) { return +root.querySelector('[data-k="' + k + '"]').value; }
  function draw() {
    var m = month(val("minutes"), val("perday")), top = Math.max(m.machine, m.runs), out = root.querySelector(".cost-out"), list = root.querySelector(".lanes");
    if (!m.fits) {
      list.innerHTML = "";
      out.innerHTML = "<strong>It does not fit</strong> on one machine: the runs need more than 24 hours a day. Without a machine they can overlap, for " + usd(m.runs) + " a month.";
      return;
    }
    function bar(name, total, busy) {
      return "<li><span>" + name + '</span><span class="track" style="width:' + Math.max(4, total / top * 100).toFixed(2) + '%"><i class="big" style="left:0;width:' + (busy * 100).toFixed(2) + '%"></i></span></li>';
    }
    list.innerHTML = bar("Machine", m.machine, m.busy) + bar("Each run", m.runs, 1);
    var share = m.busy < 0.01 ? "less than 1%" : Math.round(m.busy * 100) + "%", cheap = m.runs < m.machine;
    out.innerHTML = cheap
      ? "<strong>" + usd(m.runs) + " a month</strong> if you pay for each run. The machine would cost " + usd(m.machine) + ", and work " + share + " of the time."
      : "<strong>" + usd(m.machine) + " a month</strong> for the machine, which works " + share + " of the time. Paying for each run would cost " + usd(m.runs) + ".";
  }
  root.addEventListener("change", draw);
  draw();
})();
