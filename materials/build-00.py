"""Build the course home page. Run from the repo root."""
import json
import re
from pathlib import Path

from kit import SLUG, SOCIAL_IMAGE, URL, fig, rect, txt

DONOR_CSS = Path("materials/home.css").read_text()
LEVELS = {"🟢": ("#34D399", "easy start"), "🟡": ("#FBBF24", "building up"), "🟠": ("#FB923C", "challenging"), "🔴": ("#F87171", "hardest")}
SESSIONS = [
    ("01-write-down-the-old-numbers.html", "📏", "Write down the old numbers", "Run an old nightly job on 50 million rows, find the step that holds it up, and save its time, cost and answers.", "Spark on a cluster",
     "The old\nnumbers", ["How Spark shares out work", "Three numbers first", "Why is it still running?"]),
    ("02-turn-the-machine-off.html", "🔌", "Turn the machine off", "Repair the slow step, run the job without a cluster, and prove row by row that the answers are the same.", "Serverless Spark",
     "Turn the\nmachine off", ["Fix the slow step", "Same total, wrong report?", "Where did the money go?"]),
    ("03-one-table-two-engines.html", "🧊", "One table, two engines", "Write one Iceberg table with Spark, read it from BigQuery without a copy, and ask when Spark is still worth it.", "Lakehouse",
     "One table,\ntwo engines", ["A table is a list of files", "What does the reader see?", "When is Spark worth it?"]),
    ("04-who-gets-the-last-part.html", "🔩", "Who gets the last part?", "Send 20 buyers after 5 parts in AlloyDB and Spanner, repair the code that oversells, and choose a database.", "Databases",
     "Who gets the\nlast part?", ["Looking and buying", "Who gets the last part?", "One machine, or many"]),
    ("05-hide-the-customer-keep-the-pattern.html", "🕶️", "Hide the customer, keep the pattern", "Take the people out of a customer table, check that the answers stay the same, then try to find somebody anyway.", "Privacy",
     "Hide the\ncustomer", ["Six ways to hide a detail", "How many people fit?", "Hide first, then share"]),
    ("06-tell-the-agent-what-it-means.html", "📖", "Tell the agent what it means", "Ask an agent 12 questions, explain your words in a catalog, ask again, and shut the project down.", "Knowledge Catalog",
     "What it\nmeans", ["The table does not say", "One question, many answers", "An identity, not a promise"]),
]


def level(file):
    return LEVELS[re.search(r'chip level">(\S)', Path("courses", file).read_text())[1]]


def session_card(i, s):
    file, icon, title, blurb, tag = s[:5]
    start = '<span class="pill amber">▶ Start here</span>' if i == 1 else ""
    return f'''      <a class="course-card" href="courses/{file}" style="--diff:{level(file)[0]}">
        <span class="cicon">{icon}</span>
        <span class="cnum">Session {i} · {level(file)[1]}</span>
        <h3>{title}</h3>
        <p>{blurb}</p>
        <span class="meta">{start}<span class="pill light">{tag}</span></span>
      </a>'''


pen_shop = '<g filter="url(#homeSk)" stroke="#2A1524" stroke-width="2" fill="none">' + rect(540, 38, 298, 70) + "</g>" + txt("homeH", 689, 69, "The shop's own database", True) + txt("homeS", 689, 88, "session 4: 20 buyers, 5 parts", True)
g = '<g filter="url(#homeSk)" stroke="#2A1524" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'
g += '<rect x="18" y="38" width="170" height="70" rx="10" fill="#FFFFFF" stroke-dasharray="7 6"/>' + rect(18, 172, 170, 70, "#FBEFF6") + rect(270, 160, 190, 94, "#F0EFFE") + rect(270, 38, 190, 70)
g += rect(540, 172, 130, 70, "#FBEFF6") + rect(720, 172, 118, 70, "#E3B9D3") + rect(540, 290, 130, 60)
g += "".join(f'<path d="{d}" marker-end="url(#homeAr)"/>' for d in (
    "M103 112 L103 166", "M192 207 L264 207", "M365 156 L365 114", "M464 207 L534 207", "M716 207 L676 207", "M716 238 L674 290"))
g += '</g>'
for x, y, t1, t2 in [(103, 69, "Old machine", "session 1: write it down"), (103, 203, "Spark, no machine", "session 2: same answers"), (365, 198, "One shared table", "session 3: Spark writes"),
                     (365, 69, "BigQuery", "session 3: reads, no copy"), (605, 203, "Safe tables", "session 5"), (779, 203, "Agent", "session 6"), (605, 316, "Catalog", "session 6: meaning")]:
    g += txt("homeH", x, y, t1, True) + txt("homeS", x, y + 19, t2, True)
g += txt("homeS", 365, 238, "50 million rows", True)
g += pen_shop
picture = fig("home", 850, 372, "An old machine runs the nightly job; in session 1 you write its numbers down. In session 2 Spark does the same job without a machine. In session 3 Spark writes one shared table of 50 million rows, and BigQuery reads it without a copy. In session 4 a shop sells the last parts from a database of its own. In session 5 safe tables hide the customers. In session 6 an agent reads the safe tables, and a catalog tells it what the words mean.", g, "the finished system, and the session that adds each piece")

data = {"title": "Data Cloud\nfor Agents", "centerColor": "#5E1D48", "sessions": [
    {"label": s[5], "href": f"courses/{s[0]}", "color": level(s[0])[0],
     "concepts": [{"label": c, "href": f"courses/{s[0]}#part-{n}"} for n, c in enumerate(s[6], 1)]} for s in SESSIONS]}
seen = dict.fromkeys(level(s[0]) for s in SESSIONS)
legend = "".join(f'<span><i style="background:{c}"></i>{n}</span>' for c, n in seen)


def route(name, *ns):
    links = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{SESSIONS[n - 1][0]}">{n}</a>' for n in ns)
    return f'      <div class="path"><b>{name}</b>{links}</div>'


desc = "Six hands-on sessions in your own Google Cloud account. Move an old nightly Spark job, prove that the answers match, share one table, hide the customers, and let an agent ask questions."
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Data Cloud for Agents - learn with phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{URL}/">
{SOCIAL_IMAGE}
<!-- social:end -->
<title>Data Cloud for Agents with Phoebe</title>
<link rel="stylesheet" href="assets/style.css?v=1">
<style>
{DONOR_CSS}</style>
</head>
<body>

<header class="masthead">
  <div class="wrap">
    <div class="eyebrow">Learn Google Data Cloud with Phoebe</div>
    <h1>Move the old job, then <span class="accent">let an agent ask</span></h1>
    <p class="sub">Six sessions in your own Google Cloud account. You take a nightly job off a machine that never stops, and prove that the answers are the same. Then you make its data shared, safe and clear enough for an agent. Every lab ends with a script that checks your work.</p>
    <div class="stats-row">
      <div class="stat"><b>6</b><span>sessions</span></div>
      <div class="stat"><b>45</b><span>minutes each, plus waiting</span></div>
      <div class="stat"><b>50M</b><span>rows in the old job</span></div>
      <div class="stat"><b>12</b><span>questions for the agent</span></div>
    </div>
  </div>
</header>

<main class="wrap">

  <section class="section" id="build">
    <div class="paths">
      <h2>What you build</h2>
      <p class="plede">Pellworth Parts, a constructed example, sells spare parts. One old job adds up its sales every night, on a machine that is paid for all day. You move the job, share its table, and hide the customers. At the end, the sales team can ask an agent in plain words.</p>
    </div>
    {picture}
  </section>

  <section class="section" id="sessions">
    <div class="paths" style="margin-top:0">
      <h2>The six sessions</h2>
      <p class="plede">Take them in order. Each lab starts from the project you left in the one before.</p>
    </div>
    <div class="course-grid">
{chr(10).join(session_card(i, s) for i, s in enumerate(SESSIONS, 1))}
    </div>
    <div class="diff-legend">{legend}</div>
  </section>

  <section class="section" id="before">
    <div class="paths" style="margin-top:0">
      <h2>Before you start</h2>
    </div>
    <div class="callout win"><p><strong>This uses real money, in small amounts.</strong> I expect the six labs together to cost less than 3 US dollars if you run each once and delete the machine at the end of session 1. A budget alert sends you an email, but it does not stop the spending. Session 6 ends by shutting the whole project down. A Google AI Pro plan does not pay for this: it is billed to your Google Cloud account.</p></div>
    <div class="callout tip"><p><strong>What you need.</strong> A personal Google account, a paid Google Cloud billing account, and a browser. A free trial account may not allow enough CPUs for session 2. Everything runs in Cloud Shell, so there is nothing to install. Use a personal account, not your employer's.</p></div>
    <div class="callout tip"><p><strong>What helps.</strong> Read a little Python and SQL. You copy the code, so you do not need to write any from memory. If projects and permissions are new to you, start with <a href="https://phoebefu6.github.io/learn-google-cloud-engineer-with-phoebe/">Google Cloud Engineer: Hands-On</a>. If you have never called Gemini from code, <a href="https://phoebefu6.github.io/learn-gemini-for-builders-with-phoebe/">Gemini for Builders</a> helps with session 6.</p></div>
    <div class="callout tip"><p><strong>Names and prices change.</strong> Google renamed several data products in 2026. Prices, names and measurements are from 25 December 2026, so check them before you build something real.</p></div>
  </section>

  <section class="section" id="paths">
    <div class="paths" style="margin-top:0">
      <h2>Choose your path</h2>
      <p class="plede">The labs build on each other. If you only want to read, start anywhere.</p>
{route("🛠️ Do every lab", 1, 2, 3, 4, 5, 6)}
{route("📖 Read about moving a job", 1, 2, 3)}
{route("📖 Read about data for agents", 4, 5, 6)}
    </div>
  </section>

  <section class="section mm-section" id="map">
    <h2>The knowledge map 🧠</h2>
    <p class="mm-lede">The whole course at a glance. Hover over a session to see its ideas, and click any box to go there.</p>
    <div class="mm-wrap"><div id="mindmap"></div></div>
  </section>

  <footer class="pagefoot">
    <span>{SLUG} · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a></span>
  </footer>

</main>

<script>
window.MINDMAP_DATA = {json.dumps(data, ensure_ascii=False)};
</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js?v=1"></script>
</body>
</html>
'''
assert not re.search("[\u2013\u2014]", page)
assert all(f'id="part-{n}"' in Path("courses", s[0]).read_text() for s in SESSIONS for n in (1, 2, 3))
Path("index.html").write_text(page)
print("built index.html", len(page))
