/* What does the reader see? Twelve monthly files are replaced while somebody else reads the table. */
(function () {
  var OLD = [98, 91, 104, 99, 107, 95, 101, 110, 97, 103, 106, 89], FIX = 5; // sales per month, in thousands; the correction adds 5 to each
  function sum(a) { return a.reduce(function (x, y) { return x + y; }, 0); }
  function look(store, moment) {
    var written = { start: 0, half: 6, crash: 6, done: 12 }[moment], files = [], total = 0, i;
    for (i = 0; i < 12; i++) {
      var isNew = i < written, state;
      if (store === "folder") state = moment === "start" ? "old" : isNew ? "new" : "gone";
      else state = moment === "done" ? "new" : isNew ? "both" : "old";
      files.push(state);
      total += state === "gone" ? 0 : OLD[i] + (state === "new" ? FIX : 0);
    }
    return { files: files, total: total, right: total === sum(OLD) || total === sum(OLD) + 12 * FIX };
  }
  if (typeof module !== "undefined") { module.exports = { look: look }; return; }
  var root = document.getElementById("whatreaderssee");
  if (!root) return;
  var MONTHS = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"];
  var WORD = { old: "old file", "new": "new file", gone: "missing", both: "old file, new one waits" };
  function pick(k, o, on) { return '<select data-k="' + k + '">' + o.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === on ? " selected" : "") + ">" + x[1] + "</option>"; }).join("") + "</select>"; }
  root.innerHTML = "<h4>What does the reader see?</h4>" +
    '<div class="cost-grid"><label>The data is' + pick("store", [["folder", "a folder with files"], ["iceberg", "an Iceberg table"]], "folder") +
    "</label><label>Spark is replacing all 12 files. The move" + pick("moment", [["start", "has not started"], ["half", "is halfway done"], ["crash", "stopped halfway, for good"], ["done", "has finished"]], "half") + "</label></div>" +
    '<ul class="tiles"></ul><div class="cost-out" aria-live="polite"></div><p class="cost-foot">A simple model with invented numbers. To replace a plain folder, Spark clears it, writes the new files to one side, and then moves them in one by one. This picture shows that last move. Before it, the folder is empty.</p>';
  function val(k) { return root.querySelector('[data-k="' + k + '"]').value; }
  function draw() {
    var store = val("store"), moment = val("moment"), r = look(store, moment);
    root.querySelector(".tiles").innerHTML = r.files.map(function (s, i) { return '<li class="' + s + '"><strong>' + MONTHS[i] + "</strong>" + WORD[s] + "</li>"; }).join("");
    var after;
    if (store === "folder") after = { start: "The old numbers, complete.", half: "Half of the months are missing. No error appears, so nobody knows.", crash: "It stays wrong until somebody notices and runs the job again.", done: "The new numbers, complete." }[moment];
    else after = { start: "The old numbers, complete.", half: "Still the old numbers, complete. The new files are not on the list yet.", crash: "Still the old numbers, complete. The six new files are left over, and can be cleaned up later.", done: "The list changed in one step. Now everybody sees the new numbers." }[moment];
    root.querySelector(".cost-out").innerHTML = "<strong>$" + r.total.toLocaleString("en-US") + ",000</strong> is the year's total in a report that runs now. " + after;
  }
  root.addEventListener("change", draw);
  draw();
})();
