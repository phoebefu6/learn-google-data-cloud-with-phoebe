"""Build session 2 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > ~/pellworth-data/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A1524" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("g2a") + rect(30, 70, 130, 60) + rect(30, 170, 130, 130, "#E3B9D3") + rect(240, 70, 150, 230, "#E3B9D3")
a += '<path d="M164 100 L234 140" marker-end="url(#g2aAr)"/><path d="M164 235 L234 215" marker-end="url(#g2aAr)"/><path d="M425 50 L425 320" stroke-dasharray="6 7"/>'
a += "".join(rect(460, y, 130, 42, "#F0EFFE") + rect(680, y, 140, 42, "#F0EFFE") + rect(692, y + 9, 40, 24, "#FFFFFF") + f'<path d="M594 {y + 21} L674 {y + 21}" marker-end="url(#g2aAr)"/>' for y in (70, 134, 198, 262)) + "</g>"
a += txt("g2aH", 30, 34, "BEFORE: MOVE THE ROWS") + txt("g2aH", 460, 34, "AFTER: COPY THE SMALL TABLE")
a += txt("g2aS", 95, 105, "a few others", True) + txt("g2aH", 95, 232, "C-0001", True) + txt("g2aH", 95, 252, "half the rows", True)
a += txt("g2aH", 315, 180, "One CPU", True) + txt("g2aH", 315, 200, "everybody waits", True)
for i, y in enumerate((70, 134, 198, 262)):
    a += txt("g2aS", 525, y + 26, f"piece {i + 1}", True) + txt("g2aS", 712, y + 26, "copy", True) + txt("g2aS", 776, y + 26, f"CPU {i + 1}", True)
a += txt("g2aG", 210, 346, "the biggest customer decides", True) + txt("g2aG", 640, 346, "every CPU has its own price list", True)
fig_a = fig("g2a", 850, 370, "Two ways to join order lines with a small table. Before: rows move, so that all rows of one customer meet. Customer C-0001 has half the rows. They all go to one CPU, together with a few other customers, while everybody waits. After: the order lines stay in pieces where they are, and every CPU gets its own copy of the small table, such as the price list. The work is even.", a, "send the small table to the big one")

b = pen("g2b") + "".join(rect(x, 70, 170, 90, c) for x, c in ((30, "#FFFFFF"), (230, "#FFFFFF"), (430, "#FFFFFF"))) + rect(650, 70, 170, 90, "#FBEFF6")
b += "".join(f'<path d="M{x} 115 L{x + 22} 115" marker-end="url(#g2bAr)"/>' for x in (203, 403)) + '<path d="M604 115 L642 115" marker-end="url(#g2bAr)"/>'
b += "".join(f'<path d="M{x} 164 L{x} 200" stroke-dasharray="5 6"/>' for x in (115, 315, 515, 735)) + "</g>"
b += txt("g2bH", 30, 34, "FOUR CHECKS, FROM QUICK TO STRICT")
for x, t, s, m, m2 in ((115, "Count rows", "60,000 = 60,000", "misses every", "wrong amount"), (315, "Compare totals", "same cents", "misses money that", "moved between rows"), (515, "Every row", "0 differences", "finds the cent, and", "says which row"), (735, "Break it", "on purpose", "proves that the", "check can fail")):
    b += txt("g2bH", x, 110, t, True) + txt("g2bS", x, 132, s, True) + txt("g2bG", x, 224, m, True) + txt("g2bG", x, 243, m2, True)
fig_b = fig("g2b", 850, 268, "Four checks that two reports match. Counting rows misses every wrong amount. Comparing totals misses money that moved from one row to another. Comparing every row finds the cent and says which row. Breaking the report on purpose proves that the check can fail.", b, "trust a check after you saw it fail")

LAB, HOME = "labs/02-no-machine", "~/pellworth-data"
ENV = f"source {HOME}/env.sh"


def batch(name, main, args, log, extra=""):
    return f"""{ENV}
gcloud dataproc batches submit pyspark {HOME}/{main} \\
  --batch={name}-$(date +%H%M%S) --labels=report={name} \\
  --region=$REGION --version=2.2 --ttl=30m \\
  --service-account=$SPARK_SA --deps-bucket=gs://$BUCKET --staging-bucket=$BUCKET \\
  --properties=spark.dynamicAllocation.enabled=false,spark.executor.instances=2 \\
{extra}  -- {args} 2>&1 | tee {HOME}/{log}"""


steps = "".join([
    step('<strong>Check your limits.</strong> Open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account. Tonight each run uses 12 CPUs and 1,200 GB of work space for a few minutes. You want at least 12 behind <code>CPUS</code> and at least 1200 behind <code>DISKS_TOTAL_GB</code>.',
         box("What may this project use?", f"""{ENV}
gcloud compute regions describe $REGION --project=$PROJECT_ID \\
  --flatten="quotas[]" --format="table[no-heading](quotas.metric,quotas.limit)" | grep -E "^(CPUS|DISKS_TOTAL_GB) "
gcloud compute project-info describe --project=$PROJECT_ID \\
  --flatten="quotas[]" --format="table[no-heading](quotas.metric,quotas.limit)" | grep "^CPUS_ALL_REGIONS " """.rstrip())),
    step("<strong>Keep a copy of the old report.</strong> The old job writes over its own report every night. Copy last session's result first, so that you still have something to compare with.",
         box("Put the old report aside", f"{ENV}\ngcloud storage rsync -r gs://$BUCKET/reports/old gs://$BUCKET/reports/before")),
    step("<strong>Save three files.</strong> The first runs a report exactly as it is, and then asks Spark how long each step took. The second is the new report. The third compares two reports row by row.",
         long_box("The wrapper, the new report and the proof", "\n".join(save_as(n, f"{LAB}/{n}") for n in ("timed.py", "new_report.py", "prove.py"))),
         box("What changed in the report?", f"diff {HOME}/old_report.py {HOME}/new_report.py")),
    step("<strong>Run the old report without a machine.</strong> Same code, nothing fixed. Google finds the machines, runs the job and takes them away again. Expect a minute or more before anything happens. <code>--ttl=30m</code> stops the run after 30 minutes, whatever happens.",
         box("Old report, no machine", batch("old", "timed.py", "old_report gs://$BUCKET", "old-no-machine.log", f"  --py-files={HOME}/old_report.py \\\n"))),
    step("<strong>Run the new report the same way.</strong> Now only the code is different: the two settings from 2019 are gone. Guess first: how many seconds will it save?",
         box("New report, no machine", batch("new", "timed.py", "new_report gs://$BUCKET", "new-no-machine.log", f"  --py-files={HOME}/new_report.py \\\n"))),
    step("<strong>Prove that nothing changed.</strong> This run compares all 60,000 rows of the two reports. Then it moves one cent from one row to another, on purpose. The grand total stays the same, and you see whether the row by row check notices. Two changed rows count as four differences: two old versions and two new ones.",
         box("Row by row", batch("prove", "prove.py", "gs://$BUCKET", "prove.log"))),
    step("<strong>Fill in the table.</strong> Google writes down what each run used, and this script turns that into dollars. Compare the columns from left to right: first only the machine changes, then only the code.",
         long_box("The before-and-after table", save_as("after.py", f"{LAB}/after.py")),
         box("Before and after", f"{ENV}\npython3 {HOME}/after.py")),
    step("<strong>Prove it.</strong> This check only reads. It prints no project IDs, billing IDs or addresses. You want <code>7 of 7 ready</code>.",
         long_box("The check", save_as("check2.py", f"{LAB}/check.py")),
         box("Check everything", f"{ENV}\npython3 {HOME}/check2.py")),
])

questions = [
    (2, "1 · A job joins 50 million orders with a list of 2,000 parts. One part is in half of the orders. What do you try first?",
     ["Double the number of machines", "Cut the orders into more pieces", "Copy the parts list to every CPU", "Remove the popular part"],
     "The list is small, so every CPU can hold a copy. Then no order line has to move, and it no longer matters how popular one part is."),
    (1, "2 · Old and new report have the same number of rows and the same grand total. What do you know?",
     ["The reports are the same", "Amounts may still sit in the wrong rows", "The new report is faster", "The old report was wrong"],
     "You saw it tonight: one cent moved between two rows, and the total did not change. Only a comparison of every row finds it."),
    (3, "3 · A job runs for 20 minutes, every 30 minutes, all day. Which is probably cheaper?",
     ["Paying for each run, always", "They cost the same", "Whichever starts faster", "One machine that stays on"],
     "The machine would work about two thirds of the time. Paying for each run costs more per minute, so it wins only when a machine would mostly wait. With tonight's prices the line is near one fifth of the day."),
]
B = "https://docs.cloud.google.com/managed-spark/docs"
sources = [("Running Spark without a cluster", f"{B}/serverless-overview"),
           ("Settings for a run without a cluster", f"{B}/concepts/spark-properties-serverless"),
           ("Adding and removing workers", f"{B}/concepts/autoscaling-serverless"),
           ("Runtime 2.2, with Spark 3.5.3", f"{B}/concepts/versions/spark-runtime-2.2"),
           ("What Google records about a run", f"{B}/reference/rest/v1/projects.locations.batches"),
           ("Prices for Managed Service for Apache Spark", "https://cloud.google.com/products/managed-service-for-apache-spark/pricing"),
           ("Joins and adaptive query execution", "https://spark.apache.org/docs/3.5.3/sql-performance-tuning.html")]
cheat = [("Broadcast join", "Copy the small table to every CPU. The big one stays where it is."), ("Serverless", "Google brings the machines for one run. You pay while it lasts."),
         ("Fair test", "Change one thing at a time: first the machine, then the code."), ("Proof", "Compare every row, then break one on purpose."),
         ("When a machine wins", "When it would work more than about a fifth of the day."), ("Every new terminal", "source ~/pellworth-data/env.sh")]
DESC = "Session 2 of 6. Fix the slow step of an old Spark job, run it without a cluster, and prove row by row that the answers are still the same."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong>, our constructed example, now knows what its nightly job takes, costs and answers. It also knows that one customer holds up everybody else.</p>
    <p>The team removes two old settings, and the job gets faster. The finance manager has one question: are the numbers still right? The team says the grand total matches. The finance manager once saw two customers swapped in a report with a perfect total, and asks for better proof.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> A before-and-after table with time, cost and answers, and a proof that covers all 60,000 rows.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers joins and skew", "Fix the slow step", '<span class="tag concept">5 min live</span>')}
    <p class="lede">The old job moved 50 million order lines, only to look up a region and a discount for each customer. The customer list has 5,000 rows. It is far easier to move the list.</p>
    {fig_a}
    {card("live", "Send the small table to the big one", 3, "<p>When Spark joins two tables, equal keys have to meet. It can move the rows of both tables, or copy the small table to every worker. The copy is called a <strong>broadcast join</strong>. No order line moves for it, so a huge customer no longer matters.</p><p>Spark does this by itself for tables it expects to be smaller than 10 MB. In 2019 somebody switched it off. The fix is to delete that line.</p>", True)}
    {card("self", "The second old setting, and when both tables are big", 3, "<p><strong>Adaptive query execution</strong> lets Spark change its plan while the job runs. It sees the real sizes, joins small pieces together, and can split a piece that is far too big. It has been on by default since Spark 3.2, and in 2019 somebody switched it off too.</p><p>That helps when both tables are too big to copy. If one piece is still too large, engineers <strong>salt</strong> the key: they add a small number to it, so that one customer becomes ten groups, and add those groups up in a second step. It works, but it makes the code harder to read. Try the other two first.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers proof", "Same total, wrong report?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Every migration reaches this moment: two reports, and one question. Are they the same?</p>
    {fig_b}
    {card("live", "Break it once, on purpose", 3, "<p>A row count and a grand total are quick, and they catch big accidents. They cannot see an amount in the wrong row. So compare every row, in both directions: what is only in the old report, and what is only in the new one.</p><p>Then make a small mistake on purpose. A check that has never failed may be checking nothing at all.</p>", True)}
    {card("self", "What if the reports are not the same?", 2, "<p>Then do not repair the new report yet. Look at a few of the rows first, and ask which side is right. Sometimes the old job was wrong for years. Write down each kind of difference and who accepted it, because somebody will ask again.</p><p>Common reasons are time zones at the end of a month, rounding, empty values, and data that arrived between the two runs. Tonight both reports read the same files, so the last one cannot happen.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers cost", "Where did the money go?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Without a cluster, you pay only while your job runs. A minute costs about four times as much as on Pellworth's old machine, but you no longer pay for waiting.</p>
    <div class="cost" id="machineornot"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Start with the nightly job. Then run it more and more often, until the machine is cheaper. How busy is the machine at that point?</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Three runs, and no machine to look after", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">You need the project from session 1, with its data and <code>before.json</code>. Copy one box at a time and wait until each run ends. I expect the three runs to cost less than 50 US cents together.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> If Google mentions a quota, or your limit in step 1 is too low, stop there and note the number: a paid account can ask for more on the quotas page of the console. If a run fails, wait two minutes and send the same box again; it gets a new name each time. If <code>after.py</code> says that the usage is not written down yet, wait two minutes too. If the line about rows says <code>not known</code>, Spark did not share its steps, and one of the seven checks stays open; the times, costs and answers are still good. Before you share a run's output, remove your project ID.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 3", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Split the credit.</strong> Look at your table. How much time did the change of machine save, and how much did the change of code? Remember that you also got more CPUs.</li>
      <li><strong>Write to the finance manager.</strong> In three sentences: what changed, how you know the numbers are the same, and what it costs now. Leave out every Spark word.</li>
      <li><strong>Look for your own 2019.</strong> Think of a system you know. Which setting does everybody leave alone, because nobody remembers why it is there?</li>
      <li><strong>Leave the project.</strong> Nothing is running. You pay only for a little storage, a few US cents a month.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 2 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its customers and all 50 million rows are invented")}</div>
    <p>Helps with the Professional Data Engineer exam: section 1.4 on checking a migration, 2.2 on Spark, and 5.1 on choosing between clusters that stay on and clusters for one job.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 2 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>The job is fast, and no machine waits for it. But its data can be read only by people who know Spark. In session 3 you write one table that Spark and BigQuery can both read, and ask when Spark is still worth it.</p>
  </div>

'''

write_page(2, "02-turn-the-machine-off.html", "Turn the machine off", DESC,
           'Turn the <span class="accent">machine off</span>',
           "Fix the step that everybody waits for, run the job without a cluster, and prove that not one cent has moved.",
           '''      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who finished session 1</span>
      <span class="chip audience">Needs the project from session 1</span>
      <span class="chip time">45 min, plus some waiting</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Joins, proof and cost</span>
      <span class="a3" style="flex:5">18-40 · Build-along: no machine</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "machine-or-not.js", body)
