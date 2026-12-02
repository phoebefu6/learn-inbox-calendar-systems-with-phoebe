# Agent brief - shared by every fan-out page of learn-inbox-calendar-systems-with-phoebe

You are writing ONE static HTML session page. No servers, no npm. **If your target file already
exists on disk, do not write it; report that and stop.** Write the file, return its path and one
line of coverage. No HTML in your reply.

## Read first, in this order

1. The template page. Copy its structure, classes, SVG grammar and quiz markup EXACTLY, including
   how many options each question has (4):
   `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-inbox-calendar-systems-with-phoebe/courses/01-a-week-you-can-see.html`
   The bench page is a second example of the same grammar (figure prefixes t4a..t4d):
   `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-inbox-calendar-systems-with-phoebe/courses/04-the-rule-tester.html`
2. The source map: every verified number, its evidence tier, per-session coverage, the seams, the
   bench canon. Use ONLY its numbers; never invent a statistic; if a fact is missing, teach the
   uncertainty.
   `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-inbox-calendar-systems-with-phoebe/materials/official-course-map.md`
3. The stylesheet `:root` block for the palette tokens (first 30 lines are enough):
   `/Users/phoebe.fu/Documents/claude_work/github_repo/learn-inbox-calendar-systems-with-phoebe/assets/style.css`

## Page skeleton (keep every component)

toolbar (crumb EXACTLY "learn-inbox-calendar-systems-with-phoebe / Session N of 6" with the repo
name linked to ../index.html, #toggle-all, #zoom-toggle) · masthead (eyebrow "Learn Inbox &amp;
Calendar Systems with Phoebe · Session N of 6", h1 with one `<span class="accent">`, .sub, .chip-row
with the level chip given in your outline, the audience chip "Anyone with a busy inbox and a full
calendar; team leads setting norms", the chip "No account needed", the chip "45 min", .agenda a1-a4)
· main.wrap · section#intro (Part 0: kicker, .lede, .legend pills as in the template,
.callout.win "★ What you walk out with tonight") · 3 Parts, each `section.section#part-N` with
section-kicker (klabel "Part N · covers ...", h2, `.tag.concept "N min live"`), a `.lede`, ONE
figure, `details.card` accordions (summary: `.mode.live` or `.mode.self`, title, `.mini`,
`.caret ▶`), at least one `.callout.example` with `span.ex-pill` "Real world" per Part ·
section#demo-1 Build-along (kicker `.tag.demo "★ 22 min · everyone builds"`, .lede, ONE figure,
`.steps > .step`, each step a `p` and, where there is something to type or copy, a
`.prompt-box.good` carrying a `span.label` BELOW the `p`; the build-along content is in your outline)
· section#exercise Homework (ol, 4 items) · section#quiz (3 x `.quiz-q data-answer="0-based"`,
`p.qtext`, four `button.qopt` "A · ..." to "D · ...", `p.qwhy`; one `p.quiz-score` after the last;
vary the correct letter) · section#official, h2 EXACTLY "What this session teaches, and where it
came from", `.covered > .covered-row` (pill solid ✓ / light ◐ + name + note), then the `.mono` line
EXACTLY "Every fact on this page, and its verification tier, is recorded in the course's source
map." · section.cheat#cheatsheet (h3 "Session N cheat sheet <span>· pin this</span>", .grid-2 of
six .cheat-item) · `.callout.next` with `.nx-pill` "Next session" (session 6: no next callout; end
with a short closing callout.tip instead) · footer.pagefoot · `<script src="../assets/app.js?v=1">`.

Head: the template's social meta block with this page's own title/description/url (url
`https://phoebefu6.github.io/learn-inbox-calendar-systems-with-phoebe/courses/<file>`);
`<title>Session N · <title> - learn inbox calendar systems with phoebe</title>`;
`<link rel="stylesheet" href="../assets/style.css?v=1">`. Nothing else external (session 6 adds the
two bench scripts, see its outline).

First `details.card` in the FIRST Part is `open`; no other. Sentence case headings. Warm
practitioner voice, concrete, never dry. Inside prompt-boxes escape `&` `<` `>`. 450 to 650 lines
is guidance about depth, never a target: never collapse whitespace, dissolve a list into a
paragraph, or drop a component to fit.

## Hard rules (a violation is rework)

- NEVER an em dash or en dash, anywhere (prose, code, aria-labels, comments). Hyphen only.
- No meta text: never "this course", "in this course", "the course teaches", "banned here". State
  the professional norm directly with its reason. The two exact estate phrases above are the only
  self-references; "session 5" cross-references are fine.
- Attribution "by Phoebe Fu". Never "built with" a tool.
- Every number comes from the map or is labelled constructed. For constructed data print "your
  numbers will differ", never invented outputs as if run. Bench numbers: quote ONLY values in the
  map's canon tables (they are what the widget prints).
- Contested or missing evidence: teach the disagreement; never resolve what the literature has not
  (filing vs searching: Whittaker 2011 vs Cecchinato 2016, abstracts only; quote no other numbers
  from either paper).
- Citations in the exact form of the map's appendix; anything marked REPORTED is "reported" or
  phrased "at the time of writing, the dialog offers..."; every vendor UI claim says "at the time of
  writing" (December 2026) at least once per Part.
- NEVER "lottery" or "lotteries"; say the mechanism.
- Default to the English word. No Chinese terms needed.
- NO cross marks anywhere (✗ ✘ ✕ ❌ ×): label states in words ("Before", "wrong way", "hidden").
  Tick ✓ only inside the covered-row pills as in the template.
- Titles, widget ids and class names must not collide with siblings: never title or id anything
  "The calendar bench", "calendar-bench", "The triage bench", "triage-bench", "Rules against a
  judge", "Where your week actually goes", "A focus block you can keep", "Slack is not waste",
  "wf-bench". The bench is "the rule tester" (session 4).
- Running case: "Constructed Corrie &amp; Vane example" (exact words) at least once per page and on
  any figure showing its data. Never a real company as the case; real products (Gmail, Google
  Calendar, Outlook) only as described at their help pages. Never Phoebe's own work or employers.
- Seams (link with absolute https, never reteach): AI triage = learn-ai-productivity; what to
  schedule, estimates, slack, saying no = learn-time-management; cross-app automation =
  learn-automation; keeping a focus block = learn-focus s6. URLs are in the map.
- Light surfaces only: no dark section backgrounds. Dark fills inside a figure only behind white
  text (`#092D3E`, `#061F2B`, `#1B5E78`).

## Figure grammar (hand-drawn, every figure)

Palette, ONLY these hexes (no invented greys): #092D3E (primary) #061F2B (deep) #1B5E78 (mid)
#A6D0DE (soft) #EAF4F7 (tint) #0F1F27 (ink) #475B65 (muted) #C2D3DA (faint) #DCE7EB (hairline)
#F59E7A (warm fill, ONLY behind ink text, never text colour) #9C3A12 (warm ink, text on white or
#FDEEE6 only) #FDEEE6 (warm tint) #FBFDFD (paper) · `#FFFFFF` · universal reds `#991B1B` `#FEF2F2`
`#FCA5A5` only for a wrong-way panel or "hidden/declined".

- `<figure class="zoomable">` > `<svg viewBox="0 0 880 H" xmlns="http://www.w3.org/2000/svg"
  role="img" aria-label="the data, not the shape">` > `<defs>` + `<style>` + content, then
  `<figcaption>🔍 Click to zoom - takeaway</figcaption>`. Grow H, never W.
- Prefix unique per figure, used for every class and id: session 2 `s2a`..`s2d`, session 3
  `s3a`..`s3d`, session 5 `s5a`..`s5d`, session 6 `s6a`..`s6d` (a, b, c for Parts 1-3, d for the
  build-along).
- `<defs>` holds three things with the figure prefix P: a wobble filter `id="PSk"`
  (`feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="<int>"` +
  `feDisplacementMap scale="2.4" xChannelSelector="R" yChannelSelector="G"`, `x="-3%" y="-3%"
  width="106%" height="106%"`), a hachure pattern `id="PHc"` (7x7 userSpaceOnUse, rotate(-38), one
  #092D3E line, opacity .5), an open arrowhead `id="PAr"` (path `M1 1 L9 5 L1 9`, fill none, ink
  stroke 1.6). ALL shapes sit inside ONE `<g filter="url(#PSk)" fill="none" stroke="#0F1F27"
  stroke-width="2" stroke-linecap="round" stroke-linejoin="round">`; rects carry a tiny rotation
  (-1 to 1 degree for panels). Fills: white, #EAF4F7, the hachure for "the pile" or "the data", and
  #F59E7A ONLY for the one thing the figure is about. Text classes: `.PH` 800 12px ink heading ·
  `.PL` 600 12px ink label · `.PS` 400 11px muted · `.PB` 800 11px #9C3A12 · `.PV` 800 13-16px
  #061F2B value · `.PW` 800 12px white on a dark fill · `.PA` 700 11px #092D3E axis caption · `.PN`
  400 12px muted note. Font: `Inter, sans-serif`.
- ALL `<text>` OUTSIDE the filtered group, never below 10.5px. Text that sits on a filled shape
  must be inside that shape with room to spare; a label never crosses a line, arrow or box edge
  (the scanner fails it). Text on #F59E7A: ink only.
- Fit: max chars ≈ (box width - 20) / 7 at 12px, 6.4px/char at 11px; full-width note under 110
  chars; 40px between neighbouring point labels; bottom note 22px below the last row, H clears it by
  8px. When in doubt, shorten. Hand-stacked items must not overlap as painted rects.
- Floor: one figure per Part plus one in the build-along (4 figures). Draw the MECHANISM (how a
  label set routes a mail, how an operator tree matches, how a buffer moves an end time, how
  auto-decline sends a request elsewhere, how a reset loop catches drift), never a metaphor
  literally, never decoration.

## Voice and honesty

Every Part gets a "Real world" callout from the map's verified vendor facts or research. Constructed
cases say "Constructed Corrie &amp; Vane example" on the page. The calendar tab is a MODEL: say so
whenever you quote its numbers. Gmail filter dialog wording is REPORTED: phrase it "at the time of
writing, the filter dialog offers...". Speedy meetings 25/50 is REPORTED history. Outlook shorten
dropdown values are not listed on the help page: say "a number of minutes you choose".

## Cross-links (absolute URLs)

- AI Productivity s1: https://phoebefu6.github.io/learn-ai-productivity-with-phoebe/courses/01-where-your-week-goes.html
- AI Productivity s2: https://phoebefu6.github.io/learn-ai-productivity-with-phoebe/courses/02-rules-against-a-judge.html
- Time Management s3: https://phoebefu6.github.io/learn-time-management-with-phoebe/courses/03-slack-is-not-waste.html
- Time Management s4: https://phoebefu6.github.io/learn-time-management-with-phoebe/courses/04-the-calendar-bench.html
- Focus s6: https://phoebefu6.github.io/learn-focus-with-phoebe/courses/06-a-focus-block-you-keep.html
- Automation: https://phoebefu6.github.io/learn-automation-with-phoebe/
- Hub: https://phoebefu6.github.io/learn-with-phoebe/

## Footer chain and session titles

Footer left: "Session N of 6 · learn-inbox-calendar-systems-with-phoebe · by Phoebe Fu &nbsp;·&nbsp; 📚 <a href="https://phoebefu6.github.io/learn-with-phoebe/">Learn with Phoebe ↗</a>"
Footer right: "<a href="PREV">← Prev: <title></a> &nbsp;·&nbsp; <a href="NEXT">Next: <title> →</a>" (session 6: "← Prev" and "Course home →" linking ../index.html).

Session titles and files (exact):
1. A week you can see: the settings layer · 01-a-week-you-can-see.html
2. Labels and folders that fit how you look things up · 02-labels-that-fit-how-you-look.html
3. Filters and rules: the search operators behind them · 03-filters-and-rules.html
4. The rule tester · 04-the-rule-tester.html
5. Calendar defaults: meeting length, buffers, working hours, focus time · 05-calendar-defaults.html
6. Shortcuts, scheduling links and a weekly reset · 06-shortcuts-links-and-a-weekly-reset.html
