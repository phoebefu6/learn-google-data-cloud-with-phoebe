/* How many people fit? 5,000 invented customers, grouped by what the table still shows. */
(function () {
  var REGIONS = ["Singapore", "Johor", "Batam", "Rayong", "Haiphong"], N = 5000;
  function crowd() {
    var s = 417, out = [], i;
    function pick(n) { s = (s + 0x6D2B79F5) | 0; var t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) % n; }
    for (i = 0; i < N; i++) { var r = pick(5); out.push({ year: 1955 + pick(51), day: pick(365), region: r, code: r * 1000 + pick(400) }); }
    return out;
  }
  function count(people, born, place) {
    var g = {}, sizes, me;
    function key(p) {
      var b = born === "day" ? p.year + "-" + p.day : born === "year" ? p.year : born === "decade" ? Math.floor(p.year / 10) : "";
      return b + "|" + (place === "code" ? p.code : place === "region" ? p.region : "");
    }
    people.forEach(function (p) { var k = key(p); g[k] = (g[k] || 0) + 1; });
    sizes = Object.keys(g).map(function (k) { return g[k]; });
    me = g[key(people[0])];
    return { alone: sizes.filter(function (n) { return n === 1; }).length, smallest: Math.min.apply(null, sizes), fits: me };
  }
  if (typeof module !== "undefined") { module.exports = { crowd: crowd, count: count }; return; }
  var root = document.getElementById("whofits");
  if (!root) return;
  var people = crowd(), him = people[0];
  function pick(k, o, on) { return '<select data-k="' + k + '">' + o.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === on ? " selected" : "") + ">" + x[1] + "</option>"; }).join("") + "</select>"; }
  root.innerHTML = "<h4>How many people fit?</h4>" +
    '<div class="cost-grid"><label>The table shows the birthday as' + pick("born", [["day", "the full date"], ["year", "the year"], ["decade", "the decade"], ["none", "nothing"]], "day") +
    "</label><label>And the place as" + pick("place", [["code", "the postcode"], ["region", "the region"], ["none", "nothing"]], "code") + "</label></div>" +
    '<ul class="tiles moves"></ul><div class="cost-out" aria-live="polite"></div><p class="cost-foot">Counted in your browser, over ' + N.toLocaleString("en-US") + " invented customers. Names, emails and phone numbers are already gone. You know one customer's birthday, " + him.year + ", and where he lives, in " + REGIONS[him.region] + ".</p>";
  function val(k) { return root.querySelector('[data-k="' + k + '"]').value; }
  function draw() {
    var born = val("born"), place = val("place"), r = count(people, born, place), n = function (x) { return x.toLocaleString("en-US"); };
    root.querySelector(".tiles").innerHTML =
      '<li class="' + (r.alone ? "new" : "old") + '"><strong>' + n(r.alone) + "</strong>people stand alone</li>" +
      '<li class="' + (r.smallest < 10 ? "new" : "old") + '"><strong>' + n(r.smallest) + "</strong>in the smallest group</li>" +
      '<li class="' + (born === "none" ? "gone" : "old") + '"><strong>Sales by age</strong>' + { day: "to the day", year: "to the year", decade: "by decade", none: "not possible" }[born] + "</li>" +
      '<li class="' + (place === "none" ? "gone" : "old") + '"><strong>Sales by place</strong>' + { code: "by postcode", region: "by region", none: "not possible" }[place] + "</li>";
    var why = r.smallest >= 10 ? (born === "none" && place === "none" ? "Everybody is safe, and the table has little left to say." : "Everybody hides in a group of 10 or more.") :
      r.fits === 1 ? "You found him, without a name." : r.alone ? "He is hidden, but other people still stand alone." : "Nobody stands alone, but some groups are very small.";
    root.querySelector(".cost-out").innerHTML = "<strong>" + n(r.fits) + (r.fits === 1 ? " person fits" : " people fit") + "</strong> what you know about him. " + why;
  }
  root.addEventListener("change", draw);
  draw();
})();
