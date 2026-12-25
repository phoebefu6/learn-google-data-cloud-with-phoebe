"""Build session 4 so the page and the lab files can never disagree. Run from the repo root."""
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


a = pen("g4a") + rect(30, 70, 150, 60) + rect(30, 210, 150, 60) + rect(250, 70, 150, 60, "#F0EFFE") + rect(250, 210, 150, 60, "#F0EFFE")
a += rect(640, 70, 170, 60, "#FBEFF6") + rect(640, 210, 170, 60, "#E3B9D3")
a += arrow("g4a", "M184 100 L244 100") + arrow("g4a", "M184 240 L244 240") + arrow("g4a", "M404 100 L634 100") + arrow("g4a", "M404 240 L634 240")
a += '<path d="M425 60 L425 285 M615 60 L615 285" stroke-dasharray="6 7"/></g>'
a += txt("g4aH", 105, 105, "Mia", True) + txt("g4aH", 105, 245, "Tom", True)
for y in (70, 210):
    a += txt("g4aH", 325, y + 26, "looks", True) + txt("g4aS", 325, y + 46, "sees 1 piece", True)
a += txt("g4aH", 725, 96, "buys", True) + txt("g4aS", 725, 116, "0 left", True) + txt("g4aH", 725, 236, "buys too", True) + txt("g4aH", 725, 256, "minus 1 left", True)
a += txt("g4aG", 520, 42, "the gap", True) + txt("g4aS", 520, 88, "paying", True) + txt("g4aS", 520, 228, "paying", True) + txt("g4aG", 520, 172, "both numbers", True) + txt("g4aG", 520, 190, "can get old here", True)
fig_a = fig("g4a", 850, 310, "How a shop oversells. Mia and Tom both look at the stock and both see 1 piece. Then there is a gap, while each of them is paying. In that gap the number they saw can get old. Mia buys, and 0 are left. Tom buys too, because he saw 1, and the stock is now minus 1.", a, "the danger is the gap between looking and buying")

b = pen("g4b") + rect(120, 70, 180, 56) + rect(110, 180, 200, 74, "#E3B9D3") + rect(110, 310, 200, 46, "#F0EFFE")
b += arrow("g4b", "M210 130 L210 174") + arrow("g4b", "M210 258 L210 304") + '<path d="M425 40 L425 370" stroke-dasharray="6 7"/>'
b += rect(545, 70, 180, 56) + "".join(rect(x, 180, 104, 74, "#E3B9D3") for x in (460, 583, 706)) + "".join(rect(x, 310, 104, 46, "#F0EFFE") for x in (460, 583, 706))
b += arrow("g4b", "M590 130 L520 174") + arrow("g4b", "M635 130 L635 174") + arrow("g4b", "M680 130 L752 174") + "".join(arrow("g4b", f"M{x} 258 L{x} 304") for x in (512, 635, 758)) + "</g>"
b += txt("g4bH", 210, 40, "AlloyDB", True) + txt("g4bH", 635, 40, "Spanner", True) + txt("g4bH", 210, 103, "all buyers", True) + txt("g4bH", 635, 103, "all buyers", True)
b += txt("g4bH", 210, 212, "one machine", True) + txt("g4bH", 210, 234, "takes every change", True) + txt("g4bS", 210, 338, "shared storage", True)
for x, t in ((512, "A to H"), (635, "I to Q"), (758, "R to Z")):
    b += txt("g4bH", x, 212, "parts", True) + txt("g4bH", x, 234, t, True) + txt("g4bS", x, 338, "3 copies", True)
fig_b = fig("g4b", 850, 386, "Where a change goes. In AlloyDB, one machine takes every change and writes it to shared storage. In Spanner, the rows are divided over many servers, for example parts A to H, I to Q and R to Z, and each group of rows is kept in 3 copies.", b, "one strong machine, or many that share the rows")

LAB, HOME = "labs/04-last-part", "~/pellworth-data"
ENV = f"source {HOME}/env.sh"
RUSH = f"{HOME}/.venv/bin/python {HOME}/rush.py"

steps = "".join([
    step('<strong>Create both databases, and take a break.</strong> Open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account. The script asks for the two free trials and nothing else. It makes a password for AlloyDB, keeps it in a file that only you can read, and never shows it. I expect 15 to 20 minutes, mostly for AlloyDB.',
         long_box("The two free trials", save_as("setup4.sh", f"{LAB}/setup4.sh")),
         box("Run on its own", f"bash {HOME}/setup4.sh")),
    step("<strong>Read the shop while you wait.</strong> Save both files in a second terminal tab. <code>shops.py</code> holds the same shop twice. Find <code>together</code> in both halves: look, pay, buy, in one transaction. Then guess: how many of the 5 pieces will each database sell?",
         long_box("The shop, and the rush", save_as("shops.py", f"{LAB}/shops.py") + "\n" + save_as("rush.py", f"{LAB}/rush.py"))),
    step("<strong>Open the doors.</strong> Wait for <code>READY</code> first. Twenty buyers start at the same moment, first in AlloyDB and then in Spanner. The steps in the code are the same. A rush in Spanner can take two or three minutes, because buyers have to start again.",
         box("Twenty buyers in AlloyDB", f"{ENV}\n{RUSH} alloydb together"),
         box("Twenty buyers in Spanner", f"{ENV}\n{RUSH} spanner together")),
    step("<strong>Repair the shop in AlloyDB, twice.</strong> <code>strict</code> keeps the steps, but asks for the strictest promise, and starts again when AlloyDB says so. <code>onestep</code> looks and takes in one single statement. Compare how many transactions had to start again.",
         box("Repair 1: a stricter promise", f"{ENV}\n{RUSH} alloydb strict"),
         box("Repair 2: one single step", f"{ENV}\n{RUSH} alloydb onestep")),
    step("<strong>Now break Spanner.</strong> This version looks before the transaction starts, and never looks again. It is an easy mistake, and even the strictest setting cannot see it.",
         box("Look outside the transaction", f"{ENV}\n{RUSH} spanner apart")),
    step("<strong>Write the one-page choice.</strong> The second box opens the page in the editor. Replace the four lines that start with <code>...</code>, and save. Write for a manager who has never heard of transactions.",
         box("An empty page", save_as("choice.md", f"{LAB}/choice.md")),
         box("Open it", f"cloudshell edit {HOME}/choice.md")),
    step("<strong>Prove it.</strong> This check only reads. It prints no project IDs, billing IDs or passwords. You want <code>8 of 8 ready</code>.",
         long_box("The check", save_as("check4.py", f"{LAB}/check.py")),
         box("Check everything", f"{ENV}\npython3 {HOME}/check4.py")),
])

questions = [
    (2, "1 · A shop looks at the stock, takes the payment, and then lowers the stock. All of it is one transaction, with PostgreSQL's normal setting. Can it oversell?",
     ["No, a transaction makes it safe", "Only if the machine is too slow", "Yes, the number it saw can be old", "Only with more than 100 buyers"],
     "The normal setting, read committed, does not protect a number that you read earlier. Somebody else can change it while you take the payment. You saw this with 20 buyers, and two are enough."),
    (0, "2 · Spanner stops your transaction and says: aborted. What should your code do?",
     ["Run the whole transaction again", "Show the buyer an error", "Send only the last statement again", "Switch to a weaker setting"],
     "Somebody else was faster, so your numbers may be old. Start from the first look, not from the middle. Google's library for Spanner does this for you. In AlloyDB you write the loop yourself."),
    (3, "3 · A company sells in one country. Its team and its tools know PostgreSQL. Which database do you try first?",
     ["Spanner, because it is stricter", "Both, and copy the data between them", "BigQuery, because it is cheaper", "AlloyDB, with careful code"],
     "One strong machine is enough for many shops, and the tools keep working. Choose Spanner when one machine cannot take all the changes, or when several regions must agree at once. Overselling alone is no reason, because one better statement repairs it."),
]
A, S = "https://docs.cloud.google.com/alloydb/docs", "https://docs.cloud.google.com/spanner/docs"
sources = [("AlloyDB: what it is", f"{A}/overview"),
           ("AlloyDB: the free trial", f"{A}/free-trial-cluster"),
           ("AlloyDB: connecting from Python", f"{A}/connect-language-connectors"),
           ("PostgreSQL: what each setting promises", "https://www.postgresql.org/docs/current/transaction-iso.html"),
           ("Spanner: the free trial", f"{S}/free-trial-instance"),
           ("Spanner: its two settings", f"{S}/isolation-levels"),
           ("Spanner: transactions", f"{S}/transactions"),
           ("Spanner: copies of each row", f"{S}/replication")]
cheat = [("Transaction", "Steps that count together, or not at all. That alone does not stop overselling."), ("Read committed", "AlloyDB's normal setting. What you read can change before you buy."),
         ("Serializable", "As if buyers came one by one. Spanner's normal setting. Be ready to start again."), ("One step", "UPDATE ... WHERE pieces > 0. Then ask how many rows changed."),
         ("AlloyDB or Spanner", "PostgreSQL on one strong machine, or rows divided over many."), ("Every new terminal", "source ~/pellworth-data/env.sh")]
DESC = "Session 4 of 6. Send 20 buyers after the last 5 parts in AlloyDB and Spanner, repair the code that oversells, and choose a database."

body = f"""  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong>, our constructed example, opens a web shop. Reports can wait until morning. A buyer cannot.</p>
    <p>In the first sale, 5 water pumps were left. Twenty people clicked at the same time, 20 cards were charged, and 15 customers got an apology. The code had been tested for weeks, always by one person at a time.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> The same shop in two databases, two repairs for overselling, and a one-page choice that a manager can read.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers transactions", "The gap between looking and buying", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A <strong>transaction</strong> is a group of steps that count together, or not at all. Many people think that this also keeps other buyers out. It does not.</p>
    {fig_a}
    {card("live", "Each database makes a different promise", 4, "<p>AlloyDB is PostgreSQL, run by Google. Its normal setting is called <strong>read committed</strong>: you only see finished work, but a number you read a moment ago may have changed since.</p><p>Spanner's normal setting is <strong>serializable</strong>: the result is as if the buyers had come one by one. The price is that some transactions are stopped and must start again. AlloyDB can promise this too, but you have to ask for it.</p>", True)}
    {card("self", "Three repairs, and one safety net", 3, "<p><strong>Ask for the strict setting</strong>, and start again when the database says so. <strong>Lock the row</strong> while you look at it, with <code>SELECT ... FOR UPDATE</code>, so the others wait in line. Or <strong>use one step</strong>: <code>UPDATE ... SET pieces = pieces - 1 WHERE pieces &gt; 0</code>, and then ask how many rows changed.</p><p>As a safety net, add a rule to the table: <code>CHECK (pieces &gt;= 0)</code>. Then wrong code gets an error, and the stock can never go below zero. Take the payment after you have the piece, and give the piece back if the payment fails.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers what each setting promises", "Who gets the last part?", '<span class="tag concept">4 min live</span>')}
    <p class="lede">One piece is left, and two people want it. Choose how the code is written, and when they come.</p>
    <div class="cost" id="lastpart"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Let them come one after the other, and try all four versions. Which test would have found the problem before the sale?</p></div>
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the choice of database", "One strong machine, or many", '<span class="tag concept">5 min live</span>')}
    <p class="lede">You can stop overselling in both. So choose for a different reason: where do the changes go, and what does your team already know?</p>
    {fig_b}
    {card("live", "Start with what your team knows", 4, "<p><strong>AlloyDB</strong> speaks PostgreSQL, so your tools and your code keep working. One machine takes every change. You can make it bigger, and add more machines that only read.</p><p><strong>Spanner</strong> divides the rows over many servers, so it can keep growing. With the right setup, it also stays correct across several regions. But you design tables and keys for it. If everybody changes the same row, many servers do not help.</p>", True)}
    {card("self", "What tonight does not prove", 3, "<p>You use two free trials, so do not compare their speed. Google says that Spanner's trial is not meant for speed tests. Look at the number of sales, and at how often a transaction had to start again.</p><p>The free time is also limited. AlloyDB's trial ends after 30 days and Spanner's after 90, and each project gets only one of each. A paid version of either charges for every hour that it exists, even with no buyers.</p>")}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Twenty buyers, five parts, two databases", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">You need the project from session 1. Copy one box at a time, in this order. Both databases are free trials, so I expect this lab to cost nothing.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> If the script stops, or Cloud Shell closes while you wait, run it again. It skips what is done, and waits for the rest. If it says that a trial was not created, open <code>setup4.log</code> in the same folder: each project gets one trial of each kind, ever. Do not create a paid one instead. If a rush cannot reach a database, wait two minutes and send the same box again. Before you share the log, remove your project ID.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 5", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Close the gap, almost.</strong> After <code>8 of 8</code>, take away the half second of paying. Does AlloyDB still oversell? The last line puts the half second back.
      {box("No time to pay", f"{ENV}{chr(10)}sed -i 's/^THINKING = 0.5/THINKING = 0/' {HOME}/shops.py{chr(10)}{RUSH} alloydb together{chr(10)}sed -i 's/^THINKING = 0 /THINKING = 0.5 /' {HOME}/shops.py")}</li>
      <li><strong>Find a gap of your own.</strong> Seats, appointments, coupons, holidays: where does something you know look first, and act later? Write down what two people at once would do to it.</li>
      <li><strong>Test your page.</strong> Give your one-page choice to somebody who does not work with data. Ask them which database you chose, and why.</li>
      <li><strong>Delete AlloyDB when you are done.</strong> The later sessions do not need it. If a trial simply runs out, Google keeps a last backup and charges a little for storing it. If you delete it yourself, there is none. You cannot get a second trial in this project, so finish your rushes first. Spanner can stay: its trial ends by itself.
      {box("Delete AlloyDB, for good", f"{ENV}{chr(10)}gcloud alloydb clusters delete pellworth-shop --region=$REGION --project=$PROJECT_ID --force")}</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 4 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its sale and all buyers are invented")}</div>
    <p>Helps with the Professional Data Engineer exam: section 3 on choosing where to store data.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 4 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>The shop now knows its buyers: names, emails, phone numbers. In session 5 you hide the people and keep the pattern, and then try to find one of them anyway.</p>
  </div>

"""

write_page(4, "04-who-gets-the-last-part.html", "Who gets the last part?", DESC,
           'Who gets the <span class="accent">last part?</span>',
           "Send 20 buyers after the last 5 parts in two databases, repair the code that oversells, and choose with a reason.",
           """      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who finished session 3</span>
      <span class="chip audience">Needs the project from session 1</span>
      <span class="chip time">45 min, plus about 20 of waiting</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Promises and choices</span>
      <span class="a3" style="flex:5">18-40 · Build-along: the rush</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "last-part.js", body)
