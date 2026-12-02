"""ics_reference.py - Python twin of assets/ics-live.js (the rule tester), by Phoebe Fu.

    python3 materials/ics_reference.py ladder > py.json   every preset, mail + calendar
    python3 materials/ics_reference.py test               unit tests (materials/ics_rule_tests.json)
                                                          + a planted fault the tests must catch

MAIL: a parser + matcher for a documented SUBSET of Gmail search operators. It behaves like Gmail
for these operators on the constructed sample; Gmail itself may differ on edge cases.
  word / "exact phrase"   consecutive lower-case tokens in sender name+address, to, subject, snippet
  from: to: subject:      the same token match, inside that one field (to: also reads cc)
  has:attachment          at least one attachment
  filename:x              tokens of x inside an attachment name (filename:pdf)
  older_than:N(d|m|y)     age in days > N (m = 30 days, y = 365 days: an approximation)
  newer_than:N(d|m|y)     age in days < N
  label:x                 a label already on the mail, applied by an EARLIER filter in this run;
                          names compare lower-case with every non-alphanumeric run as "-"
  is:unread / is:read     read state at that moment in the run
  -x                      NOT x
  a OR b, {a b}           either; OR binds tighter than the implicit AND (Gmail behaviour)
  AND, a b                both
  ( )                     grouping; field:(a b) = field:a field:b, field:{a b} = field:a OR field:b
Tokens are runs of [a-z0-9]; "no-reply" is the two tokens "no reply".
Filters run in order on every mail; every matching filter applies (Gmail has no stop flag). The
optional "stop" flag mimics Outlook's "Stop processing more rules".

CALENDAR: a MODEL of how requests land (constructed week, documented rules):
  1. Meetings you organise use your default length; the buffer setting trims them
     (end5: end 5 min earlier, start5: start 5 min later, outlook: end early 5 min under an hour,
     10 min at an hour or longer). Meetings others organise keep their own length.
  2. Anchored requests (fixed: true) are placed first, at their time. One that touches an
     auto-declining focus block is declined.
  3. Movable requests follow, in arrival order. A request that fits (inside working hours, no
     clash, and not in an auto-declining focus block) lands where asked. Otherwise it is moved to
     the earliest free slot (5-minute steps) inside working hours and outside focus time: same
     day first, then later days. With no slot left in the week it lands after working hours on
     its own day (overrun).
  4. A focus block WITHOUT auto-decline is only a block: requests for that time still land on it.
  Measured on the fixed core day 09:00-17:30: free gaps (focus time counts as free), gaps of
  90+ minutes, days with a 120+ minute gap, meetings declined (client ones counted), moved,
  minutes after 17:30, and focus minutes lost to meetings.
"""
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FIELDS = ("from", "to", "subject", "has", "filename", "older_than", "newer_than", "label", "is")


# ---------------------------------------------------------------- mail: parser
class QueryError(Exception):
    pass


def lex(q):
    out, i, n = [], 0, len(q)
    while i < n:
        c = q[i]
        if c.isspace():
            i += 1
        elif c in "(){}":
            out.append(("p", c)); i += 1
        elif c == '"':
            j = q.find('"', i + 1)
            if j < 0:
                raise QueryError("unclosed quote")
            out.append(("q", q[i + 1:j])); i = j + 1
        elif c == "-" and (i + 1 < n and not q[i + 1].isspace()):
            out.append(("neg", "-")); i += 1
        else:
            j = i
            while j < n and not q[j].isspace() and q[j] not in '(){}"':
                if q[j] == ":":
                    j += 1
                    break
                j += 1
            w = q[i:j]
            if w.endswith(":"):
                f = w[:-1].lower()
                if f not in FIELDS:
                    raise QueryError("unsupported operator " + w)
                out.append(("f", f))
            else:
                out.append(("w", w))
            i = j
    return out


class Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        tok = self.peek(); self.i += 1; return tok

    def and_expr(self, field, stop):
        items = []
        while True:
            tok = self.peek()
            if tok is None or (tok[0] == "p" and tok[1] in stop):
                break
            if tok == ("w", "AND"):
                self.take(); continue
            items.append(self.or_expr(field, stop))
        if not items:
            raise QueryError("empty group")
        return items[0] if len(items) == 1 else ("and", items)

    def or_expr(self, field, stop):
        items = [self.unary(field, stop)]
        while self.peek() == ("w", "OR"):
            self.take()
            if self.peek() is None:
                raise QueryError("OR at the end")
            items.append(self.unary(field, stop))
        return items[0] if len(items) == 1 else ("or", items)

    def unary(self, field, stop):
        tok = self.peek()
        if tok and tok[0] == "neg":
            self.take()
            if self.peek() is None:
                raise QueryError("- at the end")
            return ("not", self.unary(field, stop))
        return self.primary(field, stop)

    def group(self, field):
        tok = self.take()
        if tok == ("p", "("):
            e = self.and_expr(field, ")")
            if self.take() != ("p", ")"):
                raise QueryError("unclosed (")
            return e
        items = []  # "{"
        while self.peek() is not None and self.peek() != ("p", "}"):
            if self.peek() == ("w", "OR"):
                self.take(); continue
            items.append(self.unary(field, "}"))
        if self.take() != ("p", "}"):
            raise QueryError("unclosed {")
        if not items:
            raise QueryError("empty group")
        return items[0] if len(items) == 1 else ("or", items)

    def primary(self, field, stop):
        tok = self.peek()
        if tok is None:
            raise QueryError("missing term")
        if tok[0] == "p" and tok[1] in "({":
            return self.group(field)
        if tok[0] == "p":
            raise QueryError("unexpected " + tok[1])
        if tok[0] == "f":
            self.take()
            nxt = self.peek()
            if nxt is None:
                raise QueryError(tok[1] + ": needs a value")
            if nxt[0] == "p" and nxt[1] in "({":
                return self.group(tok[1])
            if nxt[0] in ("w", "q"):
                self.take()
                return term(tok[1], nxt[1])
            raise QueryError(tok[1] + ": needs a value")
        self.take()
        if tok[0] in ("w", "q"):
            return term(field, tok[1])
        raise QueryError("unexpected token")


def term(field, value):
    v = value.lower()
    if field == "has" and v != "attachment":
        raise QueryError("has:" + v + " is not in the subset (only has:attachment)")
    if field == "is" and v not in ("unread", "read"):
        raise QueryError("is:" + v + " is not in the subset (only is:unread, is:read)")
    if field in ("older_than", "newer_than"):
        m = re.fullmatch(r"(\d+)([dmy])", v)
        if not m:
            raise QueryError(field + " needs a number and d, m or y")
        return ("term", field, int(m.group(1)) * {"d": 1, "m": 30, "y": 365}[m.group(2)])
    if field == "label":
        return ("term", field, labkey(v))
    if field not in ("has", "is") and not toks(v):
        raise QueryError("empty value")
    return ("term", field, v)


def parse(q):
    toks_ = lex(q or "")
    if not toks_:
        raise QueryError("empty query")
    p = Parser(toks_)
    e = p.and_expr(None, "")
    if p.peek() is not None:
        raise QueryError("unexpected " + str(p.peek()[1]))
    return e


# ---------------------------------------------------------------- mail: matcher
def toks(s):
    return re.findall(r"[a-z0-9]+", (s or "").lower())


def labkey(s):
    return "-".join(toks(s))


def seq_in(needle, hay):
    n = len(needle)
    if n == 0:
        return False
    for i in range(len(hay) - n + 1):
        if hay[i:i + n] == needle:
            return True
    return False


def match(e, m, st):
    k = e[0]
    if k == "and":
        return all(match(x, m, st) for x in e[1])
    if k == "or":
        return any(match(x, m, st) for x in e[1])
    if k == "not":
        return not match(e[1], m, st)
    _, f, v = e
    if f is None:
        hay = toks(" ".join([m["name"], m["from"], " ".join(m["to"]), m["subject"], m["snippet"]]))
        return seq_in(toks(v), hay)
    if f == "from":
        return seq_in(toks(v), toks(m["from"])) or seq_in(toks(v), toks(m["name"]))
    if f == "to":
        return any(seq_in(toks(v), toks(a)) for a in m["to"] + m.get("cc", []))
    if f == "subject":
        return seq_in(toks(v), toks(m["subject"]))
    if f == "has":
        return len(m["att"]) > 0
    if f == "filename":
        return any(seq_in(toks(v), toks(a)) for a in m["att"])
    if f == "older_than":
        return m["age"] > v
    if f == "newer_than":
        return m["age"] < v
    if f == "label":
        return v in st["labels"]
    if f == "is":
        return st["unread"] if v == "unread" else not st["unread"]
    raise QueryError("unknown field")


def tenths(a, b):
    return (a * 1000 + b // 2) // b if b else 0


def run_mail(mails, filters):
    parsed = []
    for f in filters:
        try:
            parsed.append(parse(f["q"]))
        except QueryError:
            parsed.append(None)
    per = [0] * len(filters)
    res = {"multi": 0, "conflicts": 0, "sorted": 0, "missed": 0, "wrong": 0, "hidden": 0,
           "inbox": 0, "inboxImportant": 0, "unreadInbox": 0}
    hidden_ids, conflict_ids, missed_ids = [], [], []
    for m in mails:
        st = {"labels": set(), "inbox": True, "unread": m["unread"]}
        names = {}
        hits = 0
        for i, f in enumerate(filters):
            e = parsed[i]
            if e is None or not match(e, m, st):
                continue
            per[i] += 1; hits += 1
            if f.get("label"):
                st["labels"].add(labkey(f["label"])); names[labkey(f["label"])] = f["label"]
            if f.get("skip"):
                st["inbox"] = False
            if f.get("read"):
                st["unread"] = False
            if f.get("stop"):
                break
        want = labkey(m["want"])
        if hits >= 2:
            res["multi"] += 1
        if len(st["labels"]) >= 2:
            res["conflicts"] += 1; conflict_ids.append(m["id"])
        if st["labels"] == {want}:
            res["sorted"] += 1
        if want not in st["labels"]:
            res["missed"] += 1; missed_ids.append(m["id"])
        if any(l != want for l in st["labels"]):
            res["wrong"] += 1
        if m["imp"] and not st["inbox"]:
            res["hidden"] += 1; hidden_ids.append(m["id"])
        if st["inbox"]:
            res["inbox"] += 1
            if m["imp"]:
                res["inboxImportant"] += 1
            if st["unread"]:
                res["unreadInbox"] += 1
    res["perFilter"] = per
    res["errors"] = [i for i, e in enumerate(parsed) if e is None]
    res["sortedPct10"] = tenths(res["sorted"], len(mails))
    res["hiddenIds"], res["conflictIds"], res["missedIds"] = hidden_ids, conflict_ids, missed_ids
    return res


# ---------------------------------------------------------------- calendar: the scheduler model
def span(r, s):
    if r["len"] is None:
        a, b = r["start"], r["start"] + s["defaultLen"]
        if s["buffer"] == "end5":
            b -= 5
        elif s["buffer"] == "start5":
            a += 5
        elif s["buffer"] == "outlook":
            b -= 5 if s["defaultLen"] < 60 else 10
        return a, b
    return r["start"], r["start"] + r["len"]


def overlaps(a, b, c, d):
    return a < d and c < b


def run_cal(reqs, s, core, ndays):
    focus = s.get("focus")
    placed = {d: [] for d in range(ndays)}
    out = {"declined": 0, "clientDeclined": 0, "moved": 0, "landed": 0}
    status = {}

    def in_focus(a, b):
        return focus is not None and overlaps(a, b, focus[0], focus[1])

    def free(d, a, b):
        return all(not overlaps(a, b, x, y) for x, y, _ in placed[d])

    def fits(d, a, b, respect_focus):
        if a < s["whStart"] or b > s["whEnd"]:
            return False
        if respect_focus and in_focus(a, b):
            return False
        return free(d, a, b)

    order = [r for r in reqs if r["fixed"]] + [r for r in reqs if not r["fixed"]]
    for r in order:
        a, b = span(r, s)
        d = r["day"]
        if r["fixed"]:
            if s["autoDecline"] and in_focus(a, b):
                out["declined"] += 1
                if r["who"] == "client":
                    out["clientDeclined"] += 1
                status[r["id"]] = "declined"
                continue
            placed[d].append((a, b, r["id"])); status[r["id"]] = "landed"; out["landed"] += 1
            continue
        if fits(d, a, b, s["autoDecline"]):
            placed[d].append((a, b, r["id"])); status[r["id"]] = "landed"; out["landed"] += 1
            continue
        ln = b - a
        spot = None
        for dd in range(d, ndays):
            t = s["whStart"]
            while t + ln <= s["whEnd"]:
                if fits(dd, t, t + ln, True):
                    spot = (dd, t); break
                t += 5
            if spot:
                break
        if spot is None:
            last = max([y for _, y, _ in placed[d]] + [s["whEnd"]])
            spot = (d, last)
        placed[spot[0]].append((spot[1], spot[1] + ln, r["id"]))
        status[r["id"]] = "moved"; out["moved"] += 1
    c0, c1 = core
    gaps90 = 0; days120 = 0; longest = []; meet = 0; overrun = 0; lost = 0
    for d in range(ndays):
        iv = sorted((max(a, c0), min(b, c1)) for a, b, _ in placed[d] if b > c0 and a < c1)
        merged = []
        for a, b in iv:
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        meet += sum(b - a for a, b in merged)
        t, gaps = c0, []
        for a, b in merged:
            gaps.append(a - t); t = b
        gaps.append(c1 - t)
        gaps90 += sum(1 for g in gaps if g >= 90)
        lg = max(gaps)
        longest.append(lg)
        if lg >= 120:
            days120 += 1
        for a, b, _ in placed[d]:
            if b > c1:
                overrun += b - max(a, c1)
        if focus is not None:
            fm = [(max(a, focus[0]), min(b, focus[1])) for a, b in merged if overlaps(a, b, focus[0], focus[1])]
            lost += sum(b - a for a, b in fm)
    out.update({"gaps90": gaps90, "days120": days120, "longest": longest, "meetingMin": meet,
                "overrun": overrun, "focusLost": lost, "status": status,
                "placed": {str(d): sorted([list(x) for x in placed[d]]) for d in placed}})
    return out


def load_sample():
    txt = open(os.path.join(ROOT, "assets", "ics-sample.js")).read()
    return json.loads(txt[txt.index("window.ICS_SAMPLE = ") + 20: txt.rindex(";")])


def ladder(S):
    out = {}
    for p in S["presets"]:
        out[p["id"]] = {"mail": run_mail(S["mails"], p["filters"]),
                        "cal": run_cal(S["requests"], p["cal"], S["core"], len(S["days"]))}
    return out


def run_tests(cases, match_fn):
    fails = 0
    base = {"name": "", "from": "", "to": ["ops@corrievane.example"], "subject": "", "snippet": "",
            "att": [], "age": 0, "unread": True}
    for c in cases:
        m = dict(base, **c.get("mail", {}))
        st = {"labels": set(c.get("labels", [])), "unread": m["unread"]}
        try:
            got = match_fn(parse(c["q"]), m, st)
        except QueryError:
            got = "error"
        if got != c["expect"]:
            fails += 1
            print("FAIL", c["q"], "expected", c["expect"], "got", got)
    return fails


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "ladder"
    if cmd == "ladder":
        print(json.dumps(ladder(load_sample()), indent=1, sort_keys=True))
    else:
        cases = json.load(open(os.path.join(ROOT, "materials", "ics_rule_tests.json")))
        fails = run_tests(cases, match)
        print(f"{len(cases) - fails}/{len(cases)} cases pass in python")

        def broken(e, m, st):  # planted fault: OR evaluated as AND
            if e[0] == "or":
                return all(broken(x, m, st) for x in e[1])
            if e[0] == "and":
                return all(broken(x, m, st) for x in e[1])
            if e[0] == "not":
                return not broken(e[1], m, st)
            return match(e, m, st)
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            pf = run_tests(cases, broken)
        print("planted fault (OR read as AND) caught by", pf, "cases")
        sys.exit(1 if fails or pf == 0 else 0)
