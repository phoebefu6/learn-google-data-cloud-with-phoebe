/* Who gets the last part? Two buyers, one piece, four ways to write the code. */
(function () {
  function play(code, when) {
    var left = 1, seen = {}, sold = 0, log = [];
    function look(b) { seen[b] = left; log.push(["old", b + " looks", "sees " + left]); }
    function take(b, how) { left -= 1; sold += 1; log.push([left < 0 ? "gone" : "new", b + " " + how, left + " left"]); }
    function sorry(b, why) { log.push(["both", b + " stops", why]); }
    function buy(b) {
      if (code === "onestep") { if (left > 0) take(b, "takes it"); else sorry(b, "nothing to take"); return; }
      if (seen[b] < 1) { sorry(b, "saw 0"); return; }
      if (code === "strict" && seen[b] !== left) { log.push(["both", b + " must start again", "the stock has changed"]); look(b); sorry(b, "saw 0"); return; }
      take(b, "pays and buys");
    }
    var looks = code !== "onestep";
    if (when === "same") { if (looks) { look("Mia"); look("Tom"); } buy("Mia"); buy("Tom"); }
    else { if (looks) look("Mia"); buy("Mia"); if (looks) look("Tom"); buy("Tom"); }
    return { log: log, sold: sold, left: left };
  }
  if (typeof module !== "undefined") { module.exports = { play: play }; return; }
  var root = document.getElementById("lastpart");
  if (!root) return;
  function pick(k, o, on) { return '<select data-k="' + k + '">' + o.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === on ? " selected" : "") + ">" + x[1] + "</option>"; }).join("") + "</select>"; }
  root.innerHTML = "<h4>Who gets the last part?</h4>" +
    '<div class="cost-grid"><label>The code' + pick("code", [["apart", "looks first, buys in a second transaction"], ["normal", "one transaction, AlloyDB's normal setting"], ["strict", "one transaction, the strictest setting"], ["onestep", "takes a piece in one single step"]], "normal") +
    "</label><label>Mia and Tom come" + pick("when", [["same", "at the same moment"], ["later", "one after the other"]], "same") + "</label></div>" +
    '<ul class="tiles moves"></ul><div class="cost-out" aria-live="polite"></div><p class="cost-foot">A simple model with invented buyers. The strictest setting is Spanner\'s normal one. A real database may also let Tom wait, or send Mia back and not Tom. The number of sales stays the same.</p>';
  function val(k) { return root.querySelector('[data-k="' + k + '"]').value; }
  function draw() {
    var code = val("code"), when = val("when"), r = play(code, when);
    root.querySelector(".tiles").innerHTML = r.log.map(function (s, i) { return '<li class="' + s[0] + '"><strong>' + (i + 1) + ". " + s[1] + "</strong>" + s[2] + "</li>"; }).join("");
    var why;
    if (r.sold > 1) why = code === "apart" ? "Nobody looked again before buying. No setting can repair that, however strict it is." : "Tom decided with a number that was already old. AlloyDB did exactly what this setting promises.";
    else if (when === "later") why = "One buyer at a time is always right. So a quiet test never shows the problem.";
    else why = code === "strict" ? "The database noticed that Tom's number was old, and made him start again." : "Looking and taking are the same step, so nobody can come in between.";
    root.querySelector(".cost-out").innerHTML = "<strong>" + r.sold + " sold</strong>, and there was 1 piece. " + why;
  }
  root.addEventListener("change", draw);
  draw();
})();
