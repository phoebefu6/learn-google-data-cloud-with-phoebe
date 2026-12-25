"""Build session 1 so the page and the lab files can never disagree. Run from the repo root."""
from pathlib import Path

from kit import box, card, cheats, covered, fig, kicker, long_box, quiz, rect, step, txt, write_page


def save_as(name, source):
    code = Path(source).read_text().rstrip("\n")
    assert "END_OF_FILE" not in code
    return f"cat > ~/pellworth-data/{name} <<'END_OF_FILE'\n{code}\nEND_OF_FILE"


def pen(pid):
    return f'<g filter="url(#{pid}Sk)" stroke="#2A1524" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">'


a = pen("g1a") + rect(30, 70, 150, 250) + rect(690, 70, 130, 250)
a += "".join(rect(270, y, 130, 46, "#F0EFFE") for y in (70, 138, 206, 274))
a += rect(500, 70, 110, 32, "#F0EFFE") + rect(500, 114, 110, 32, "#F0EFFE") + rect(500, 158, 110, 32, "#F0EFFE") + rect(500, 202, 110, 118, "#E3B9D3")
a += "".join(f'<path d="M184 {y} L264 {y}" marker-end="url(#g1aAr)"/>' for y in (93, 161, 229, 297))
a += "".join(f'<path d="M404 {y} L494 {z}" marker-end="url(#g1aAr)"/>' for y, z in ((93, 86), (161, 130), (229, 174), (93, 236), (161, 254), (229, 270), (297, 288)))
a += "".join(f'<path d="M614 {y} L684 {y}" marker-end="url(#g1aAr)"/>' for y in (86, 130, 174, 260)) + "</g>"
a += txt("g1aH", 30, 34, "SPARK CUTS A JOB INTO PIECES, THEN REGROUPS THE ROWS")
a += txt("g1aH", 105, 186, "50 million", True) + txt("g1aH", 105, 206, "order lines", True)
for i, y in enumerate((70, 138, 206, 274)):
    a += txt("g1aS", 335, y + 28, f"piece {i + 1}", True)
for y, t in ((70, "C-0412"), (114, "C-2087"), (158, "C-3310")):
    a += txt("g1aS", 555, y + 21, t, True)
a += txt("g1aH", 555, 256, "C-0001", True) + txt("g1aH", 555, 276, "half the rows", True)
a += txt("g1aH", 755, 190, "Report", True) + txt("g1aS", 755, 210, "waits for all", True)
a += txt("g1aG", 335, 352, "1. read, side by side", True) + txt("g1aG", 555, 352, "2. regroup by customer", True)
fig_a = fig("g1a", 850, 376, "Spark cuts 50 million order lines into pieces and reads them side by side. Then it regroups the rows, so that all rows of one customer are in one place. Three customers have small groups. Customer C-0001 has half of all rows, in one big group. The report has to wait for every group.", a, "one customer's rows all go to one CPU")

b = pen("g1b") + rect(30, 60, 250, 230) + rect(300, 60, 250, 230, "#FBEFF6") + rect(570, 60, 250, 230)
b += '<path d="M590 128 L800 128 M590 182 L800 182 M590 236 L800 236" stroke-dasharray="6 7"/></g>'
b += txt("g1bH", 30, 34, "WRITE THE MIDDLE COLUMN BEFORE ANYBODY CHANGES ANYTHING")
b += txt("g1bH", 155, 90, "Three questions", True) + txt("g1bH", 425, 90, "Before", True) + txt("g1bH", 695, 90, "After", True)
for i, (q, w) in enumerate((("How long does it take?", "seconds, and the slowest step"), ("What does it cost?", "one run, and one month"), ("What does it answer?", "totals and a fingerprint"))):
    b += txt("g1bS", 155, 126 + 54 * i, q, True) + txt("g1bS", 425, 126 + 54 * i, w, True)
b += txt("g1bG", 155, 272, "ask them first", True) + txt("g1bG", 425, 272, "tonight", True) + txt("g1bG", 695, 272, "session 2", True)
fig_b = fig("g1b", 850, 312, "Three questions to ask before you change a job: how long does it take, what does it cost, and what does it answer. Tonight you fill in the before column: seconds and the slowest step, the cost of one run and of one month, and totals with a fingerprint. The after column stays empty until session 2.", b, "no before, no proof")

LAB, HOME = "labs/01-old-numbers", "~/pellworth-data"
ENV = f"source {HOME}/env.sh"
steps = "".join([
    step('<strong>Open the terminal, as the right person.</strong> In a browser profile signed in to your personal Google account, open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a>. Run this and click <strong>Authorize</strong> if asked. The starred account must be your personal one.',
         box("Who am I?", "gcloud auth list")),
    step("<strong>Build the project.</strong> The script makes a new project with billing, a budget alert, one identity for Spark and a private bucket. It asks two questions: is this your personal account, and which billing account should pay? Then it works alone for about three to five minutes.",
         long_box("The setup script", f"mkdir -p {HOME}\n" + save_as("setup.sh", "labs/00-rebuild/setup.sh")),
         box("Run on its own", f"bash {HOME}/setup.sh")),
    step("<strong>Switch on the old machine.</strong> Wait for <code>READY</code> first. This makes a small cluster: one machine with 4 CPUs, like the one Pellworth has left on since 2019. <strong>From now on you pay about 17 US cents an hour, plus a little for its disk.</strong> The last two lines are your safety net: it deletes itself after 30 minutes without work, and after 3 hours in any case.",
         box("One machine, with Spark on it", f"""{ENV}
gcloud dataproc clusters create old-nightly \\
  --region=$REGION --single-node --image-version=2.2-debian12 \\
  --master-machine-type=e2-standard-4 \\
  --master-boot-disk-type=pd-balanced --master-boot-disk-size=100GB \\
  --service-account=$SPARK_SA --bucket=$BUCKET --temp-bucket=$BUCKET \\
  --delete-max-idle=30m --delete-max-age=3h""")),
    step("<strong>Make the order history.</strong> While the cluster starts, save both files with a second terminal tab, or wait. The first invents 50 million order lines for 5,000 customers. The rows look random, but the same recipe always gives the same rows, so your answers can be compared with anybody's.",
         long_box("Two files: the data, and the old job", save_as("make_data.py", f"{LAB}/make_data.py") + "\n" + save_as("old_report.py", f"{LAB}/old_report.py")),
         box("Make 50 million rows", f"""{ENV}
gcloud dataproc jobs submit pyspark {HOME}/make_data.py \\
  --cluster=old-nightly --region=$REGION -- gs://$BUCKET 50000000""")),
    step("<strong>Run the old job.</strong> This is Pellworth's nightly report, untouched. Before you press Enter, write down your guess: how many seconds? <code>tee</code> keeps a copy of everything it prints, and the properties tell Spark to keep its own log in your bucket.",
         box("The job from 2019", f"""{ENV}
gcloud dataproc jobs submit pyspark {HOME}/old_report.py \\
  --cluster=old-nightly --region=$REGION \\
  --properties=spark.eventLog.enabled=true,spark.eventLog.dir=gs://$BUCKET/logs/old,spark.eventLog.compress=false,spark.eventLog.rolling.enabled=false \\
  -- gs://$BUCKET 2>&1 | tee {HOME}/old-run.log""")),
    step("<strong>Find out where the time went.</strong> This script reads Spark's log and draws one step on the CPUs that ran it. Look for the long row of <code>#</code>, and for the dots around it. Which customer is it?",
         long_box("The timeline reader", save_as("timeline.py", f"{LAB}/timeline.py")),
         box("Read the log", f"{ENV}\npython3 {HOME}/timeline.py")),
    step("<strong>Turn the machine off.</strong> Nobody did this for years. Your data, the log and the answers stay in the bucket. Wait until the command ends.",
         box("Delete the cluster", f"{ENV}\ngcloud dataproc clusters delete old-nightly --region=$REGION --quiet")),
    step("<strong>Prove it.</strong> This check only reads. It prints no project IDs, billing IDs or addresses, so its output is safe to share. You want <code>8 of 8 ready</code>.",
         long_box("The check", save_as("check1.py", f"{LAB}/check.py")),
         box("Check everything", f"{ENV}\npython3 {HOME}/check1.py")),
])

questions = [
    (1, "1 · In one step, 31 tasks take 2 seconds each and one takes 60. You double the CPUs. What happens to that step?",
     ["It takes half the time", "It takes about the same time", "It takes twice as long", "Spark splits the long task by itself, always"],
     "The long task runs on one CPU, however many there are. The others finish a little sooner, and then wait. Look at the uneven piece first, and at the number of machines second."),
    (3, "2 · A vendor's new version of a job is four times faster. What do you check before you say yes?",
     ["The vendor's reference customers", "Whether it uses a newer Spark", "The price of the new machine", "Whether it gives the same answers as the old one"],
     "A fast job with different totals is a new problem. Without saved answers from the old job, nobody can tell which one is right."),
    (0, "3 · A 4-CPU cluster works for 5 minutes a night and is never deleted. What do you pay for?",
     ["Every hour it exists, busy or not", "The 5 minutes of work", "Only the storage", "Only the hours when somebody is signed in"],
     "A cluster is billed for as long as it exists. That is why tonight's cluster has a time limit, and why session 2 begins with turning the machine off."),
]
B = "https://docs.cloud.google.com/managed-spark/docs"
sources = [("What Managed Service for Apache Spark is", f"{B}/concepts/overview"),
           ("Clusters with one machine", f"{B}/concepts/configuring-clusters/single-node-clusters"),
           ("Clusters that delete themselves", f"{B}/concepts/configuring-clusters/scheduled-deletion"),
           ("The identity a cluster runs as", f"{B}/concepts/configuring-clusters/service-accounts"),
           ("Sending a job to a cluster", f"{B}/guides/submit-job"),
           ("Tuning Spark jobs", f"{B}/support/spark-job-tuning"),
           ("How Spark shares out work", "https://spark.apache.org/docs/3.5.3/cluster-overview.html"),
           ("Spark's own log", "https://spark.apache.org/docs/3.5.3/monitoring.html")]
cheat = [("Task", "One piece of work, on one CPU."), ("Stage", "Tasks that can run side by side. The timeline calls it a step."),
         ("Shuffle", "Moving rows so that equal keys meet. Often the slow part."), ("Skew", "One key has far more rows, so one task runs far longer."),
         ("Before", "Seconds, cost and answers. Save them first."), ("Every new terminal", "source ~/pellworth-data/env.sh")]
DESC = "Session 1 of 6. Run an old nightly Spark job on 50 million rows, find the step that holds it up, and save its time, cost and answers before you change anything."

body = f'''  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong> is a constructed example: a supplier of industrial spare parts in Southeast Asia. Every night, one job adds up its sales per customer and per month. Over six sessions you move that job to Google's current data tools, and make its data safe and clear enough for an agent to use.</p>
    <p>A vendor visits Pellworth and promises to make the nightly job ten times faster. The room likes it. Then somebody asks: ten times faster than what? The job has run since 2019 on a machine that is never turned off. Nobody knows how long it takes, or what it costs.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> The old job's time, cost and answers, saved in one file, and a picture of the one task that everybody waits for.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers tasks and shuffles", "How Spark shares out work", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Spark is a free, open-source engine for jobs that are too big or too slow for one CPU. It cuts the data into pieces and works on many at the same time.</p>
    {fig_a}
    {card("live", "Reading is easy to share. Regrouping is not", 3, "<p>Reading files splits well: every CPU takes a piece, and nobody waits for anybody. Each piece of work is called a <strong>task</strong>.</p><p>Adding up sales per customer is different. All rows of one customer have to meet in one place, so Spark sends rows between tasks. That is a <strong>shuffle</strong>. If one customer has half of all rows, one task gets half of the work. This is called <strong>skew</strong>.</p>", True)}
    {card("self", "Two names for one product", 2, "<p>Google's service for Spark is now called <strong>Managed Service for Apache Spark</strong>. Until recently it was Dataproc. The commands still say <code>dataproc</code>, and so does the Professional Data Engineer exam guide, so you need both names.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers the baseline", "Three numbers before you touch it", '<span class="tag concept">5 min live</span>')}
    <p class="lede">You will be asked whether the new job is better. You can only answer if you measured the old one, and the best time to do that is before anybody changes it.</p>
    {fig_b}
    {card("live", "Time, cost and answers", 3, "<p><strong>Time</strong> alone hides the reason. Save the slowest step too, and how long its longest task took beside a typical one.</p><p><strong>Cost</strong> needs two numbers: what one run uses, and what the machine costs in a month. The distance between them is what you pay for waiting.</p><p><strong>Answers</strong> are the number people forget. Save the totals now. Later, when somebody says the new report looks different, you can prove whether it is.</p>", True)}
    {card("self", "Why the job counts in whole cents", 2, "<p>Computers round decimal numbers, and the result can depend on the order in which they are added. Spark adds in a different order every time. So the job keeps money in whole cents, and two correct runs give exactly the same total.</p><p>The fingerprint goes one step further. It turns every row of the report into a number and adds them all up. If one customer's total moves by one cent, the fingerprint changes.</p>")}
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers skew", "Why is it still running?", '<span class="tag concept">5 min live</span>')}
    <p class="lede">The usual answer to a slow job is a bigger machine. Try it here first. The settings start close to Pellworth's.</p>
    <div class="cost" id="slowworker"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Give the job 16 CPUs. Then cut the work into 200 pieces. Then make the biggest customer the same size as the others. Which of the three changes helps?</p></div>
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Run it once, exactly as it is", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">Everything runs in Cloud Shell, Google's free terminal in the browser. Copy one box at a time and read what comes back before you go on. I expect the whole session to cost less than 50 US cents, if you delete the cluster at the end.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> If the setup stops, read its last lines, fix that one thing and run it again: it skips what is already done. If the cluster is not created, delete it with the command from step 7, wait two minutes and create it again, because a new project needs time before every permission works. If Google mentions a quota, note the number it gives and stop there. If the terminal closes during a job, the job goes on without you; run it again so that <code>tee</code> can save its answers. Before you share anything except the timeline and the check, remove your email, project ID and billing ID.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 2", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Find the two old decisions.</strong> Open <code>old_report.py</code>. Somebody switched off two things in 2019, and left a comment for each. Write down what you would ask that person.
      {box("Read the settings", f"grep -A1 2019 {HOME}/old_report.py")}</li>
      <li><strong>Explain it in one sentence.</strong> Look at your timeline again. Tell a manager why a bigger machine will not help, without the words task, shuffle or skew.</li>
      <li><strong>Check your billing account.</strong> Session 2 needs 12 CPUs, and Google allows a free-trial project only 8. In the <a href="https://console.cloud.google.com/billing">billing console</a>, see whether your account is a paid one.</li>
      <li><strong>Leave the project.</strong> Without the cluster you pay only for about 1 GB of storage, a few US cents a month.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 1 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, its customers and all 50 million rows are invented")}</div>
    <p>Helps with the Professional Data Engineer exam: section 1.4 on planning migrations, 2.2 on Spark, and 5.1 on clusters that stay on or live for one job. For inventory, cutover and rollback, see <a href="https://phoebefu6.github.io/learn-ship-platform-migration-with-phoebe/">Data Platform Migration</a>.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 1 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>You know what the old job takes, costs and answers. In session 2 you remove the two old decisions, run the job without any machine of your own, and find out whether the answers still match.</p>
  </div>

'''

write_page(1, "01-write-down-the-old-numbers.html", "Write down the old numbers", DESC,
           'Write down the <span class="accent">old numbers</span>',
           "Run a nightly job on 50 million rows, exactly as you found it. Save its time, its cost and its answers, and find the one task that everybody waits for.",
           '''      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who know SQL and can run commands</span>
      <span class="chip audience">Needs a personal Google account with billing</span>
      <span class="chip time">45 min, plus some waiting</span>''',
           '''      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Tasks, baseline and skew</span>
      <span class="a3" style="flex:5">18-40 · Build-along: run the old job</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>''',
           "slow-worker.js", body)
