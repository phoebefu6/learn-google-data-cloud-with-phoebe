/* Why is it still running? A fixed amount of work, cut into pieces, and given to whichever CPU is free. */
(function () {
  var WORK = 240; // CPU-seconds in the whole step
  function run(share, pieces, cpus) {
    var big = share / 100 * WORK, small = (WORK - big) / (share ? pieces - 1 : pieces), at = share ? Math.floor(pieces / 3) : -1;
    var lanes = [], i, k, end = 0;
    for (i = 0; i < cpus; i++) lanes.push({ free: 0, tasks: [] });
    for (i = 0; i < pieces; i++) {
      var lane = lanes[0], took = i === at ? big : small;
      for (k = 1; k < cpus; k++) if (lanes[k].free < lane.free - 1e-9) lane = lanes[k];
      lane.tasks.push({ from: lane.free, took: took, big: i === at && big > small * 1.5 });
      lane.free += took;
      end = Math.max(end, lane.free);
    }
    return { lanes: lanes, seconds: end, waiting: 1 - WORK / (cpus * end) };
  }
  if (typeof module !== "undefined") { module.exports = { run: run }; return; }
  var root = document.getElementById("slowworker");
  if (!root) return;
  function pick(k, o, on) { return '<select data-k="' + k + '">' + o.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === on ? " selected" : "") + ">" + x[1] + "</option>"; }).join("") + "</select>"; }
  root.innerHTML = "<h4>Why is it still running?</h4>" +
    '<div class="cost-grid"><label>The biggest customer has' + pick("share", [[0, "no more rows than the others"], [10, "10% of all rows"], [25, "25% of all rows"], [50, "50% of all rows"], [80, "80% of all rows"]], 50) +
    "</label><label>CPUs" + pick("cpus", [[2, "2"], [4, "4"], [8, "8"], [16, "16"]], 4) + "</label><label>Pieces the work is cut into" + pick("pieces", [[16, "16"], [32, "32"], [200, "200"]], 32) + "</label></div>" +
    '<ol class="lanes"></ol><p class="lane-key"><span><i class="big"></i>the biggest customer</span><span><i></i>everybody else</span><span><i class="idle"></i>waiting</span></p>' +
    '<div class="cost-out" aria-live="polite"></div><p class="cost-foot">A simple model: 240 CPU-seconds of work, and all rows of one customer stay in one piece. Real jobs also lose time to starting, moving data and full memory.</p>';
  function val(k) { return +root.querySelector('[data-k="' + k + '"]').value; }
  function draw() {
    var share = val("share"), cpus = val("cpus"), pieces = val("pieces"), r = run(share, pieces, cpus), more = run(share, pieces, cpus * 2);
    var list = root.querySelector(".lanes");
    list.className = "lanes" + (cpus > 8 ? " many" : "");
    list.innerHTML = r.lanes.map(function (l, i) {
      return "<li><span>CPU " + (i + 1) + '</span><span class="track">' + l.tasks.map(function (t) {
        return '<i class="' + (t.big ? "big" : "") + '" style="left:' + (t.from / r.seconds * 100).toFixed(2) + "%;width:" + (t.took / r.seconds * 100).toFixed(2) + '%"></i>';
      }).join("") + "</span></li>";
    }).join("");
    var gain = 1 - more.seconds / r.seconds;
    root.querySelector(".cost-out").innerHTML = "<strong>" + Math.round(r.seconds) + " seconds</strong>, and the CPUs wait " + Math.round(r.waiting * 100) + "% of the time. " +
      (gain > 0.4 ? "Twice as many CPUs would bring it to " + Math.round(more.seconds) + " seconds." :
        gain > 0.05 ? "Twice as many CPUs would only bring it to " + Math.round(more.seconds) + " seconds." :
        "Twice as many CPUs would save almost nothing: " + Math.round(more.seconds) + " seconds.");
  }
  root.addEventListener("change", draw);
  draw();
})();
