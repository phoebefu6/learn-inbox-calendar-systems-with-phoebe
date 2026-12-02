"""Build assets/ics-sample.js: the constructed Corrie & Vane mailbox (180 mails) and one week of
meeting requests, plus the bench presets. Everything here is CONSTRUCTED (fictional agency,
fictional senders on the reserved .example domain). Deterministic: seed 20261202.
    python3 materials/build_ics_sample.py
Serialised with json.dumps, never string interpolation."""
import json, random, os

R = random.Random(20261202)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ME = "ops@corrievane.example"

CLIENTS = [("Ostrander Bank", "ostranderbank.example", ["Priya Nair", "Tom Ellery"]),
           ("Mirelle Cosmetics", "mirelle.example", ["Sofia Brandt", "Hana Okoro"]),
           ("Tovey Motors", "toveymotors.example", ["Dev Malhotra", "Ruth Callan"]),
           ("Greyfield University", "greyfield.example", ["Owen Pryce", "Lena Fisk"])]
VENUES = [("Ardlow Hall", "ardlowhall.example", "Marta Kell"),
          ("Pennick Pavilion", "pennick.example", "Joel Arden")]
SUPPLIERS = [("Larch AV", "larchav.example", "Sam Teague"),
             ("Copperleaf Catering", "copperleaf.example", "Nell Vauxhall"),
             ("Hollin Staging", "hollinstaging.example", "Ike Barros"),
             ("Swiftmark Print", "swiftmark.example", "Rosa Lind")]
TEAM = [("Ada Corrie", "ada"), ("Ben Vane", "ben"), ("Cleo Marsh", "cleo"), ("Dan Iqbal", "dan"),
        ("Eve Santos", "eve"), ("Finn Ross", "finn")]
EVENTS = {"ostranderbank.example": "client summit", "mirelle.example": "product launch",
          "toveymotors.example": "dealer awards", "greyfield.example": "graduation dinner"}

mails = []


def add(frm_name, frm, subject, snippet, label, important=False, att=None, age=0, unread=True,
        to=None):
    mails.append({"from": frm, "name": frm_name, "to": to or [ME], "subject": subject,
                  "snippet": snippet, "att": att or [], "age": age, "unread": unread,
                  "want": label, "imp": important})


# ---- clients: 44 (+2 written from personal addresses, no filter on a domain can catch them)
c_routine = [("Re: {ev} timings", "Thanks, the 7pm start works for us. Can you confirm the room layout?"),
             ("Guest list update", "Attached the latest guest list, 12 more names since Friday."),
             ("Re: menu options", "We prefer option B, with two vegan mains if possible."),
             ("Quick question on parking", "Do guests need to pre-book parking at the venue?"),
             ("Re: {ev} brief", "Looping in our comms lead for the speaker notes."),
             ("Photographer shortlist", "Of the three, we liked the second portfolio best."),
             ("Re: run of show", "Small edit to the welcome speech slot, see notes."),
             ("Branding files", "Logo pack and colour guide attached for the stage screens."),
             ("Re: dietary list", "Two more nut allergies, names in the sheet."),
             ("Thank you", "The team loved the walkthrough yesterday, thank you.")]
c_urgent = [("URGENT: headcount up to 340", "We need to confirm 340 guests by 2pm today, can the venue hold it?"),
            ("Contract signed, please countersign today", "Signed copy attached, legal needs yours back today."),
            ("Can we move the {ev}?", "Our CEO has a clash, is the 14th still possible at the same venue?"),
            ("Speaker cancelled", "Our keynote dropped out this morning, we need options by end of day."),
            ("Invoice query: deposit amount", "The deposit on the invoice does not match the quote, please check before we pay.")]
for name, dom, people in CLIENTS:
    ev = EVENTS[dom]
    picks = R.sample(c_routine, 8)
    for i, (s, b) in enumerate(picks):
        p = people[i % 2]
        att = []
        if "attached" in b.lower() or "files" in s.lower():
            att = [R.choice(["guest-list.xlsx", "brand-pack.zip", "notes.docx"])]
        add(p, f"{p.split()[0].lower()}@{dom}", s.format(ev=ev), b.format(ev=ev), "Clients", att=att)
    for s, b in c_urgent[:3] if dom != "toveymotors.example" else c_urgent[3:]:
        p = people[0]
        att = ["contract-signed.pdf"] if "Contract" in s else []
        add(p, f"{p.split()[0].lower()}@{dom}", s.format(ev=ev), b, "Clients", important=True, att=att)
# two client mails from personal addresses
add("Priya Nair", "priya.nair@mailbox.example", "Sending from my phone", "Can you call me before 11? Guest numbers again.", "Clients", important=True)
add("Owen Pryce", "owenp@inboxly.example", "Re: graduation dinner", "Writing from home, the dean approved the seating plan.", "Clients")

# ---- venues: 14, suppliers: 26 (incl. their invoices, which belong to Finance)
v_msgs = [("Floor plan v3", "Revised floor plan attached with the new bar position.", ["floor-plan-v3.pdf"]),
          ("Access times for load-in", "Load-in from 6am, the side gate code changes weekly.", []),
          ("Re: hold on the 14th", "We can hold the 14th until Friday noon.", []),
          ("Insurance certificate needed", "Please send your public liability certificate before load-in.", []),
          ("Re: AV in the main room", "The house projector is 6k lumens, see spec.", ["av-spec.pdf"]),
          ("Catering kitchen rules", "Only approved caterers in the kitchen, list attached.", ["kitchen-rules.pdf"])]
for name, dom, person in VENUES:
    for s, b, att in v_msgs:
        add(person, f"{person.split()[0].lower()}@{dom}", s, b, "Venues & suppliers", att=att)
add("Marta Kell", "marta@ardlowhall.example", "CANCELLED: main hall unavailable on the 9th", "A burst pipe means the main hall is closed on the 9th. Call me.", "Venues & suppliers", important=True)
add("Joel Arden", "joel@pennick.example", "Changed: load-in moved to 4am", "The council changed the road closure, load-in is now 4am.", "Venues & suppliers", important=True)
# venue newsletters: Reading, not Venues
add("Ardlow Hall", "news@ardlowhall.example", "Ardlow Hall newsletter: winter dates", "New winter packages and open evenings. Unsubscribe any time.", "Reading", age=0)
add("Pennick Pavilion", "news@pennick.example", "What's on at Pennick this season", "Spring open day, new terrace, early-bird rates. Unsubscribe here.", "Reading", age=3, unread=False)

s_msgs = [("Quote for {ev}", "Our quote is attached, valid for 30 days.", ["quote.pdf"]),
          ("Re: delivery window", "Our van can arrive between 7 and 8am.", []),
          ("Kit list confirmed", "Kit list confirmed, see the attached sheet.", ["kit-list.xlsx"]),
          ("Re: crew numbers", "We will bring four crew for the build.", []),
          ("Proofs ready", "Proofs for the menus and signage are attached.", ["proofs.pdf"])]
for name, dom, person in SUPPLIERS:
    for s, b, att in s_msgs:
        ev = R.choice(list(EVENTS.values()))
        add(person, f"{person.split()[0].lower()}@{dom}", s.format(ev=ev), b, "Venues & suppliers", att=att)
add("Sam Teague", "sam@larchav.example", "Crew short for Thursday", "Two crew off sick for Thursday's build, we need a decision today.", "Venues & suppliers", important=True)
add("Nell Vauxhall", "nell@copperleaf.example", "Allergen change on the menu", "Our supplier changed the dessert, it now contains nuts.", "Venues & suppliers", important=True)
# supplier invoices: Finance (the planted conflict with a sender-domain filter)
for name, dom, person in SUPPLIERS:
    for k in range(2):
        n = R.randint(4100, 4999)
        add(f"{name} Accounts", f"accounts@{dom}", f"Invoice {n}", f"Please find invoice {n} attached, due in 30 days.", "Finance", att=[f"invoice-{n}.pdf"])
add("Larch AV Accounts", "accounts@larchav.example", "Final notice: invoice 4417 overdue", "Invoice 4417 is 45 days overdue. Service may be paused.", "Finance", important=True, att=["invoice-4417.pdf"])

# ---- finance: 12 more (ledger app, bank, internal finance)
for k in range(5):
    n = R.randint(1000, 1999)
    add("Ledgerly", "notifications@ledgerly.example", f"Receipt {n} matched", f"Receipt {n} was matched to a bank line.", "Finance", unread=k > 1)
add("Ledgerly", "notifications@ledgerly.example", "Payment failed: Copperleaf deposit", "The scheduled payment to Copperleaf Catering failed. Action required.", "Finance", important=True)
for k in range(3):
    add("Dan Iqbal", "dan@corrievane.example", ["Expense claims due Friday", "Re: card statement", "Remittance advice: Ostrander deposit"][k],
        ["Please submit October expenses by Friday.", "Two lines on the card statement need receipts.", "Ostrander paid the deposit, remittance attached."][k],
        "Finance", att=[[], [], ["remittance.pdf"]][k])
add("Northcap Business Bank", "statements@northcapbank.example", "Your monthly statement is ready", "Your November statement is ready to view.", "Finance")
add("Northcap Business Bank", "statements@northcapbank.example", "Payment reminder: card balance", "A payment reminder for your business card balance.", "Finance")
add("Ada Corrie", "ada@corrievane.example", "Budget sign-off for Q1", "Can you send the Q1 events budget for sign-off today?", "Finance", important=True, att=["q1-budget.xlsx"])

# ---- team: 30 internal threads (some forward client mail: Team, not Clients)
t_msgs = [("Run sheet: {ev}", "Latest run sheet attached, please check the 6pm block.", ["run-sheet.xlsx"]),
          ("Re: rota next week", "I can cover Tuesday evening.", []),
          ("Lunch order", "Ordering from the deli at 12, reply with yours.", []),
          ("Re: staff briefing", "Briefing deck is in the shared drive.", []),
          ("Holiday request", "Can I take the 22nd off?", []),
          ("Re: van booking", "Van booked for Thursday, keys at reception.", []),
          ("Fwd: {cl} brief", "Forwarding the brief, can you take a look before our call?", []),
          ("Photos from last night", "Some great shots, folder link inside.", []),
          ("Re: supplier scores", "Updated the supplier scorecard.", ["scorecard.xlsx"]),
          ("Training on Thursday", "Fire marshal training at 3pm in the big room.", [])]
for k in range(28):
    nm, h = TEAM[k % 6]
    s, b, att = t_msgs[k % len(t_msgs)]
    ev = R.choice(list(EVENTS.values()))
    cl = R.choice([c[0] for c in CLIENTS])
    add(nm, f"{h}@corrievane.example", s.format(ev=ev, cl=cl), b, "Team", att=att, unread=k % 4 != 0)
add("Ada Corrie", "ada@corrievane.example", "Need you at 2pm: client escalation", "Ostrander are unhappy about the venue change, join me at 2.", "Team", important=True)
add("Ben Vane", "ben@corrievane.example", "Board pack due tomorrow", "Please add the events pipeline slide by tonight.", "Team", important=True)
add("Cleo Marsh", "cleo@corrievane.example", "Fwd: Ostrander invoice query", "Forwarding Priya's invoice query, can you answer her today?", "Team", important=True)
add("Eve Santos", "eve@corrievane.example", "Sick today", "I'm off sick, can someone cover the 10am call?", "Team", important=True)

# ---- reading: 18 newsletters (incl. old ones), one without the word newsletter
nl = [("Eventline Weekly", "hello@eventlineweekly.example", "Eventline Weekly: venues to watch", "This week: five new venues and a pricing survey."),
      ("Venue Digest", "digest@venuedigest.example", "Venue Digest newsletter #212", "Rate cards are rising, plus our booking calendar."),
      ("Stagecraft Monthly", "editor@stagecraft.example", "Lighting trends for 2027", "Warm white is back. Read online or unsubscribe."),
      ("Planner Pulse Podcast", "news@plannerpod.example", "New episode: the 4am load-in", "Listen now. Manage preferences or unsubscribe.")]
for k in range(18):
    nm, frm, s, b = nl[k % 4]
    age = [0, 0, 2, 5, 9, 14, 21, 30][k % 8]
    add(nm, frm, s, b, "Reading", age=age, unread=age == 0 or k % 3 == 0)

# ---- alerts: 24 automated (no-reply). Three matter today.
al = [("TicketDesk", "noreply@ticketdesk.example", "Daily sales summary", "142 tickets sold yesterday across 3 events."),
      ("TicketDesk", "noreply@ticketdesk.example", "New order #{n}", "Order #{n}: 2 tickets, dealer awards."),
      ("Shared Drive", "no-reply@drive.example", "Cleo shared 'Run sheets' with you", "You now have edit access."),
      ("CalendarBot", "no-reply@calendarbot.example", "Reminder: site visit tomorrow", "Ardlow Hall, 10:00."),
      ("SiteWatch", "alerts@sitewatch.example", "Uptime report", "Your event pages were up 99.98% last week."),
      ("Formly", "noreply@formly.example", "New RSVP for graduation dinner", "A guest submitted the RSVP form.")]
for k in range(23):
    nm, frm, s, b = al[k % len(al)]
    n = R.randint(20000, 29999)
    age = [0, 0, 0, 1, 4, 12, 40][k % 7]
    add(nm, frm, s.format(n=n), b.format(n=n), "Alerts", age=age, unread=age == 0)
add("TicketDesk", "noreply@ticketdesk.example", "Action required: ticket sales paused", "Sales for the dealer awards are paused: payout details failed verification.", "Alerts", important=True)
add("SiteWatch", "alerts@sitewatch.example", "DOWN: graduation RSVP page", "The RSVP page has returned errors for 20 minutes.", "Alerts", important=True)
add("Formly", "noreply@formly.example", "Form limit reached: Mirelle launch RSVPs", "Your form has stopped accepting responses. Action required.", "Alerts", important=True)

for i, m in enumerate(mails):
    m["id"] = "m%03d" % (i + 1)

# ------------------------------------------------------------------ calendar: one week of requests
def hm(s):
    h, m = s.split(":"); return int(h) * 60 + int(m)

REQ = [
    # day, start, len (None = you organise it: your default length), title, who, fixed
    (0, "09:00", 30, "Team stand-up", "team", True),
    (0, "10:00", 60, "Ostrander Bank: launch plan", "client", True),
    (0, "11:00", None, "Coordinator 1:1", "team", False),
    (0, "12:00", 60, "Ardlow Hall: site visit call", "venue", True),
    (0, "13:30", None, "Catering shortlist review", "supplier", False),
    (0, "14:30", 60, "Q1 planning", "team", False),
    (0, "16:00", None, "Run-sheet check", "team", False),
    (0, "17:30", 30, "Late debrief", "team", False),
    (1, "09:00", 30, "Team stand-up", "team", True),
    (1, "09:30", None, "Larch AV spec review", "supplier", False),
    (1, "11:00", 60, "Mirelle Cosmetics: brief", "client", True),
    (1, "13:00", None, "Budget tracker", "team", False),
    (1, "14:00", 30, "Hollin Staging call", "supplier", False),
    (1, "14:30", 60, "Design review", "team", False),
    (1, "16:00", 60, "Tovey Motors: dealer event", "client", True),
    (1, "18:00", 30, "Ops sync", "team", False),
    (2, "09:00", 30, "Team stand-up", "team", True),
    (2, "10:00", None, "Pennick Pavilion contract", "venue", False),
    (2, "11:00", 60, "Greyfield University: graduation", "client", True),
    (2, "12:30", 30, "Copperleaf tasting", "supplier", True),
    (2, "13:30", None, "Coordinator 1:1", "team", False),
    (2, "15:30", 60, "All-hands", "team", True),
    (2, "16:30", None, "Supplier invoices", "team", False),
    (3, "09:00", 30, "Team stand-up", "team", True),
    (3, "10:00", 60, "Ostrander Bank: run-through", "client", True),
    (3, "11:30", None, "Swiftmark print proofs", "supplier", False),
    (3, "13:30", 60, "Mirelle: venue options", "client", False),
    (3, "14:30", None, "Hiring interview prep", "team", False),
    (3, "16:00", 60, "Ardlow Hall: access walkthrough", "venue", True),
    (3, "17:00", 30, "Tovey Motors: late call", "client", True),
    (4, "09:00", 30, "Team stand-up", "team", True),
    (4, "10:00", None, "Week review", "team", False),
    (4, "11:00", 60, "Greyfield: rehearsal plan", "client", True),
    (4, "13:00", 60, "Lunch and learn", "team", False),
    (4, "14:30", None, "Friday reset", "team", False),
    (4, "15:30", 60, "Tovey Motors: sign-off", "client", True),
    (4, "16:30", None, "Next-week prep", "team", False),
]
reqs = [{"id": "r%02d" % (i + 1), "day": d, "start": hm(s), "len": ln, "title": t, "who": w, "fixed": fx}
        for i, (d, s, ln, t, w, fx) in enumerate(REQ)]

# ------------------------------------------------------------------ presets (the ladder)
CL = "{ostranderbank.example mirelle.example toveymotors.example greyfield.example}"
VS = "{ardlowhall.example pennick.example larchav.example copperleaf.example hollinstaging.example swiftmark.example}"
F_LABELS = [
    {"q": f"from:{CL}", "label": "Clients", "skip": False, "read": False, "stop": False},
    {"q": f"from:{VS}", "label": "Venues & suppliers", "skip": False, "read": False, "stop": False},
    {"q": "subject:{invoice remittance receipt \"payment reminder\"} OR from:ledgerly.example", "label": "Finance", "skip": False, "read": False, "stop": False},
    {"q": "from:{eventlineweekly.example venuedigest.example} OR subject:newsletter", "label": "Reading", "skip": False, "read": False, "stop": False},
    {"q": "from:{noreply no-reply}", "label": "Alerts", "skip": False, "read": False, "stop": False},
]
F_FIVE = [dict(f) for f in F_LABELS]
F_FIVE[3].update(skip=True)
F_FIVE[4].update(skip=True, read=True)
F_FIXED = [
    {"q": f"from:{CL}", "label": "Clients", "skip": False, "read": False, "stop": False},
    {"q": f"from:{VS} -from:accounts -from:news", "label": "Venues & suppliers", "skip": False, "read": False, "stop": False},
    {"q": "(subject:{invoice remittance receipt statement expense budget \"payment reminder\"} OR from:{accounts ledgerly.example northcapbank.example}) -from:" + CL, "label": "Finance", "skip": False, "read": False, "stop": False},
    {"q": "from:{eventlineweekly.example venuedigest.example news} OR subject:newsletter OR unsubscribe", "label": "Reading", "skip": True, "read": False, "stop": False},
    {"q": "from:{noreply no-reply alerts}", "label": "Alerts", "skip": False, "read": False, "stop": False},
    {"q": "from:{noreply no-reply alerts} -subject:{\"action required\" down failed limit}", "label": "", "skip": True, "read": True, "stop": False},
]
F_SHEET = [dict(f) for f in F_FIXED] + [
    {"q": "from:corrievane.example -subject:{invoice remittance budget expense statement}", "label": "Team", "skip": False, "read": False, "stop": False},
    {"q": "label:reading older_than:7d", "label": "", "skip": False, "read": True, "stop": False},
]
F_ONE = [{"q": "-from:corrievane.example", "label": "Later", "skip": True, "read": False, "stop": False}]

CAL_BASE = {"defaultLen": 60, "buffer": "none", "whStart": hm("08:00"), "whEnd": hm("19:00"), "focus": None, "autoDecline": False}
CAL_DEF = {"defaultLen": 30, "buffer": "end5", "whStart": hm("09:00"), "whEnd": hm("17:30"), "focus": [hm("13:30"), hm("15:30")], "autoDecline": False}
CAL_SHEET = dict(CAL_DEF, autoDecline=True)
CAL_ALL = dict(CAL_DEF, focus=[hm("09:00"), hm("17:30")], autoDecline=True)

presets = [
    {"id": "none", "note": "Nothing set up: all 180 mails sit in the inbox, unlabelled, and the calendar takes whatever lands (60-minute default, working hours 08:00 to 19:00, no focus block).", "name": "No filters", "filters": [], "cal": CAL_BASE},
    {"id": "labels", "note": "Five filters that only add labels. Nothing leaves the inbox yet, so nothing can hide; watch the mails that pick up two labels.", "name": "Labels only", "filters": F_LABELS, "cal": CAL_BASE},
    {"id": "five", "note": "The same five filters, now with Skip the inbox on Reading and Alerts (Alerts also marked read). The inbox shrinks; check what went with it.", "name": "Five filters", "filters": F_FIVE, "cal": CAL_BASE},
    {"id": "fixed", "note": "Conflicts fixed: the supplier filter skips accounts@ and news@ senders, Finance skips client senders, and alerts are labelled by one filter but skipped by another that spares the urgent ones.", "name": "Conflicts fixed", "filters": F_FIXED, "cal": CAL_BASE},
    {"id": "defaults", "note": "Same mail filters. Calendar: 30-minute default, end 5 minutes earlier, working hours 09:00 to 17:30, and a 13:30 to 15:30 focus block WITHOUT auto-decline.", "name": "+ calendar defaults", "filters": F_FIXED, "cal": CAL_DEF},
    {"id": "sheet", "note": "The ops lead's settings sheet: a Team filter and an old-newsletter mark-read filter join the mail rules; the focus block now auto-declines new invitations.", "name": "The settings sheet", "filters": F_SHEET, "cal": CAL_SHEET},
    {"id": "one", "note": "The anti-lever: one rule, skip the inbox for everything not from colleagues. The inbox looks wonderful.", "name": "Break it: one rule to rule them all", "filters": F_ONE, "cal": CAL_BASE, "anti": True},
    {"id": "declineall", "note": "The anti-lever: a focus block across the whole core day, auto-declining. Time comes back; look at who got declined.", "name": "Break it: auto-decline everything", "filters": F_FIXED, "cal": CAL_ALL, "anti": True},
]

data = {"note": "Constructed Corrie & Vane example: fictional agency, fictional senders on the reserved .example domain. Not real mail.",
        "me": ME, "labels": ["Clients", "Venues & suppliers", "Finance", "Team", "Reading", "Alerts"],
        "core": [hm("09:00"), hm("17:30")], "days": ["Mon", "Tue", "Wed", "Thu", "Fri"],
        "mails": mails, "requests": reqs, "presets": presets}
out = os.path.join(ROOT, "assets", "ics-sample.js")
with open(out, "w") as f:
    f.write("/* ics-sample.js - constructed Corrie & Vane example (fictional). Generated by materials/build_ics_sample.py; do not edit by hand. */\n")
    f.write("window.ICS_SAMPLE = " + json.dumps(data, separators=(",", ":"), ensure_ascii=True) + ";\n")
from collections import Counter
print(len(mails), "mails", dict(Counter(m["want"] for m in mails)), "important", sum(m["imp"] for m in mails), "requests", len(reqs), os.path.getsize(out), "bytes")
