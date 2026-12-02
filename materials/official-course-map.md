# Official course map - learn-inbox-calendar-systems-with-phoebe

Internal build document (source map). Never linked from an audience page. Sources read 2026-12-02.
Vendor UIs change: every UI claim on a page says "at the time of writing (December 2026)".

## The question across all six sessions

What share of your mail could sort itself, and how much of your week do your calendar defaults give
away before anyone books you? Answered on the bench (session 4) with the constructed Corrie & Vane
example: the ops lead's settings sheet.

## Running case (constructed, label "Constructed Corrie & Vane example" every time)

Corrie & Vane, a constructed 30-person events agency. The ops lead (ops@corrievane.example) gets
about 180 mails a day and a back-to-back calendar of 30- and 60-minute meetings. All senders use the
reserved `.example` domain. Clients: Ostrander Bank, Mirelle Cosmetics, Tovey Motors, Greyfield
University. Venues: Ardlow Hall, Pennick Pavilion. Suppliers: Larch AV, Copperleaf Catering, Hollin
Staging, Swiftmark Print. Apps: Ledgerly (accounts), TicketDesk, SiteWatch, Formly, CalendarBot,
Shared Drive; bank Northcap Business Bank. Team: Ada Corrie, Ben Vane, Cleo Marsh, Dan Iqbal,
Eve Santos, Finn Ross. All fictional.

Running artifact: the ops lead's settings sheet.
s1 settings audit -> s2 6-label scheme -> s3 5 filters -> s4 rules tested on the bench (6 filters,
conflicts fixed) -> s5 calendar defaults that free a daily 2-hour block -> s6 shortcuts + scheduling
link + 10-minute Friday reset; the whole sheet scored on the bench.

The 6 labels: Clients · Venues & suppliers · Finance · Team · Reading · Alerts.

## Bench canon (python == node, 1976 values, compare-ladder.py exit 0, planted faults caught)

Sample: 180 mails (Clients 45, Venues & suppliers 36, Finance 21, Team 32, Reading 20, Alerts 26),
26 marked important (must be seen today), 150 unread, 25 older than today (1 to 40 days).
37 meeting requests Mon-Fri (17 anchored, 20 movable; 13 organised by the ops lead and so shaped by
her default length). Core day measured: 09:00 to 17:30.

| Rung (preset id) | Matches per filter | Sorted to the right label | 2+ labels | Missed | Important hidden | Inbox left | Days with 2h block | 90+ min blocks | Declined (client) | Moved | Min after 17:30 | Focus min lost | Longest gap per day (min) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| No filters (none) | - | 0 (0.0%) | 0 | 180 | 0 | 180 | 0 of 5 | 0 | 0 (0) | 0 | 60 | - | 30, 60, 60, 60, 60 |
| Labels only (labels) | 43, 47, 19, 11, 21 | 117 (65.0%) | 11 | 52 | 0 | 180 | 0 of 5 | 0 | 0 (0) | 0 | 60 | - | same |
| Five filters (five) | 43, 47, 19, 11, 21 | 117 (65.0%) | 11 | 52 | **2** | 148 | 0 of 5 | 0 | 0 (0) | 0 | 60 | - | same |
| Conflicts fixed (fixed, 6 filters) | 43, 36, 22, 20, 26, 23 | 146 (81.1%) | 0 | 34 | 0 | 137 | 0 of 5 | 0 | 0 (0) | 0 | 60 | - | same |
| + calendar defaults (defaults) | same as fixed | 146 (81.1%) | 0 | 34 | 0 | 137 | 0 of 5 | 2 | 0 (0) | 2 | 0 | **340** | 65, 60, 95, 95, 60 |
| The settings sheet (sheet, 8 filters) | 43, 36, 22, 20, 26, 23, 31, 8 | **177 (98.3%)** | 0 | 3 | 0 | 137 | **5 of 5** | 5 | 0 (0) | 12 | 0 | 0 | 120, 155, 150, 185, 150 |
| Break it: one rule (one) | 144 | 0 (0.0%) | 0 | 180 | **21** | **36** | 0 of 5 | 0 | 0 (0) | 0 | 60 | - | same as none |
| Break it: auto-decline everything (declineall) | same as fixed | 146 (81.1%) | 0 | 34 | 0 | 137 | 5 of 5 | 5 | **17 (8)** | 20 | **655** | 0 | 510 x 5 |

Readings the pages may quote (all printed by the widget):
- Labels only already sorts 117 of 180 (65.0%) without hiding anything; 11 mails get two labels
  (9 supplier invoices from accounts@ senders, 1 venue newsletter, 1 client "Invoice query").
- Five filters: Skip the inbox on Reading and Alerts takes the inbox from 180 to 148 and hides 2
  important mails (TicketDesk "Action required: ticket sales paused", Formly "Form limit reached").
  The third urgent alert (SiteWatch "DOWN") is sent from alerts@, which the five-filter Alerts query
  (from:{noreply no-reply}) does not cover, so it stays in the inbox unlabelled.
- Conflicts fixed: 0 conflicts, 0 hidden, 146 sorted (81.1%), inbox 137. Missed 34 = 32 Team mails
  (no Team filter yet) + 2 client mails from personal addresses. Wrong label 1 (a forwarded invoice
  query from a colleague lands in Finance; judgement call, left on purpose).
- The settings sheet: 177 of 180 sorted (98.3%), missed 3 (the two personal-address client mails
  no sender filter can catch, and the forwarded invoice query). Inbox stays 137: labels sort mail,
  they do not read it. Answer to the course question on this sample: about 98 percent can be
  LABELLED by rules; only 43 mails (180 - 137: newsletters and routine alerts) can safely leave the
  inbox unread by a person.
- One rule (skip the inbox for everything not from corrievane.example): inbox 36, 21 of 26 important
  mails hidden.
- Calendar baseline: 60-minute default, no buffer, working hours 08:00 to 19:00, no focus: longest
  free gap 30 to 60 minutes every day, no 90-minute block all week, 60 minutes of meetings after 17:30.
- + defaults (30 min, end 5 earlier, 09:00 to 17:30, focus 13:30 to 15:30 WITHOUT auto-decline):
  meetings land on the block anyway, 340 focus minutes lost over the week, 0 days with 2 hours.
- Settings sheet (same + auto-decline new invitations): 5 of 5 days with a 2-hour block, 12 movable
  requests moved, 0 declined, 0 minutes after 17:30.
- Auto-decline everything (focus 09:00 to 17:30, auto-decline): 17 declined including 8 client
  meetings, 655 minutes pushed past 17:30. "Time comes back" is the wrong reading.

Calendar variants (settings sheet with one setting changed; node one-liner, for s5 and s6):
| Variant | Days 2h | 90+ blocks | Declined (client) | Moved | After 17:30 | Meeting min in core | Longest gaps |
|---|---|---|---|---|---|---|---|
| sheet as is | 5 | 5 | 0 (0) | 12 | 0 | 1465 | 120,155,150,185,150 |
| default 60, no buffer | 5 | 5 | 0 (0) | 19 | **300** | 1620 | 150,150,150,180,150 |
| default 30, no buffer | 5 | 5 | 0 (0) | 12 | 0 | 1530 | 120,150,150,180,150 |
| default 45, end 5 | 5 | 5 | 0 (0) | 19 | 80 | 1580 | 150,140,150,180,130 |
| focus 09:00 to 11:00 | 5 | 7 | **7 (2)** | 5 | 0 | 1195 | 120,120,120,150,120 |
| working hours 08:00 to 19:00 | 5 | 5 | 0 (0) | 10 | 60 | 1180 | 150,155,150,245,210 |
| baseline + focus 13:30-15:30 auto-decline only | 5 | 5 | 0 (0) | 11 | 60 | 1560 | 150,180,150,150,150 |
| baseline + 30 min end 5 only (no focus) | 0 | 2 | 0 (0) | 0 | 60 | 1405 | 65,65,95,95,60 |
Reading: on this constructed week the auto-declining focus block is what creates the 2-hour block;
shorter defaults alone never do (0 days), but they decide what the block costs: with a 60-minute
default the same block pushes 300 minutes past 17:30. Where the block sits matters: at 09:00 to
11:00 it declines the stand-up and two client meetings.

Bench inputs the pages may NOT treat as findings: the important flags, intended labels and every
meeting time are constructed; the scheduler is a model (requesters "rebook to the earliest free
slot" is an assumption, not vendor behaviour). Real Gmail filters act on new mail only unless you
tick the apply-to-existing option; the bench runs over the whole sample at once.

Presets (exact queries live in assets/ics-sample.js; generated by materials/build_ics_sample.py):
- five: 1 Clients `from:{ostranderbank.example mirelle.example toveymotors.example greyfield.example}`;
  2 Venues & suppliers `from:{ardlowhall.example pennick.example larchav.example copperleaf.example hollinstaging.example swiftmark.example}`;
  3 Finance `subject:{invoice remittance receipt "payment reminder"} OR from:ledgerly.example`;
  4 Reading `from:{eventlineweekly.example venuedigest.example} OR subject:newsletter` + skip inbox;
  5 Alerts `from:{noreply no-reply}` + skip inbox + mark read.
- fixed: 2 adds `-from:accounts -from:news`; 3 becomes
  `(subject:{invoice remittance receipt statement expense budget "payment reminder"} OR from:{accounts ledgerly.example northcapbank.example}) -from:{client domains}`;
  4 adds `news` senders and the word `unsubscribe`; 5 Alerts `from:{noreply no-reply alerts}` label only;
  6 `from:{noreply no-reply alerts} -subject:{"action required" down failed limit}` skip inbox + mark read, no label.
- sheet: fixed + 7 Team `from:corrievane.example -subject:{invoice remittance budget expense statement}`
  + 8 `label:reading older_than:7d` mark read.

## Tester semantics (documented subset; printed on the widget)

word and "exact phrase": consecutive lower-case tokens ([a-z0-9]+) in sender name + address, to,
subject, snippet. from:/to:/subject: the same, inside that field. has:attachment. filename:x.
older_than:/newer_than: N d|m|y (m = 30 d, y = 365 d, an approximation). label:x (a label an EARLIER
filter in the run added; names compare with non-alphanumerics as "-"). is:unread / is:read. -x.
a OR b, {a b}; OR binds tighter than the implicit AND. ( ) grouping; field:(a b) and field:{a b}.
Every matching filter applies, top to bottom; "Stop" mimics Outlook's Stop processing more rules.
Unit tests: materials/ics_rule_tests.json, 59 cases, pass + fail per operator, 59/59 in python and
node; planted fault (OR read as AND) caught by 7 cases.

## Verified facts (tier: READ = read at source 2026-12-02; REPORTED = secondary or not on the page read)

Gmail (support.google.com)
- READ, Gmail Help "Refine searches in Gmail" (answer/7190): operators from:, to:, cc:/bcc:,
  subject:, after:/before:, older_than:/newer_than: with d, m, y, OR or { }, AND, -, AROUND, label:,
  category:, has: (attachment, drive, document, spreadsheet, presentation, youtube...), list:,
  filename:, " ", ( ), in:anywhere, in:archive, in:snoozed, is:muted, is:important/starred/unread/read,
  deliveredto:, size:/larger:/smaller:, +, rfc822msgid, has:userlabels/has:nouserlabels, header:.
  Examples on the page: `from:amy OR from:david`, `dinner -movie`, `subject:(dinner movie)`,
  `older_than:1y`, `filename:pdf`.
- READ, Gmail Help "Create rules to filter your emails" (answer/6579): filters can "send email to a
  label, or archive, delete, star, or automatically forward your mail". Steps: search box, Show
  search options, criteria, Create filter, choose actions, Create filter. Create from a message via
  More > Filter messages like these. Edit/delete in Settings > See all settings > Filters and Blocked
  Addresses. Export gives an .xml file; import via "Import filters". Forwarding filters affect only
  new messages; replies are filtered only if they match the same criteria.
- READ, Gmail API guide "Manage filters" (developers.google.com): archive = remove the INBOX label
  ("Archive the email (skip the inbox)"), mark read = remove UNREAD; "Filters only apply to specific
  messages and not the entire email thread"; "Only one user-defined label is allowed per filter."
- REPORTED (UI wording, not on the help pages read): the filter dialog options "Skip the Inbox
  (Archive it)", "Mark as read", "Star it", "Apply the label", "Forward it", "Delete it", "Never send
  it to Spam", "Always mark it as important", "Never mark it as important", "Categorize as", and the
  "Also apply filter to N matching conversations" checkbox. Say "at the time of writing, the filter
  dialog offers..." and tell readers to check their own.
- READ, Gmail Help "Create & manage labels" (answer/118708): "Labels are different from folders."
  Nest via "Nest label under". "When you delete an email, it's removed from every label and your
  inbox." Up to 100 custom label colours. Moving = unchecking the current label and selecting a new one.
- READ, Rodden & Leggett 2010, CHI Extended Abstracts, "Best of Both Worlds: Improving Gmail Labels
  with the Affordances of Folders": many users did not discover labels and asked why Gmail had no
  folders; the redesign added folder-like behaviour and adoption of labels rose. No usage numbers.
- READ, Gmail Help "Keyboard shortcuts" (answer/6594): turn on via Settings > See all settings >
  "Keyboard shortcuts on" > Save Changes. c compose, e archive, r reply, a reply all, f forward,
  / search, x select, Shift+i mark read, g then i inbox, l label, v move, j/k older/newer, o or Enter
  open, m mute, z undo, # delete, ? help.

Outlook (support.microsoft.com)
- READ, "Manage email messages by using rules in Outlook": rules built from Add a condition / Add
  an action / Add an exception; "By default, an inbox rule runs on incoming messages after you've
  created the rule"; Run rule now for existing mail; reorder with up/down arrows in Settings > Mail >
  Rules; new Outlook does not support rules for Gmail, Yahoo or iCloud accounts; some classic rules
  are client-side and cannot run in new Outlook.
- READ, "Stop processing more rules in Outlook": subsequent rules are ignored even if they apply;
  "In classic Outlook, rules are created with the Stop processing rules condition set as default,
  unless you create exceptions."
- REPORTED: the full condition and action list (From, Subject includes, Has attachment, Move to,
  Mark as read, Categorize, Pin, Forward...). Outlook categories are multi-valued like labels.
- READ, "Keyboard shortcuts for Outlook" (new Outlook for Windows): Ctrl+N new message (and new event
  in Calendar), Ctrl+R reply, Ctrl+Shift+R reply all, Ctrl+F forward, Ctrl+Enter send, Delete,
  Ctrl+Q mark read, Ctrl+U mark unread, Insert flag, Ctrl+1 mail, Ctrl+2 calendar, Ctrl+Z undo.
  Classic Outlook: Ctrl+Shift+V move to folder, Ctrl+E or F3 search. Outlook on the web / Outlook.com
  let you pick a shortcut set under Settings > General > Accessibility (the page names the place;
  the Gmail-style set is REPORTED).

Google Calendar
- READ, Workspace Updates blog, 2026-11-16, "Schedule meetings with a default 5-minute buffer in
  Google Calendar": Speedy meetings expands into per-calendar "Event duration & buffer" settings
  (Settings > Settings for my calendars > [calendar] > Event duration & buffer). Buffer options:
  None, Start 5 minutes later (30-min 9:00 slot runs 9:05 to 9:30), End 5 minutes earlier (9:00 to
  9:25). Previous Speedy meetings users migrate to End 5 minutes earlier. Admin default possible.
  Rollout: Rapid Release from 2026-11-16, Scheduled Release from 2026-12-11, up to 15 days.
  Available to all Workspace customers, Workspace Individual and personal Google accounts.
- REPORTED (third-party, older): Speedy meetings used to end 30-minute events 5 minutes early and
  longer ones 10 minutes early (so 25/50). Teach as history, not current UI.
- READ, Google Workspace admin help "Set the default duration for events in your organization"
  (search snippet; recommended 30 min, user default overrides) - REPORTED tier (snippet only).
- READ, Calendar Help "Use focus time": schedule a focus time event in Day or Week view; it can mute
  Chat notifications and automatically decline meetings; options "Only new meeting invitations" or
  "New and existing meetings" (default: both); needs an eligible Workspace account (Business
  Standard and Plus, Enterprise Standard and Plus, Education, Nonprofits).
- READ, Calendar Help "Set your working hours" (computer): Settings > General > Working hours (or
  Working hours & location) > Enable working hours; days and hours, split days with Add; work or
  school account; computer only; "To let people know you're unavailable when they try to schedule
  a meeting with you, turn on working hours." Working hours do NOT auto-decline (only out of office
  does, per the same page). Recurring weekly only.
- READ, Calendar Help "Create an appointment schedule": booking page, duration (30 example, Custom),
  "Add time between appointments", "Limit the number of appointments you accept in a single day",
  booking window with default "4-hour minimum lead time", "Check calendars for availability";
  personal Google Account or Workspace; not creatable in the mobile apps; some features need a
  Workspace or Google One subscription.

Outlook calendar
- READ, "End meetings early or start late": new Outlook Settings > Calendar > Events and
  invitations > "Shorten duration for all events", minutes chosen separately for events under one
  hour and one hour or longer; classic Outlook File > Options > Calendar > "Shorten appointments and
  meetings", End early or Start late. Dropdown values not listed on the page (REPORTED: 5 and 10).
- READ, "Set your work hours and location in Outlook": Settings > Calendar > Work hours and location,
  per-day hours and location; shown in the Scheduling Assistant; work or school account with a
  qualifying Microsoft 365 subscription.
- READ, Microsoft Learn "Personal Bookings FAQ" (2024-07-30): Bookings with me, auto-published with
  "15 mins meeting" and "30 mins meeting" types; 1:1 only; public and private meeting types, private
  can be single-use links; organiser needs a Bookings licence, bookers need no account; bookings go
  straight onto the Outlook calendar.

Research (filing vs searching: CONTESTED, teach the disagreement)
- READ (abstract), Whittaker, Matthews, Cerruti, Badenes, Tang 2011, "Am I wasting my time organizing
  email? A study of email refinding", CHI 2011, DOI 10.1145/1978942.1979457: 345 long-term users,
  85,000+ refinding actions in an instrumented client with search, folders, tagging, threading;
  complex folder preparation is inefficient and does not improve success; search and threading
  promote more effective finding; scrolling is the most common refinding behaviour. Full paper not
  read: no other numbers may be quoted.
- READ (abstract), Cecchinato, Sellen, Shokouhi, Smyth 2016, "Finding email in a multi-account,
  multi-device world", CHI 2016, DOI 10.1145/2858036.2858473: diary study, 16 participants; work
  accounts are more structured and email there is retrieved through folders; personal accounts have
  fewer folders and rely on search; retrieval mostly on laptops and PCs.
- The disagreement: Whittaker says filing does not pay at retrieval; Cecchinato finds people DO
  retrieve work mail through folders. Neither measures the cost of triage, which is what labels and
  filters are mostly for here (sorting on arrival, not finding later). Teach both; do not resolve.
- No study on email interruption cost was read at source: do not cite one.

## Seams (pick the side out loud, link with absolute https, never reteach)

- learn-time-management (s3 slack, s4 calendar bench): WHAT to schedule, estimates, slack, saying
  no. We own the calendar SETTINGS. s5 links
  https://phoebefu6.github.io/learn-time-management-with-phoebe/courses/03-slack-is-not-waste.html and
  https://phoebefu6.github.io/learn-time-management-with-phoebe/courses/04-the-calendar-bench.html
- learn-ai-productivity (s1 week audit, s2 rules vs a judge, s4 triage bench): AI triage, drafting,
  follow-ups. We own built-in filters and rules, no AI. s1 links
  https://phoebefu6.github.io/learn-ai-productivity-with-phoebe/courses/01-where-your-week-goes.html and
  https://phoebefu6.github.io/learn-ai-productivity-with-phoebe/courses/02-rules-against-a-judge.html
- learn-automation (Zapier, Make, n8n): cross-app automation. We stop at what the mail and calendar
  apps do natively. Link https://phoebefu6.github.io/learn-automation-with-phoebe/
- learn-focus s6 (a focus block you keep): why and how to keep the block. We own the setting that
  defends it (focus time auto-decline). Link
  https://phoebefu6.github.io/learn-focus-with-phoebe/courses/06-a-focus-block-you-keep.html
- learn-notion / learn-obsidian / learn-pkm: notes systems; no overlap.

## Per-session coverage

1. A week you can see: the settings layer (green). The settings layer (what the app does before you
   read: filters, labels, defaults, working hours, focus time, booking pages); what moves to the
   app vs stays with a human; the settings audit of the ops lead (baseline: 180 in the inbox, 0
   sorted, 0 two-hour blocks, 60 min after 17:30). Seam to ai-productivity. Build-along: settings
   audit.
2. Labels and folders that fit how you look things up (green). Gmail labels vs Outlook folders and
   categories; few labels; filing vs searching (Whittaker 2011 vs Cecchinato 2016, contested);
   label by how you will look it up and what you must act on; the 6-label scheme; labels-only rung
   (117 of 180, 11 double-labelled). Build-along: 6-label scheme.
3. Filters and rules: the search operators behind them (yellow). Gmail operators (read at source),
   filter actions, apply to existing mail, Outlook conditions/actions/exceptions, order, stop
   processing, one label per filter (API), filters act on messages not threads, skip-the-inbox risk
   (five filters hide 2 important). Build-along: 5 filters.
4. The rule tester (orange, bench). Both tabs, the whole ladder, both anti-levers, the subset and
   model labels. Build-along: fix the conflicts (6 filters), then defaults.
5. Calendar defaults: meeting length, buffers, working hours, focus time (orange). Event duration &
   buffer (Nov 2026), Speedy meetings history, Outlook shorten, working hours (do not auto-decline),
   focus time auto-decline options, appointment schedules / Bookings with me (booking-side defaults);
   variants table. Seams: time-management s3/s4, focus s6. Build-along: defaults that free a 2-hour
   block every day.
6. Shortcuts, scheduling links and a weekly reset (red). Turn on Gmail shortcuts; first eight keys;
   Outlook equivalents; scheduling link etiquette (offer, do not impose; private single-use links
   for VIPs; minimum notice; limit per day); the 10-minute Friday reset; capstone: the settings sheet
   on the bench (177 of 180, 5 of 5 days, 0 declined) plus the anti-levers as the two checks.

## Not covered (honest list)

AI triage, smart replies, summaries (learn-ai-productivity). Cross-app automation, Zapier, Make, n8n,
Apps Script (learn-automation). What to schedule, saying no, estimates (learn-time-management).
Spam filtering internals, SPF/DKIM/DMARC, security. Shared mailboxes and delegation in depth. Apple
Mail, Thunderbird, Fastmail and others (named, not taught). Mobile app settings (most settings here
are desktop or web only at the time of writing). Gmail operators outside the tested subset (AROUND,
size, after/before dates, category, list, deliveredto, header) are named, not run. Inbox Zero as a
named method (not read at source).

## Citation appendix (exact form for pages)

- Gmail Help, "Refine searches in Gmail", support.google.com/mail/answer/7190, read 2026-12-02
- Gmail Help, "Create rules to filter your emails", support.google.com/mail/answer/6579, read 2026-12-02
- Gmail Help, "Create & manage labels in Gmail", support.google.com/mail/answer/118708, read 2026-12-02
- Gmail Help, "Keyboard shortcuts for Gmail", support.google.com/mail/answer/6594, read 2026-12-02
- Google for Developers, Gmail API, "Manage filters", read 2026-12-02
- Rodden, K. and Leggett, M. (2010). Best of both worlds: improving Gmail labels with the affordances of folders. CHI 2010 Extended Abstracts.
- Google Workspace Updates, "Schedule meetings with a default 5-minute buffer in Google Calendar", 2026-11-16, read 2026-12-02
- Google Calendar Help, "Use focus time in Google Calendar", support.google.com/calendar/answer/11190973, read 2026-12-02
- Google Calendar Help, "Set your working hours", support.google.com/calendar/answer/7638168, read 2026-12-02
- Google Calendar Help, "Create an appointment schedule", support.google.com/calendar/answer/10729749, read 2026-12-02
- Microsoft Support, "Manage email messages by using rules in Outlook", read 2026-12-02
- Microsoft Support, "Stop processing more rules in Outlook", read 2026-12-02
- Microsoft Support, "Keyboard shortcuts for Outlook", read 2026-12-02
- Microsoft Support, "End meetings early or start late", read 2026-12-02
- Microsoft Support, "Set your work hours and location in Outlook", read 2026-12-02
- Microsoft Learn, "Personal Bookings Frequently Asked Questions", 2024-07-30, read 2026-12-02
- Whittaker, S., Matthews, T., Cerruti, J., Badenes, H. and Tang, J. (2011). Am I wasting my time organizing email? A study of email refinding. CHI 2011. doi:10.1145/1978942.1979457 (abstract read)
- Cecchinato, M. E., Sellen, A., Shokouhi, M. and Smyth, G. (2016). Finding email in a multi-account, multi-device world. CHI 2016. doi:10.1145/2858036.2858473 (abstract read)

## Thursday placements (calendar model, for figures; times are start to end)

- Baseline (none): 09:00-09:30 stand-up · 10:00-11:00 Ostrander run-through (client) · 11:30-12:30
  Swiftmark print proofs (hers, 60 default) · 13:30-14:30 Mirelle venue options (client, movable) ·
  14:30-15:30 hiring interview prep (hers) · 16:00-17:00 Ardlow Hall walkthrough (venue) ·
  17:00-17:30 Tovey late call (client). Gaps 30, 30, 60, 30; longest 60.
- + defaults (30 min, end 5 earlier, focus 13:30-15:30 NOT declining): print proofs 11:30-11:55,
  Mirelle 13:30-14:30 ON the block, interview prep 14:30-14:55 ON the block; longest gap 95
  (11:55-13:30); Thursday focus minutes lost 85.
- Settings sheet (same + auto-decline): interview prep moved to 09:30-09:55, Mirelle moved to
  11:55-12:55; 12:55 to 16:00 free = 185 minutes, the longest gap of the week.
