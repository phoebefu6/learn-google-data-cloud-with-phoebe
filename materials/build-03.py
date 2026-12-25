"""Build session 3 so the page and the lab files can never disagree. Run from the repo root."""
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


a = pen("g3a") + rect(30, 80, 130, 60, "#F0EFFE") + rect(30, 230, 130, 60, "#F0EFFE") + rect(230, 140, 140, 90, "#E3B9D3")
a += rect(440, 60, 150, 70) + rect(440, 230, 150, 70, "#FBEFF6")
a += "".join(rect(690, y, 130, 34, c) for y, c in ((52, "#FFFFFF"), (98, "#FFFFFF"), (144, "#FFFFFF"), (262, "#FBEFF6")))
a += arrow("g3a", "M164 115 L224 165") + arrow("g3a", "M164 255 L224 210") + arrow("g3a", "M374 200 L434 248") + '<path d="M374 170 L434 110" stroke-dasharray="6 7"/>'
a += "".join(arrow("g3a", f"M594 {y1} L684 {y2}") for y1, y2 in ((82, 69), (95, 112), (108, 156), (238, 76), (246, 122), (256, 166), (268, 279))) + "</g>"
a += txt("g3aH", 30, 34, "ENGINES") + txt("g3aH", 230, 34, "CATALOG") + txt("g3aH", 440, 34, "LISTS OF FILES") + txt("g3aH", 690, 34, "FILES")
a += txt("g3aH", 95, 115, "Spark", True) + txt("g3aH", 95, 265, "BigQuery", True)
a += txt("g3aH", 300, 180, "order_lines", True) + txt("g3aH", 300, 202, "use list 2", True)
a += txt("g3aH", 515, 90, "List 1", True) + txt("g3aS", 515, 112, "before", True) + txt("g3aH", 515, 260, "List 2", True) + txt("g3aS", 515, 282, "now", True)
for y, t in ((52, "file A"), (98, "file B"), (144, "file C"), (262, "file D, late")):
    a += txt("g3aS", 755, y + 22, t, True)
a += txt("g3aG", 515, 156, "still there, for time travel", True) + txt("g3aG", 515, 326, "one small change moves everybody", True)
fig_a = fig("g3a", 850, 350, "How an Iceberg table works. Spark and BigQuery both ask the catalog for the table order_lines. The catalog points to the current list of files, list 2. List 2 names files A, B, C and the new file D. List 1, from before the late orders, names files A, B and C, and is still there for time travel. The data files are shared, not copied.", a, "a table is a list of files, plus one pointer")

b = pen("g3b") + rect(300, 50, 250, 60, "#FBEFF6") + rect(30, 190, 240, 130, "#F0EFFE") + rect(305, 190, 240, 130, "#F0EFFE") + rect(580, 190, 240, 130, "#E3B9D3")
b += arrow("g3b", "M340 114 L180 182") + arrow("g3b", "M425 114 L425 182") + arrow("g3b", "M510 114 L670 182") + "</g>"
b += txt("g3bH", 425, 85, "What does the job need?", True) + txt("g3bG", 200, 142, "joins and totals", True) + txt("g3bG", 492, 160, "both", True) + txt("g3bG", 660, 142, "real code", True)
for x, t, l1, l2, l3 in ((150, "SQL in BigQuery", "no machines, no start", "short, and many people", "can read it"), (425, "Spark writes, SQL reads", "one table for both,", "nothing is copied", "that is tonight"), (700, "Spark", "Python packages, files", "that are no tables, old", "Spark code you must keep")):
    b += txt("g3bH", x, 222, t, True) + txt("g3bH" if x == 700 else "g3bS", x, 250, l1, True) + txt("g3bH" if x == 700 else "g3bS", x, 272, l2, True) + txt("g3bH" if x == 700 else "g3bS", x, 294, l3, True)
fig_b = fig("g3b", 850, 344, "Choosing an engine by what the job needs. For joins and totals, use SQL in BigQuery: no machines, no start, short, and many people can read it. For real code, use Spark: Python packages, files that are not tables, and old Spark code that you must keep. If you need both, let Spark write and SQL read the same table, with nothing copied.", b, "start with SQL, and have a reason for Spark")

LAB, HOME = "labs/03-two-engines", "~/pellworth-data"
ENV = f"source {HOME}/env.sh"


def batch(name, main):
    return f"""{ENV}
gcloud dataproc batches submit pyspark {HOME}/{main} \\
  --batch={name}-$(date +%H%M%S) --labels=report={name} \\
  --region=$REGION --version=2.3 --ttl=30m \\
  --service-account=$SPARK_SA --deps-bucket=gs://$BUCKET --staging-bucket=$BUCKET \\
  --properties=spark.dynamicAllocation.enabled=false,spark.executor.instances=2,dataproc.lakehouse.catalog.lake=projects/$PROJECT_ID/catalogs/pellworth \\
  -- gs://$BUCKET 2>&1 | tee {HOME}/{name}.log"""


steps = "".join([
    step('<strong>Create the catalog.</strong> Open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account. This script switches on the catalog, gives Spark\'s identity two more roles, and creates a catalog called <code>pellworth</code> on top of your own bucket.',
         long_box("The catalog script", save_as("setup3.sh", f"{LAB}/setup3.sh")),
         box("Run on its own", f"bash {HOME}/setup3.sh")),
    step("<strong>Let Spark write the tables.</strong> Wait for <code>READY</code> first. The script turns the loose files into four tables: orders, customers, parts, and Spark's own monthly report. The orders are stored month by month.",
         long_box("From files to tables", save_as("to_table.py", f"{LAB}/to_table.py")),
         box("Write once", batch("table", "to_table.py"))),
    step("<strong>Read them from BigQuery.</strong> No import and no copy. <code>ask.py</code> sends one question to BigQuery and shows what it read. <code>LAKE</code> stands for your own catalog.",
         long_box("The question script", save_as("ask.py", f"{LAB}/ask.py")),
         box("Which regions do we sell to?", f"{ENV}\npython3 {HOME}/ask.py 'SELECT region, COUNT(*) AS customers FROM `LAKE.customers` GROUP BY region ORDER BY region'")),
    step("<strong>Write the nightly report in SQL.</strong> Read <code>report.sql</code> beside <code>new_report.py</code>. Then run both comparisons: a year against a month, and Spark's report against the one from SQL, row by row. Guess first: how many seconds will BigQuery need?",
         long_box("The report in SQL, and the comparison", save_as("report.sql", f"{LAB}/report.sql") + "\n" + save_as("engines.py", f"{LAB}/engines.py")),
         box("Two engines, one answer", f"{ENV}\npython3 {HOME}/engines.py")),
    step("<strong>Change the table with Spark.</strong> A thousand order lines arrive late. Spark adds them, and prints the table's history. Each line is one <strong>snapshot</strong>.",
         long_box("The late orders", save_as("late.py", f"{LAB}/late.py")),
         box("Add the late orders", batch("late", "late.py"))),
    step("<strong>Look back in time.</strong> BigQuery sees the new rows at once. Then ask it for the same table as it was two seconds before the change.",
         long_box("Now and before", save_as("travel.py", f"{LAB}/travel.py")),
         box("Now and before", f"{ENV}\npython3 {HOME}/travel.py")),
    step("<strong>Prove it.</strong> This check only reads. It prints no project IDs, billing IDs or addresses. You want <code>7 of 7 ready</code>.",
         long_box("The check", save_as("check3.py", f"{LAB}/check.py")),
         box("Check everything", f"{ENV}\npython3 {HOME}/check3.py")),
])

questions = [
    (1, "1 · Spark is replacing an Iceberg table and stops halfway. What does a BigQuery report show?",
     ["Half of the new rows", "The complete old table", "An error, until Spark runs again", "Old and new rows mixed"],
     "Readers follow the list that the catalog points to, and that pointer moves only at the very end. The half-written files are on no list, so nobody reads them."),
    (2, "2 · A nightly job joins four tables and adds up totals. Nobody has written it yet. Where do you start?",
     ["Spark, because the data is big", "Both, to compare them", "SQL in BigQuery", "A cluster that stays on"],
     "Joins and totals are what SQL does best, and more people can read and repair it. Choose Spark when you can name the reason, such as a Python package or files that are not tables."),
    (0, "3 · Your orders are stored by month. Which question reads the least?",
     ["Sales in June", "Sales of one customer, all year", "The average quantity, all year", "The number of pieces per part"],
     "For June, BigQuery can skip the files of the other eleven months. The other three questions need every month. In BigQuery you pay for what a question reads, so a good WHERE line saves money."),
]
L, B = "https://docs.cloud.google.com/lakehouse/docs", "https://docs.cloud.google.com/managed-spark/docs"
sources = [("How Google's Lakehouse works", f"{L}/lakehouse-basics"),
           ("Setting up the Iceberg catalog", f"{L}/set-up-lakehouse-iceberg-rest-catalog"),
           ("Reading tables, and time travel", f"{L}/query-table"),
           ("Spark with the catalog", f"{B}/guides/create-lakehouse"),
           ("Google's price for the catalog", "https://cloud.google.com/lakehouse/pricing"),
           ("Google's prices for BigQuery", "https://cloud.google.com/bigquery/pricing"),
           ("The Iceberg table format", "https://iceberg.apache.org/spec/"),
           ("How Iceberg keeps readers safe", "https://iceberg.apache.org/docs/latest/reliability/")]
cheat = [("Iceberg table", "Data files, lists of those files, and one pointer to the current list."), ("Catalog", "Keeps the pointer. Every engine asks it first."),
         ("Snapshot", "The table at one moment. Old ones make time travel possible."), ("Partition", "Rows stored by month, so a question about June skips the rest."),
         ("SQL first", "Joins and totals. Use Spark when you can name the reason."), ("Every new terminal", "source ~/pellworth-data/env.sh")]
DESC = "Session 3 of 6. Write one Iceberg table with Spark, read it from BigQuery without a copy, and find out when a job still needs Spark."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong>, our constructed example, has a nightly report that is fast, cheap and proven. But its data is a folder of files, and only people who know Spark can use it.</p>
    <p>The sales team works in SQL. So every Monday somebody copies the orders into a second system. One Monday the copy ran while Spark was still writing. Half of the months were missing, no error appeared, and sales reported the worst quarter in ten years.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> One table that Spark writes and BigQuery reads, the same report from both engines, and a way to see the table as it was before a change.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers open table formats", "A table is a list of files", '<span class="tag concept">5 min live</span>')}
    <p class="lede">A folder of Parquet files is not a table. Nothing says which files belong together, or whether somebody is still writing. <strong>Apache Iceberg</strong> adds exactly that.</p>
    {fig_a}
    {card("live", "One pointer, and everybody agrees", 4, "<p>Iceberg keeps a list of the files that make up the table. Each change writes new files and a new list, and then moves one pointer. The <strong>catalog</strong> keeps that pointer, so Spark and BigQuery always follow the same list.</p><p>The old list is called a <strong>snapshot</strong>, and it stays for a while. So you can ask for the table as it was yesterday.</p>", True)}
    {card("self", "What Google calls this, and what it cannot do yet", 3, "<p>Google's name is <strong>Lakehouse</strong>, and the catalog is the <strong>Lakehouse runtime catalog</strong>. Before April 2026 they were called BigLake and BigLake metastore, and the commands still say <code>biglake</code>.</p><p>Two limits matter here. BigQuery can read these tables, but changing them from BigQuery is still a preview, so tonight only Spark writes. And you cannot hide single rows or columns in them. Session 5 deals with private data in another way.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers safe changes", "What does the reader see?", '<span class="tag concept">4 min live</span>')}
    <p class="lede">Somebody opens a report at the very moment when Spark replaces the data. Choose the storage and the moment.</p>
    <div class="cost" id="whatreaderssee"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Let the job stop halfway, for good. Compare the folder with the Iceberg table. Which one would you notice first, and how?</p></div>
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers the choice of engine", "When is Spark worth it?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">With one table for both engines, you no longer choose once for everything. You choose for each job.</p>
    {fig_b}
    {card("live", "Start with SQL, and have a reason for Spark", 3, "<p>Pellworth's report is joins and totals. In SQL it is shorter, there is no machine to wait for, and the sales team can read it. So the honest answer for this job is SQL.</p><p>Spark earns its place when the work is real code: a Python package for each row, files that are no tables, or years of tested Spark code that nobody wants to rewrite. Say the reason out loud. If it is only that the data is big, look again.</p>", True)}
    {card("self", "How the two of them charge", 3, "<p>Spark charges for time: how many CPUs, for how long. BigQuery, in its normal pay-as-you-go mode, charges for reading: $6.25 for each TiB, and the first TiB each month is free. A slow Spark job costs more. In BigQuery, a question that reads too much costs more, even if it is quick.</p><p>So the habits differ too. In BigQuery, name only the columns you need and always say which months. A company that reads a lot can also rent a fixed amount of computing power instead.</p>")}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Write with one engine, read with the other", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">You need the project from sessions 1 and 2, with <code>after.json</code>. Copy one box at a time, in this order. I expect the two Spark runs to cost less than 30 US cents together, and BigQuery and the catalog to stay within their free amounts.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> New roles can take a few minutes. If a Spark run ends with <code>403</code> or <code>PERMISSION_DENIED</code>, wait three minutes and send the same box again. If BigQuery does not find the table, check that the run in step 2 printed four <code>TABLE</code> lines. If you add the late orders too early, the comparison cannot match any more, and the script tells you how to go back. Before you share a run's output, remove your project ID.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 4", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Ask your own question.</strong> Which five parts sold best in June? Watch how many MB it reads, then remove the line with the dates and look again.
      {box("Best sellers in June", f"{ENV}{chr(10)}python3 {HOME}/ask.py 'SELECT part, SUM(quantity) AS pieces FROM `LAKE.order_lines` WHERE ordered_at >= " + '"2026-06-01" AND ordered_at < "2026-07-01"' + " GROUP BY part ORDER BY pieces DESC LIMIT 5'")}</li>
      <li><strong>Look inside the table.</strong> List the files. Can you find the data, and the lists that belong to it?
      {box("Files and lists", f"{ENV}{chr(10)}gcloud storage ls -r gs://$BUCKET/lake/ | grep order_lines | head -40")}</li>
      <li><strong>Defend a choice.</strong> Take a job you know. In two sentences, say which engine it should use, and what would change your mind.</li>
      <li><strong>Leave the project.</strong> Nothing is running. You now store the orders twice, once as loose files and once as a table, which still costs only a few US cents a month.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 3 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its worst quarter and all order lines are invented")}</div>
    <p>Helps with the Professional Data Engineer exam: section 2.2 on Spark and BigQuery, 3 on storage and data lakes, and 5.1 on cost.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 3 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>Reports read a lot and change little. A shop does the opposite: many small changes, all at once. In session 4, 20 buyers want the last 5 parts, and two databases have to decide who gets them.</p>
  </div>

'''

write_page(3, "03-one-table-two-engines.html", "One table, two engines", DESC,
           'One table, <span class="accent">two engines</span>',
           "Write a table once with Spark, read it from BigQuery without a copy, and decide which engine each job really needs.",
           '''      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who finished session 2</span>
      <span class="chip audience">Needs the project from session 1</span>
      <span class="chip time">45 min, plus some waiting</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Tables, readers and engines</span>
      <span class="a3" style="flex:5">18-40 · Build-along: two engines</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "what-readers-see.js", body)
