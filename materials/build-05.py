"""Build session 5 so the page and the lab files can never disagree. Run from the repo root."""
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


TOOLS = [("Mia Haddad", "leave it out", "nothing"), ("C-0002", "token", "CUSTOMER(52):bX7C..."), ("+1 212-555-0140", "mask", "*************40"),
         ("5 and 21 December", "shift both", "18 December, 3 January"), ("call Tom Silva", "find and label", "call [PERSON_NAME]"), ("born 31 August 1989", "make it rough", "born in the 1980s")]
a = pen("g5a")
for i in range(6):
    y = 52 + i * 58
    a += rect(30, y, 210, 42) + rect(325, y, 180, 42, "#F0EFFE") + rect(590, y, 230, 42, "#E3B9D3" if i else "#FFFFFF") + arrow("g5a", f"M244 {y + 21} L319 {y + 21}") + arrow("g5a", f"M509 {y + 21} L584 {y + 21}")
a += "</g>" + txt("g5aH", 30, 34, "WHAT WE KNOW") + txt("g5aH", 325, 34, "WHAT WE DO") + txt("g5aH", 590, 34, "WHAT ANALYSTS SEE")
for i, (x, y, z) in enumerate(TOOLS):
    v = 52 + i * 58 + 26
    a += txt("g5aS", 135, v, x, True) + txt("g5aH", 415, v, y, True) + txt("g5aH", 705, v, z, True)
fig_a = fig("g5a", 850, 412, "Six ways to hide a detail. The name is left out. The customer number becomes a token. The phone number is masked, except for the last two digits. Two dates move by the same number of days, so the 16 days between them stay. In free text, personal details are found and replaced by a label. A birthday becomes a decade.", a, "a different tool for each kind of detail")

b = pen("g5b") + rect(30, 70, 190, 74) + rect(320, 70, 200, 74, "#F0EFFE") + rect(620, 70, 200, 74, "#E3B9D3") + rect(320, 210, 200, 64) + rect(620, 210, 200, 64, "#FBEFF6")
b += arrow("g5b", "M224 107 L314 107") + arrow("g5b", "M524 107 L614 107") + arrow("g5b", "M420 206 L420 150") + arrow("g5b", "M720 148 L720 204") + '<path d="M270 40 L270 290" stroke-dasharray="6 7"/></g>'
b += txt("g5bH", 125, 102, "private file", True) + txt("g5bS", 125, 124, "names, phones, notes", True) + txt("g5bH", 420, 102, "privacy tool", True) + txt("g5bS", 420, 124, "hides, row by row", True)
b += txt("g5bH", 720, 102, "safe tables", True) + txt("g5bH", 720, 124, "tokens and groups", True) + txt("g5bH", 420, 238, "locked key", True) + txt("g5bS", 420, 260, "nobody ever sees it", True)
b += txt("g5bH", 720, 238, "analysts, and agents", True) + txt("g5bS", 720, 260, "see only this", True) + txt("g5bG", 125, 180, "stays with you", True)
fig_b = fig("g5b", 850, 306, "The path of the contacts. The private file, with names, phones and notes, stays with you. The privacy tool hides the details row by row, with a locked key that nobody ever sees. The result is a set of safe tables, with tokens and groups. Analysts and agents see only the safe tables.", b, "hide the people before anybody else looks")

LAB, HOME = "labs/05-keep-the-pattern", "~/pellworth-data"
ENV = f"source {HOME}/env.sh"

steps = "".join([
    step('<strong>Prepare the key.</strong> Open <a href="https://shell.cloud.google.com">shell.cloud.google.com</a> with your personal account. The script makes one key inside Google\'s key service, and a second key that is locked by the first. Only the locked version is saved.',
         long_box("The locked key", save_as("setup5.sh", f"{LAB}/setup5.sh")),
         box("Run on its own", f"bash {HOME}/setup5.sh")),
    step("<strong>Meet the customers.</strong> The second script invents a contact person for each of Pellworth's 5,000 customers. Read the three examples. What would you not want on a shared screen?",
         long_box("Helpers, and invented people", save_as("safe.py", f"{LAB}/safe.py") + "\n" + save_as("make_contacts.py", f"{LAB}/make_contacts.py")),
         box("Make the contacts", f"{ENV}\npython3 {HOME}/make_contacts.py")),
    step("<strong>Hide the people.</strong> Read <code>CONFIG</code> first: one rule for each kind of detail. Then run it. The last lines count how many personal details are still in the notes. No tool finds them all, so guess which kind it will miss.",
         long_box("The rules", save_as("hide.py", f"{LAB}/hide.py")),
         box("Make the safe copy", f"{ENV}\npython3 {HOME}/hide.py")),
    step("<strong>Check that the pattern is still there.</strong> The script asks the same 11 questions twice: once with the private file, and once with the safe tables only.",
         long_box("Before and after", save_as("compare.py", f"{LAB}/compare.py")),
         box("Same answers?", f"{ENV}\npython3 {HOME}/compare.py")),
    step("<strong>Now find somebody anyway.</strong> You are a curious colleague. You have no name and no key, but you were at a birthday party, and you know the street.",
         long_box("The curious colleague", save_as("find_me.py", f"{LAB}/find_me.py")),
         box("Find one person", f"{ENV}\npython3 {HOME}/find_me.py")),
    step("<strong>Repair it.</strong> With <code>groups</code>, the birthday becomes a decade, and the postcode goes. The customer's own name also leaves the notes, because we know it and do not need a tool to recognise it. Then compare and attack again.",
         box("Hide better, compare, attack", f"{ENV}\npython3 {HOME}/hide.py groups\npython3 {HOME}/compare.py\npython3 {HOME}/find_me.py")),
    step("<strong>Prove it.</strong> This check only reads. It prints no project IDs, billing IDs or contacts. You want <code>8 of 8 ready</code>.",
         long_box("The check", save_as("check5.py", f"{LAB}/check.py")),
         box("Check everything", f"{ENV}\npython3 {HOME}/check5.py")),
])

questions = [
    (1, "1 · Two tables must still join on the customer, but nobody may see the customer number. What do you use?",
     ["A mask, such as C-***2", "A token, made with one key", "A new random number in each table", "Nothing, a number is not a name"],
     "With one key, the same customer gets the same token in every table, so the join still works. A mask gives many customers the same value. New random numbers break the link between the tables."),
    (3, "2 · A table has no names. It shows each person's full birthday and postcode. Is it safe to share?",
     ["Yes, there are no names", "Yes, if the customer number is a token", "Only inside the company", "No, the two together often fit one person"],
     "You found one person in this way. Many people know a colleague's birthday and street. Look at details together, not one by one, and make them rougher until everybody is in a group."),
    (2, "3 · You replaced a careless table in BigQuery with a careful one. What can people with access still do?",
     ["Nothing, the old one is gone", "See the old table, but only with the key", "Read the old version, for a few days", "Read the old version forever"],
     "Time travel keeps the old version: 7 days normally, and 2 days in this lab. It is a great help after an accident, and a trap after a privacy mistake. So check the table before anybody gets access."),
]
S = "https://docs.cloud.google.com/sensitive-data-protection/docs"
sources = [("Finding and hiding: the methods", f"{S}/transformations-reference"),
           ("Tokens, and which key to use", f"{S}/pseudonymization"),
           ("Making a locked key", f"{S}/create-wrapped-key"),
           ("Shifting dates", f"{S}/concepts-date-shifting"),
           ("Measuring the risk", f"{S}/concepts-risk-analysis"),
           ("What Google can recognise", f"{S}/infotypes-reference"),
           ("Google's price for the privacy tool", "https://cloud.google.com/sensitive-data-protection/pricing"),
           ("BigQuery's time travel", "https://docs.cloud.google.com/bigquery/docs/time-travel"),
           ("European law on tokens", "https://gdpr-info.eu/recitals/no-26/")]
cheat = [("Leave it out", "The best way to hide a column is not to send it."), ("Token", "Same customer, same token. Tables still join. The key can undo it."),
         ("Mask", "Show the last two digits, and nothing else."), ("Shifted dates", "One person's dates move together, so the days between them stay."),
         ("Groups", "Decade and region, until everybody is one of at least 10."), ("Every new terminal", "source ~/pellworth-data/env.sh")]
DESC = "Session 5 of 6. Hide 5,000 customers with tokens, masks and shifted dates, prove that the answers stay the same, and try to find one person anyway."

body = f"""  <section class="section" id="intro">
    {kicker("Part 0", "Where we start")}
    <p class="lede"><strong>Pellworth Parts</strong>, our constructed example, wants an agent that answers questions about sales. For that it needs customers. It does not need to know who they are.</p>
    <p>An intern once shared a customer table with an outside agency. The names were gone, so everybody relaxed. A week later somebody at the agency said: this one is my neighbour. The table still had her birthday and her postcode.</p>
    <div class="legend">
      <span class="pill">🎫 Clear all three quiz questions to stamp your passport</span>
      <span class="pill">Live = presented in the 45 minutes</span>
      <span class="pill">Self-study = more depth, after class</span>
      <span class="pill">★ Build-along = do it yourself</span>
    </div>
    <div class="callout win"><p><strong>★ What you walk out with tonight.</strong> A customer table without people, proof that 11 business answers did not change, and an attack that you can run on any table before you share it.</p></div>
  </section>

  <section class="section" id="part-1">
    {kicker("Part 1 · covers hiding details", "Six ways to hide a detail", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Deleting everything is safe and useless. So ask of each column: what does an analyst still need from it?</p>
    {fig_a}
    {card("live", "Keep what the question needs", 4, "<p>To join two tables, you need to know that two rows belong to the same customer, but not which customer. A <strong>token</strong> gives you exactly that. To see how long people wait, you need the days between two dates, but not the dates. So both dates move by the same number of days.</p><p>Notes are the hard part, because people write anything into them. Google's <strong>Sensitive Data Protection</strong> looks for names, emails and phone numbers. It works with likelihoods, so it can miss some, and it cannot know your own customer numbers unless you describe them.</p>", True)}
    {card("self", "A token is not anonymous", 3, "<p>Whoever may use the key can turn a token back into the customer. That can be useful, for example when a machine must be called back. But under European law, such data is still personal data. The same rules apply to it.</p><p>So the key matters more than the table. In this lab it is locked by a second key inside Google's key service. You can use it, but you never see it. In a real company, very few people would be allowed to use it, and analysts would not be among them.</p>")}
  </section>

  <section class="section" id="part-2">
    {kicker("Part 2 · covers finding people again", "How many people fit?", '<span class="tag concept">4 min live</span>')}
    <p class="lede">You know one customer's birthday and address. Choose what the table shows, and see how many people it could be.</p>
    <div class="cost" id="whofits"></div>
    <div class="callout tip"><p><strong>Try this next.</strong> Find a setting where everybody is in a group of 10 or more, and you can still see sales by age and by place.</p></div>
  </section>

  <section class="section" id="part-3">
    {kicker("Part 3 · covers a safe path", "Hide first, then share", '<span class="tag concept">5 min live</span>')}
    <p class="lede">Session 3 showed that you cannot hide single rows or columns in the lake's tables. So the contacts never go there. Names and emails do not even leave your private folder.</p>
    {fig_b}
    {card("live", "Check two things before you share", 4, "<p><strong>Is the pattern still there?</strong> Ask the same business questions before and after. If a total changes, something broke, and people will go back to the old table.</p><p><strong>Can you find somebody?</strong> Look for groups that are too small. Ten is a common-sense limit for tonight, not a law. Your company may need more. And the safe tables get their own data set, so you can give access to them, and to nothing else.</p>", True)}
    {card("self", "What stays difficult", 3, "<p><strong>The giant.</strong> One customer buys half of everything. No token hides that. You can leave this customer out, or accept it and decide who may look.</p><p><strong>The fingerprint.</strong> The monthly totals are exact. Somebody who can also read Pellworth's own report can match the numbers, and link a token to a customer number. Rounded totals make that harder.</p><p><strong>The old version.</strong> BigQuery can show a replaced table as it was, for up to 7 days. I set it to 2 days, which is the shortest time that Google allows.</p>")}
  </section>

  <section class="section" id="demo-1">
    {kicker("Build-along", "Hide 5,000 people, then try to find one", '<span class="tag demo">★ 22 min · everyone builds</span>')}
    <p class="lede">You need the tables from session 3. Copy one box at a time, in this order. I expect the lab to cost one or two US cents: the key costs 6 US cents a month while it exists, and the rest stays within Google's free amounts.</p>
    <div class="steps">{steps}</div>
    <div class="callout tip"><p><strong>If something fails.</strong> A new product can need a few minutes. If a script says <code>403</code>, wait three minutes and send the same box again. If the setup stops, run it again, because it skips what is done. Do not delete <code>.locked-key</code>: without it, a new run makes different tokens. All people in this lab are invented, so you can share the results. With real customers, never share a note or an example.</p></div>
  </section>

  <section class="section" id="exercise">
    {kicker("Homework", "Before session 6", '<span class="tag exercise">15 min</span>')}
    <ol>
      <li><strong>Travel back to the careless copy.</strong> You replaced it. Is it gone? Do this within two days.
      {box("The table as it was", f"{ENV}{chr(10)}python3 {HOME}/safe.py " + '"SELECT * FROM ' + chr(92) + "`SAFE.contacts" + chr(92) + "` FOR SYSTEM_TIME AS OF TIMESTAMP '$(cat ~/pellworth-data/first-copy.txt)' LIMIT 3" + '"')}</li>
      <li><strong>Ask a useful question.</strong> Which age group in which region buys the most? You need no name for it.
      {box("Sales by age and region", f"{ENV}{chr(10)}python3 {HOME}/safe.py 'SELECT region, birth_decade, COUNT(DISTINCT customer) AS people, ROUND(SUM(value_cents) / 100) AS dollars FROM `SAFE.monthly_sales` JOIN `SAFE.contacts` USING (customer) GROUP BY region, birth_decade ORDER BY dollars DESC LIMIT 10'")}</li>
      <li><strong>Attack a table you know.</strong> Take one from your work, on paper only. Which two columns together would fit one person? Who knows both?</li>
      <li><strong>Leave the project.</strong> Nothing is running. Session 6 uses the safe tables.</li>
    </ol>
  </section>

  <section class="section" id="quiz">
    {kicker("Check yourself", "Three questions")}
    <p>Clear all three and session 5 gets stamped in your passport.</p>
    {quiz(questions)}
    <p class="quiz-score"></p>
  </section>

  <section class="section" id="official">
    {kicker("Sources covered", "What this session teaches, and where it came from")}
    <div class="covered">{covered(sources, "Constructed example; the company, the intern and all customers are invented")}</div>
    <p>Helps with the Professional Data Engineer exam: section 1 on security and privacy, and section 4 on sharing data.</p>
  </section>

  <section class="cheat" id="cheatsheet">
    <h3>Session 5 cheat sheet <span>· pin this</span></h3>
    <div class="grid-2">{cheats(cheat)}</div>
  </section>

  <div class="callout next">
    <span class="nx-pill">Next session</span>
    <p>The tables are fast, shared and safe. But what does <code>value_cents</code> mean, and is it before or after the discount? In session 6 an agent answers 12 questions, first without a catalog, and then with one.</p>
  </div>

"""

write_page(5, "05-hide-the-customer-keep-the-pattern.html", "Hide the customer, keep the pattern", DESC,
           'Hide the customer, <span class="accent">keep the pattern</span>',
           "Take the people out of a customer table, prove that the answers stay the same, and then try to find somebody anyway.",
           """      <span class="chip level">🟡 Practitioner</span>
      <span class="chip audience">Builders who finished session 4</span>
      <span class="chip audience">Needs the tables from session 3</span>
      <span class="chip time">45 min</span>""",
           """      <span class="a1" style="flex:1">0-3 · Start</span>
      <span class="a2" style="flex:4">3-18 · Hiding and finding</span>
      <span class="a3" style="flex:5">18-40 · Build-along: hide 5,000 people</span>
      <span class="a4" style="flex:1">40-45 · Q&amp;A</span>""",
           "who-fits.js", body)
