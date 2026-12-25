"""Build session 6 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > ~/pellworth-data/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A1524" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


def arrow(pid, d):
    return f'<path d="{d}" marker-end="url(#{pid}Ar)"/>'


WORDS = [("second quarter", "April to June?", "March to May"), ("value_cents", "before the discount?", "after the discount"),
         ("key account", "a big customer?", "over 5,500,000 dollars"), ("orders", "the same as order lines?", "not in these tables")]
a = pen("g6a")
for i in range(4):
    y = 52 + i * 66
    a += rect(30, y, 200, 46) + rect(320, y, 210, 46, "#FFFFFF") + rect(620, y, 200, 46, "#E3B9D3") + arrow("g6a", f"M234 {y + 23} L314 {y + 23}") + arrow("g6a", f"M534 {y + 23} L614 {y + 23}")
a += "</g>" + txt("g6aH", 30, 34, "A WORD") + txt("g6aH", 320, 34, "WHAT AN AGENT MAY GUESS") + txt("g6aH", 620, 34, "WHAT PELLWORTH MEANS")
for i, (x, y, z) in enumerate(WORDS):
    v = 52 + i * 66 + 28
    a += txt("g6aH", 130, v, x, True) + txt("g6aS", 425, v, y, True) + txt("g6aH", 720, v, z, True)
fig_a = fig("g6a", 850, 326, "Four words, what an agent may guess, and what Pellworth means. Second quarter: April to June, or March to May; it is March to May, because the business year starts in December. value_cents: before or after the discount; it is after. Key account: a big customer, or one who bought for more than 5,500,000 dollars. Orders: the same as order lines, or not in these tables at all.", a, "the table has the numbers, but not the meaning")

b = pen("g6b") + rect(30, 120, 170, 74) + rect(300, 120, 200, 74, "#F0EFFE") + rect(620, 30, 200, 70, "#E3B9D3") + rect(620, 130, 200, 70, "#FBEFF6") + rect(620, 230, 200, 70)
b += arrow("g6b", "M204 157 L294 157") + arrow("g6b", "M504 142 L614 72") + arrow("g6b", "M504 160 L614 164") + '<path d="M504 176 L574 226"/><path d="M588 218 L562 246" stroke-width="5"/></g>'
b += txt("g6bH", 115, 152, "a question", True) + txt("g6bS", 115, 174, "from the sales team", True) + txt("g6bH", 400, 152, "the agent", True) + txt("g6bS", 400, 174, "with its own identity", True)
b += txt("g6bH", 720, 60, "catalog", True) + txt("g6bH", 720, 82, "what words mean", True) + txt("g6bH", 720, 160, "safe tables", True) + txt("g6bS", 720, 182, "read only", True)
b += txt("g6bH", 720, 260, "the lake", True) + txt("g6bS", 720, 282, "no entry", True)
fig_b = fig("g6b", 850, 326, "The path of a question. The sales team asks the agent. The agent has its own identity. It reads the meaning of words in the catalog, and the numbers in the safe tables. The way to the lake is blocked.", b, "BigQuery decides what the agent sees, not the prompt")

LAB, HOME = "labs/06-say-what-it-means", "~/pellworth-data"
ENV = f"source {HOME}/env.sh"
PY = f"{HOME}/.venv/bin/python {HOME}/agent.py"

steps = "".join([
    step('<strong>Give the agent an identity.</strong> Open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account. The agent gets its own account, and one open door: the safe tables from session 5.',
         long_box("The agent's identity", save_as("setup6.sh", f"{LAB}/setup6.sh")),
         box("Run on its own", f"bash {HOME}/setup6.sh")),
    step("<strong>Write down what words mean.</strong> Save this file, but do not run it yet. Read <code>RULES</code>: these are the things that everybody at Pellworth knows, and no table says.",
         long_box("What Pellworth means", save_as("meaning.py", f"{LAB}/meaning.py"))),
    step("<strong>Ask without the catalog.</strong> The agent sees the table names, the columns and two rows of each table. Before you run it, read the 12 questions in <code>KEY</code> and guess: how many will it get right? Then look closely at the wrong ones. Would you have noticed?",
         long_box("The agent and its 12 questions", save_as("agent.py", f"{LAB}/agent.py")),
         box("12 questions, no catalog", f"{ENV}\n{PY} without")),
    step("<strong>Fill the catalog.</strong> Now the lines from step 2 go beside the tables. It can take a few minutes, because the catalog needs time to find new tables. Then read exactly what an agent will get.",
         box("Write the meaning, then read it", f"{ENV}\npython3 {HOME}/meaning.py && cat {HOME}/context.txt")),
    step("<strong>Ask again, with the catalog.</strong> The model, the questions and the tables are the same. Only the meaning is new.",
         box("12 questions, with the catalog", f"{ENV}\n{PY} with")),
    step("<strong>Prove it.</strong> This check only reads. It prints no project IDs or billing IDs. You want <code>7 of 7 ready</code>. Copy the last lines before you go on: they are your sentence for an interview.",
         long_box("The check", save_as("check6.py", f"{LAB}/check.py")),
         box("Check everything", f"{ENV}\npython3 {HOME}/check6.py")),
])

questions = [
    (2, "1 · The agent says \"Sales in the second quarter were 13.4 billion dollars\". The query ran without an error. What do you know now?",
     ["The answer is right", "The table is broken", "Only that the query works", "The model is too small"],
     "A query can run perfectly and answer another question. Here the agent may have used April to June, while Pellworth means March to May. So compare with an answer key that you wrote before."),
    (1, "2 · Where should the meaning of \"key account\" live?",
     ["In the prompt of each agent", "In one place beside the table, for every agent and person", "In the head of the sales manager", "In the name of the column"],
     "With ten agents you would have ten prompts, and one of them would be old. In the catalog there is one line, and every agent reads the same one."),
    (3, "3 · A colleague wants to keep the agent out of the private tables. What is the best way?",
     ["Write \"never read private tables\" in the prompt", "Use a better model", "Hide the table names", "Give its identity access to the safe tables only"],
     "A prompt is a request. A permission is a wall. When the agent's own identity has no access, BigQuery says no, whatever the model writes."),
]
D = "https://docs.cloud.google.com/dataplex/docs"
sources = [("What context means for an agent", f"{D}/about-context"),
           ("Getting the context of a table", f"{D}/retrieve-data-context"),
           ("Writing into the catalog", f"{D}/enrich-entries-metadata"),
           ("The ready-made forms", f"{D}/system-aspect-types"),
           ("Google's price for the catalog", "https://cloud.google.com/dataplex/pricing"),
           ("Google's price for Gemini", "https://cloud.google.com/gemini-enterprise-agent-platform/generative-ai/pricing"),
           ("Giving access with a query", "https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/data-control-language"),
           ("Acting as another identity", "https://docs.cloud.google.com/iam/docs/service-account-impersonation")]
cheat = [("Meaning", "One line for each word that people understand differently."), ("One place", "Beside the table, not in each prompt."),
         ("Own identity", "The agent may read the safe tables, and nothing else."), ("Answer key", "Write it before you run the agent."),
         ("\"I cannot say\"", "A good answer, when the table does not know."), ("Shut down", "python3 ~/pellworth-data/close.py")]
DESC = "Session 6 of 6. An agent answers 12 questions about sales, first without a catalog and then with one. Then shut the whole project down."

body = f"""  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong>, our constructed example, has tables that are fast, shared and safe. Now the sales team wants to ask questions in plain words.</p>
    <p>At the first demo, somebody asked for sales in the second quarter. The agent answered in four seconds, with a clear number. It used April to June. At Pellworth, the year starts in December. Nobody in the room noticed, and the number went into a presentation.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> An agent with its own identity, a catalog that explains your words, a score before and after, and a project that is properly closed.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers meaning", "The table does not say", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A new colleague asks what a word means. An agent may simply choose a meaning, and write a perfect query for it.</p>
    {fig_a}
    {card("live", "Three kinds of answers", 4, "<p>An answer can be <strong>right</strong>. It can be <strong>no</strong>, when the agent says what is missing. Or it can be <strong>wrong and look right</strong>. The last kind is the expensive one, because nobody checks it.</p><p>So tonight we count all three. Two of the 12 questions cannot be answered from these tables at all. For them, the right answer is no.</p>", True)}
    {card("self", "What is a catalog?", 3, "<p>Google's <strong>Knowledge Catalog</strong> had the name Dataplex Universal Catalog until April 2026. The commands still say <code>dataplex</code>. It finds your BigQuery tables by itself, with their columns and types. You add what it cannot find: descriptions, rules and owners.</p><p>One call, <code>lookupContext</code>, returns what the catalog knows about a table, as text that is ready for an agent. It also checks permissions: an agent without access to a table gets nothing about it.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers unclear questions", "One question, many answers", '<span class="tag concept">4 min live</span>')}
    <p class="lede">What did customers in the Straits area buy in the second quarter? Write one line at a time in the catalog, and see how many answers are left.</p>
    <div class="cost" id="onequestion"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Write only one line. Which one brings the lowest and the highest answer closest together? If you have time for one line, write that one.</p></div>
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers access for agents", "An identity, not a promise", '<span class="tag concept">5 min live</span>')}
    <p class="lede">You own the project, so you may read everything. The agent must not work with your permissions.</p>
    {fig_b}
    {card("live", "Permissions first, then the prompt", 4, "<p>The agent gets its own account. It may start queries, read the catalog, and read one data set: the safe tables. It has no key to the lake. At the start of each run, the script knocks at the lake to prove it.</p><p>Every query also has a limit. If it would read more than 1 GB, BigQuery refuses it, and it costs nothing.</p>", True)}
    {card("self", "What a catalog cannot do", 3, "<p><strong>It can be wrong.</strong> If the line says 1 January, every agent will be wrong in the same way. Give each line an owner.</p><p><strong>It does not force the model.</strong> The text is good advice, not a rule. A model can still read past it, so keep the answer key and run it again after each change.</p><p><strong>12 questions are few.</strong> They can show a large difference, but not a small one. For a real project, collect the questions that people really ask. And I wrote these questions and these lines myself, so they fit together well. Your own first try will be harder.</p>")}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "12 questions, without and with a catalog", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">You need the safe tables from session 5. Copy one box at a time, in this order. I expect Gemini to cost less than 20 US cents for the whole evening. Its price doubles on 1 January 2027. The catalog and the queries stay within Google's free amounts.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> New permissions need time. After a <code>403</code>, wait three minutes and send the same box again. If the catalog does not give the new text back, wait five minutes and run <code>meaning.py</code> again. Your scores will differ a little from run to run, because a model does not always write the same query. Every query is saved in <code>agent.json</code>, so you can see why an answer was wrong.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Try your own words, then close the project", '<span class="tag exercise">20 min</span>')}
    <ol>
      <li><strong>Ask for something nobody explained.</strong> What does the agent do with the word "loyal"?
      {box("Your own question", f"{ENV}{chr(10)}{PY} with " + '"How many loyal customers do we have?"')}</li>
      <li><strong>Explain it.</strong> Open the file with <code>nano ~/pellworth-data/meaning.py</code>. Add a line at the end of <code>RULES</code>, such as: <em>Loyal customer: bought something in all 12 months.</em> Run <code>meaning.py</code>, and ask again.</li>
      <li><strong>Collect your own lines.</strong> Which three words at your work mean different things to different people? Who decides?</li>
      <li><strong>Close the project.</strong> This is the end of the lab. The script deletes the whole project, and it asks you first. The lake, the safe tables, the databases, the key and the catalog go with it. Your files in <code>~/pellworth-data</code> stay. You want <code>3 of 3 closed</code>.
      {long_box("Shut everything down", save_as("close.py", f"{LAB}/close.py"))}
      {box("Run on its own", f"python3 {HOME}/close.py")}</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 6 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its words and all customers are invented")}</div>
    <p>Helps with the Professional Data Engineer exam: section 1 on security and planning, and section 4 on preparing data for analysis and AI.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 6 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">You finished</span>
    <p>Here is your sentence: I moved a nightly job off a machine that never stopped. The answers matched, and here are the time and the cost, before and after. Then I shared one table between two engines, chose a database with a test, hid the customers, and gave an agent the meaning of the words.</p>
  </div>

"""

write_page(6, "06-tell-the-agent-what-it-means.html", "Tell the agent what it means", DESC,
           'Tell the agent <span class="accent">what it means</span>',
           "Ask an agent 12 questions about sales. Then explain your words in one place, and ask the same 12 again.",
           """      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who finished session 5</span>
      <span class="chip audience">Needs the safe tables from session 5</span>
      <span class="chip time">45 min</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Meaning and access</span>
      <span class="a3" style="flex:5">18-40 · Build-along: 12 questions, twice</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "one-question.js", body)
