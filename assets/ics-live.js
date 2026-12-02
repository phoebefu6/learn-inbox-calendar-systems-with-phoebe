/* ics-live.js - the rule tester for learn-inbox-calendar-systems-with-phoebe, by Phoebe Fu.
   MAIL: a real parser + matcher for a documented subset of Gmail search operators, running your
   filters in order over the constructed Corrie & Vane mailbox (180 mails). It behaves like Gmail
   for these operators on this sample; Gmail itself may differ on edge cases.
   CALENDAR: a documented MODEL of how one constructed week of meeting requests lands under your
   calendar defaults. The Python twin is materials/ics_reference.py; materials/compare-ladder.py
   checks both print the same numbers on every preset. No dependencies; runs in node too. */
(function (root) {
  "use strict";

  var FIELDS = ["from", "to", "subject", "has", "filename", "older_than", "newer_than", "label", "is"];

  function QueryError(msg) { this.message = msg; }

  /* ------------------------------ mail: parser ------------------------------ */
  function isSpace(c) { return /\s/.test(c); }

  function lex(q) {
    var out = [], i = 0, n = q.length;
    while (i < n) {
      var c = q.charAt(i);
      if (isSpace(c)) { i++; }
      else if ("(){}".indexOf(c) >= 0) { out.push(["p", c]); i++; }
      else if (c === '"') {
        var j = q.indexOf('"', i + 1);
        if (j < 0) throw new QueryError("unclosed quote");
        out.push(["q", q.slice(i + 1, j)]); i = j + 1;
      }
      else if (c === "-" && i + 1 < n && !isSpace(q.charAt(i + 1))) { out.push(["neg", "-"]); i++; }
      else {
        var k = i;
        while (k < n && !isSpace(q.charAt(k)) && '(){}"'.indexOf(q.charAt(k)) < 0) {
          if (q.charAt(k) === ":") { k++; break; }
          k++;
        }
        var w = q.slice(i, k);
        if (w.charAt(w.length - 1) === ":") {
          var f = w.slice(0, -1).toLowerCase();
          if (FIELDS.indexOf(f) < 0) throw new QueryError("unsupported operator " + w);
          out.push(["f", f]);
        } else out.push(["w", w]);
        i = k;
      }
    }
    return out;
  }

  function same(t, a, b) { return t !== null && t[0] === a && t[1] === b; }

  function Parser(toks_) { this.t = toks_; this.i = 0; }
  Parser.prototype.peek = function () { return this.i < this.t.length ? this.t[this.i] : null; };
  Parser.prototype.take = function () { var t = this.peek(); this.i++; return t; };
  Parser.prototype.andExpr = function (field, stop) {
    var items = [];
    for (;;) {
      var t = this.peek();
      if (t === null || (t[0] === "p" && stop.indexOf(t[1]) >= 0 && stop !== "")) break;
      if (same(t, "w", "AND")) { this.take(); continue; }
      items.push(this.orExpr(field, stop));
    }
    if (!items.length) throw new QueryError("empty group");
    return items.length === 1 ? items[0] : ["and", items];
  };
  Parser.prototype.orExpr = function (field, stop) {
    var items = [this.unary(field, stop)];
    while (same(this.peek(), "w", "OR")) {
      this.take();
      if (this.peek() === null) throw new QueryError("OR at the end");
      items.push(this.unary(field, stop));
    }
    return items.length === 1 ? items[0] : ["or", items];
  };
  Parser.prototype.unary = function (field, stop) {
    var t = this.peek();
    if (t && t[0] === "neg") {
      this.take();
      if (this.peek() === null) throw new QueryError("- at the end");
      return ["not", this.unary(field, stop)];
    }
    return this.primary(field, stop);
  };
  Parser.prototype.group = function (field) {
    var t = this.take(), e;
    if (same(t, "p", "(")) {
      e = this.andExpr(field, ")");
      if (!same(this.take(), "p", ")")) throw new QueryError("unclosed (");
      return e;
    }
    var items = [];
    while (this.peek() !== null && !same(this.peek(), "p", "}")) {
      if (same(this.peek(), "w", "OR")) { this.take(); continue; }
      items.push(this.unary(field, "}"));
    }
    if (!same(this.take(), "p", "}")) throw new QueryError("unclosed {");
    if (!items.length) throw new QueryError("empty group");
    return items.length === 1 ? items[0] : ["or", items];
  };
  Parser.prototype.primary = function (field, stop) {
    var t = this.peek();
    if (t === null) throw new QueryError("missing term");
    if (t[0] === "p" && (t[1] === "(" || t[1] === "{")) return this.group(field);
    if (t[0] === "p") throw new QueryError("unexpected " + t[1]);
    if (t[0] === "f") {
      this.take();
      var nx = this.peek();
      if (nx === null) throw new QueryError(t[1] + ": needs a value");
      if (nx[0] === "p" && (nx[1] === "(" || nx[1] === "{")) return this.group(t[1]);
      if (nx[0] === "w" || nx[0] === "q") { this.take(); return term(t[1], nx[1]); }
      throw new QueryError(t[1] + ": needs a value");
    }
    this.take();
    if (t[0] === "w" || t[0] === "q") return term(field, t[1]);
    throw new QueryError("unexpected token");
  };

  function term(field, value) {
    var v = value.toLowerCase();
    if (field === "has" && v !== "attachment") throw new QueryError("has:" + v + " is not in the subset (only has:attachment)");
    if (field === "is" && v !== "unread" && v !== "read") throw new QueryError("is:" + v + " is not in the subset (only is:unread, is:read)");
    if (field === "older_than" || field === "newer_than") {
      var m = /^(\d+)([dmy])$/.exec(v);
      if (!m) throw new QueryError(field + " needs a number and d, m or y");
      return ["term", field, parseInt(m[1], 10) * ({ d: 1, m: 30, y: 365 })[m[2]]];
    }
    if (field === "label") return ["term", field, labkey(v)];
    if (field !== "has" && field !== "is" && !toks(v).length) throw new QueryError("empty value");
    return ["term", field || null, v];
  }

  function parse(q) {
    var t = lex(q || "");
    if (!t.length) throw new QueryError("empty query");
    var p = new Parser(t);
    var e = p.andExpr(null, "");
    if (p.peek() !== null) throw new QueryError("unexpected " + p.peek()[1]);
    return e;
  }

  /* ------------------------------ mail: matcher ------------------------------ */
  function toks(s) { return String(s || "").toLowerCase().match(/[a-z0-9]+/g) || []; }
  function labkey(s) { return toks(s).join("-"); }
  function seqIn(needle, hay) {
    var n = needle.length;
    if (!n) return false;
    for (var i = 0; i + n <= hay.length; i++) {
      var ok = true;
      for (var j = 0; j < n; j++) if (hay[i + j] !== needle[j]) { ok = false; break; }
      if (ok) return true;
    }
    return false;
  }

  function match(e, m, st) {
    var k = e[0], i;
    if (k === "and") { for (i = 0; i < e[1].length; i++) if (!match(e[1][i], m, st)) return false; return true; }
    if (k === "or") { for (i = 0; i < e[1].length; i++) if (match(e[1][i], m, st)) return true; return false; }
    if (k === "not") return !match(e[1], m, st);
    var f = e[1], v = e[2];
    if (f === null) return seqIn(toks(v), toks([m.name, m.from, m.to.join(" "), m.subject, m.snippet].join(" ")));
    if (f === "from") return seqIn(toks(v), toks(m.from)) || seqIn(toks(v), toks(m.name));
    if (f === "to") return m.to.concat(m.cc || []).some(function (a) { return seqIn(toks(v), toks(a)); });
    if (f === "subject") return seqIn(toks(v), toks(m.subject));
    if (f === "has") return m.att.length > 0;
    if (f === "filename") return m.att.some(function (a) { return seqIn(toks(v), toks(a)); });
    if (f === "older_than") return m.age > v;
    if (f === "newer_than") return m.age < v;
    if (f === "label") return st.labels.indexOf(v) >= 0;
    if (f === "is") return v === "unread" ? st.unread : !st.unread;
    throw new QueryError("unknown field");
  }

  function tenths(a, b) { return b ? Math.floor((a * 1000 + Math.floor(b / 2)) / b) : 0; }

  function runMail(mails, filters) {
    var parsed = filters.map(function (f) { try { return parse(f.q); } catch (err) { return null; } });
    var per = filters.map(function () { return 0; });
    var res = { multi: 0, conflicts: 0, sorted: 0, missed: 0, wrong: 0, hidden: 0, inbox: 0, inboxImportant: 0, unreadInbox: 0 };
    var hiddenIds = [], conflictIds = [], missedIds = [], detail = {};
    mails.forEach(function (m) {
      var st = { labels: [], inbox: true, unread: m.unread }, hits = 0, names = [];
      for (var i = 0; i < filters.length; i++) {
        var f = filters[i];
        if (parsed[i] === null || !match(parsed[i], m, st)) continue;
        per[i]++; hits++;
        if (f.label) { var lk = labkey(f.label); if (st.labels.indexOf(lk) < 0) { st.labels.push(lk); names.push(f.label); } }
        if (f.skip) st.inbox = false;
        if (f.read) st.unread = false;
        if (f.stop) break;
      }
      var want = labkey(m.want);
      if (hits >= 2) res.multi++;
      if (st.labels.length >= 2) { res.conflicts++; conflictIds.push(m.id); }
      if (st.labels.length === 1 && st.labels[0] === want) res.sorted++;
      if (st.labels.indexOf(want) < 0) { res.missed++; missedIds.push(m.id); }
      if (st.labels.some(function (l) { return l !== want; })) res.wrong++;
      if (m.imp && !st.inbox) { res.hidden++; hiddenIds.push(m.id); }
      if (st.inbox) { res.inbox++; if (m.imp) res.inboxImportant++; if (st.unread) res.unreadInbox++; }
      detail[m.id] = { labels: names, inbox: st.inbox, unread: st.unread };
    });
    res.perFilter = per;
    res.errors = [];
    parsed.forEach(function (e, i) { if (e === null) res.errors.push(i); });
    res.sortedPct10 = tenths(res.sorted, mails.length);
    res.hiddenIds = hiddenIds; res.conflictIds = conflictIds; res.missedIds = missedIds;
    Object.defineProperty(res, "detail", { value: detail, enumerable: false });
    return res;
  }

  /* ------------------------------ calendar: the scheduler model ------------------------------ */
  function span(r, s) {
    if (r.len === null) {
      var a = r.start, b = r.start + s.defaultLen;
      if (s.buffer === "end5") b -= 5;
      else if (s.buffer === "start5") a += 5;
      else if (s.buffer === "outlook") b -= s.defaultLen < 60 ? 5 : 10;
      return [a, b];
    }
    return [r.start, r.start + r.len];
  }
  function overlaps(a, b, c, d) { return a < d && c < b; }

  function runCal(reqs, s, core, ndays) {
    var focus = s.focus || null, placed = {}, d, out = { declined: 0, clientDeclined: 0, moved: 0, landed: 0 }, status = {};
    for (d = 0; d < ndays; d++) placed[d] = [];
    function inFocus(a, b) { return focus !== null && overlaps(a, b, focus[0], focus[1]); }
    function free(dd, a, b) { return placed[dd].every(function (x) { return !overlaps(a, b, x[0], x[1]); }); }
    function fits(dd, a, b, respectFocus) {
      if (a < s.whStart || b > s.whEnd) return false;
      if (respectFocus && inFocus(a, b)) return false;
      return free(dd, a, b);
    }
    var order = reqs.filter(function (r) { return r.fixed; }).concat(reqs.filter(function (r) { return !r.fixed; }));
    order.forEach(function (r) {
      var sp = span(r, s), a = sp[0], b = sp[1], day = r.day;
      if (r.fixed) {
        if (s.autoDecline && inFocus(a, b)) {
          out.declined++; if (r.who === "client") out.clientDeclined++;
          status[r.id] = "declined"; return;
        }
        placed[day].push([a, b, r.id]); status[r.id] = "landed"; out.landed++; return;
      }
      if (fits(day, a, b, s.autoDecline)) { placed[day].push([a, b, r.id]); status[r.id] = "landed"; out.landed++; return; }
      var ln = b - a, spot = null;
      for (var dd = day; dd < ndays && !spot; dd++) {
        for (var t = s.whStart; t + ln <= s.whEnd; t += 5) if (fits(dd, t, t + ln, true)) { spot = [dd, t]; break; }
      }
      if (!spot) {
        var last = s.whEnd;
        placed[day].forEach(function (x) { if (x[1] > last) last = x[1]; });
        spot = [day, last];
      }
      placed[spot[0]].push([spot[1], spot[1] + ln, r.id]);
      status[r.id] = "moved"; out.moved++;
    });
    var c0 = core[0], c1 = core[1], gaps90 = 0, days120 = 0, longest = [], meet = 0, overrun = 0, lost = 0;
    for (d = 0; d < ndays; d++) {
      var iv = placed[d].filter(function (x) { return x[1] > c0 && x[0] < c1; })
        .map(function (x) { return [Math.max(x[0], c0), Math.min(x[1], c1)]; })
        .sort(function (p, q) { return p[0] - q[0] || p[1] - q[1]; });
      var merged = [];
      iv.forEach(function (x) {
        if (merged.length && x[0] <= merged[merged.length - 1][1]) merged[merged.length - 1][1] = Math.max(merged[merged.length - 1][1], x[1]);
        else merged.push([x[0], x[1]]);
      });
      merged.forEach(function (x) { meet += x[1] - x[0]; });
      var t0 = c0, gaps = [];
      merged.forEach(function (x) { gaps.push(x[0] - t0); t0 = x[1]; });
      gaps.push(c1 - t0);
      gaps.forEach(function (g) { if (g >= 90) gaps90++; });
      var lg = Math.max.apply(null, gaps);
      longest.push(lg);
      if (lg >= 120) days120++;
      placed[d].forEach(function (x) { if (x[1] > c1) overrun += x[1] - Math.max(x[0], c1); });
      if (focus !== null) merged.forEach(function (x) { if (overlaps(x[0], x[1], focus[0], focus[1])) lost += Math.min(x[1], focus[1]) - Math.max(x[0], focus[0]); });
    }
    var pl = {};
    for (d = 0; d < ndays; d++) pl[String(d)] = placed[d].map(function (x) { return x.slice(); }).sort(function (p, q) { return p[0] - q[0] || p[1] - q[1] || (p[2] < q[2] ? -1 : p[2] > q[2] ? 1 : 0); });
    out.gaps90 = gaps90; out.days120 = days120; out.longest = longest; out.meetingMin = meet;
    out.overrun = overrun; out.focusLost = lost; out.status = status; out.placed = pl;
    return out;
  }

  function ladder(S) {
    var out = {};
    S.presets.forEach(function (p) {
      out[p.id] = { mail: runMail(S.mails, p.filters), cal: runCal(S.requests, p.cal, S.core, S.days.length) };
    });
    return out;
  }

  var ENGINE = { lex: lex, parse: parse, match: match, toks: toks, labkey: labkey, runMail: runMail, runCal: runCal, ladder: ladder, QueryError: QueryError };
  if (typeof module !== "undefined" && module.exports) { module.exports = ENGINE; return; }
  root.ICS = ENGINE;

  /* ------------------------------ the widget ------------------------------ */
  function h(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function hhmm(m) { var hh = Math.floor(m / 60), mm = m % 60; return (hh < 10 ? "0" : "") + hh + ":" + (mm < 10 ? "0" : "") + mm; }
  function clone(o) { return JSON.parse(JSON.stringify(o)); }

  var BUFFERS = [["none", "None"], ["end5", "Google: end 5 min earlier"], ["start5", "Google: start 5 min later"], ["outlook", "Outlook: end early (5 min, or 10 at an hour+)"]];
  var FOCUS = [["", "No focus block"], ["540-660", "09:00 to 11:00"], ["810-930", "13:30 to 15:30"], ["540-1050", "All day, 09:00 to 17:30"]];
  var HOURS = [];
  (function () { for (var m = 420; m <= 1200; m += 30) HOURS.push(m); })();

  function mount(host) {
    var S = root.ICS_SAMPLE;
    if (!S) { host.textContent = "Bench data did not load."; return null; }
    var state = { rung: host.getAttribute("data-rung") || "five", tab: host.getAttribute("data-tab") || "mail", filters: [], cal: null, mail: null, calr: null };
    host.innerHTML = "";
    var head = h("div", "ics-head");
    head.appendChild(h("h4", null, "The rule tester"));
    head.appendChild(h("p", "ics-rail", "Mail runs a real parser and matcher, in this page, over 180 constructed Corrie & Vane mails. It behaves like Gmail for the operators listed under the filters; Gmail itself may differ on edge cases. The calendar tab is a model of how one constructed week of requests lands, with its rules printed below it."));
    host.appendChild(head);

    var rungRow = h("div", "ics-presets");
    S.presets.forEach(function (p) {
      var b = h("button", "ics-preset" + (p.anti ? " ics-trap" : ""), p.name);
      b.type = "button"; b.setAttribute("data-id", p.id);
      b.addEventListener("click", function () { setRung(p.id); });
      rungRow.appendChild(b);
    });
    host.appendChild(rungRow);
    var note = h("p", "ics-note"); host.appendChild(note);

    var tabs = h("div", "ics-tabs");
    var tM = h("button", "ics-tab", "Mail: filters"), tC = h("button", "ics-tab", "Calendar: defaults");
    tM.type = tC.type = "button";
    tM.addEventListener("click", function () { state.tab = "mail"; show(); });
    tC.addEventListener("click", function () { state.tab = "cal"; show(); });
    tabs.appendChild(tM); tabs.appendChild(tC); host.appendChild(tabs);

    /* --- mail pane --- */
    var mp = h("div", "ics-pane");
    var fl = h("div", "ics-filters"); mp.appendChild(fl);
    var addRow = h("div", "ics-addrow");
    var addB = h("button", "ics-small", "+ Add a filter"); addB.type = "button";
    addB.addEventListener("click", function () { state.filters.push({ q: "", label: "", skip: false, read: false, stop: false }); drawFilters(); runM(); });
    addRow.appendChild(addB); mp.appendChild(addRow);
    var ops = h("details", "ics-ops");
    ops.appendChild(h("summary", null, "The operators this tester understands"));
    ops.appendChild(h("p", null, "from: to: subject: (words in that field) · has:attachment · filename:pdf · older_than:7d and newer_than:2d (d, m = 30 days, y = 365 days) · label:clients (a label an earlier filter already added) · is:unread / is:read · -word (not) · a OR b and {a b} (either) · (a b) grouping, so from:(a b) and from:{a b} work · \"exact phrase\". A plain word matches whole words in the sender, recipients, subject and snippet. OR binds tighter than the space between terms. Every matching filter applies, top to bottom; Stop is Outlook's \"Stop processing more rules\" (Gmail has no such flag)."));
    mp.appendChild(ops);
    var mHead = h("div", "ics-headline"); mp.appendChild(mHead);
    var mList = h("div", "ics-list"); mp.appendChild(mList);
    host.appendChild(mp);

    /* --- calendar pane --- */
    var cp = h("div", "ics-pane");
    var form = h("div", "ics-form"); cp.appendChild(form);
    function sel(labelText, options, key, parseFn) {
      var w = h("label", "ics-field"); w.appendChild(h("span", null, labelText));
      var s = h("select");
      options.forEach(function (o) { var op = h("option", null, o[1]); op.value = o[0]; s.appendChild(op); });
      s.addEventListener("change", function () { parseFn(s.value); runC(); });
      w.appendChild(s); form.appendChild(w); return s;
    }
    var sLen = sel("Default length (meetings you organise)", [["30", "30 min"], ["45", "45 min"], ["60", "60 min"]], "defaultLen", function (v) { state.cal.defaultLen = parseInt(v, 10); });
    var sBuf = sel("Buffer", BUFFERS, "buffer", function (v) { state.cal.buffer = v; });
    var sWs = sel("Working hours start", HOURS.filter(function (m) { return m <= 720; }).map(function (m) { return [String(m), hhmm(m)]; }), "whStart", function (v) { state.cal.whStart = parseInt(v, 10); });
    var sWe = sel("Working hours end", HOURS.filter(function (m) { return m >= 900; }).map(function (m) { return [String(m), hhmm(m)]; }), "whEnd", function (v) { state.cal.whEnd = parseInt(v, 10); });
    var sFo = sel("Focus block, every day", FOCUS, "focus", function (v) { state.cal.focus = v ? v.split("-").map(function (x) { return parseInt(x, 10); }) : null; });
    var adW = h("label", "ics-check"); var cAd = h("input"); cAd.type = "checkbox";
    cAd.addEventListener("change", function () { state.cal.autoDecline = cAd.checked; runC(); });
    adW.appendChild(cAd); adW.appendChild(h("span", null, "Focus block auto-declines new invitations"));
    form.appendChild(adW);
    var cHead = h("div", "ics-headline"); cp.appendChild(cHead);
    var week = h("div", "ics-week"); cp.appendChild(week);
    var cList = h("div", "ics-list"); cp.appendChild(cList);
    cp.appendChild(h("p", "ics-foot", "The model: meetings you organise use your default length and buffer; others keep theirs. Anchored requests (clients, venues, stand-up, all-hands) land first, at their time, unless an auto-declining focus block refuses them. Movable requests follow in arrival order and land where asked if that fits; otherwise they move to the earliest free slot inside working hours and outside focus time, same day first, then later days, and with no room left they run past the end of the day. Measured on the 09:00 to 17:30 core day; focus time counts as free time for your own work."));
    host.appendChild(cp);

    function preset(id) { for (var i = 0; i < S.presets.length; i++) if (S.presets[i].id === id) return S.presets[i]; return S.presets[0]; }

    function drawFilters() {
      fl.innerHTML = "";
      if (!state.filters.length) fl.appendChild(h("p", "ics-empty", "No filters: every mail lands in the inbox, unlabelled."));
      state.filters.forEach(function (f, i) {
        var row = h("div", "ics-frow");
        var top = h("div", "ics-ftop");
        top.appendChild(h("span", "ics-fno", String(i + 1)));
        var q = h("input", "ics-q"); q.type = "text"; q.value = f.q; q.spellcheck = false;
        q.setAttribute("aria-label", "Filter " + (i + 1) + " search query");
        q.addEventListener("change", function () { f.q = q.value; runM(); });
        top.appendChild(q);
        var cnt = h("span", "ics-count"); cnt.setAttribute("data-i", String(i)); top.appendChild(cnt);
        row.appendChild(top);
        var acts = h("div", "ics-acts");
        var ls = h("select", "ics-lab"); ls.setAttribute("aria-label", "Filter " + (i + 1) + " label");
        [""].concat(S.labels).concat(f.label && S.labels.indexOf(f.label) < 0 ? [f.label] : []).forEach(function (l) {
          var op = h("option", null, l ? "Label: " + l : "No label"); op.value = l; if (l === f.label) op.selected = true; ls.appendChild(op);
        });
        ls.addEventListener("change", function () { f.label = ls.value; runM(); });
        acts.appendChild(ls);
        [["skip", "Skip the inbox"], ["read", "Mark as read"], ["stop", "Stop (Outlook)"]].forEach(function (k) {
          var w = h("label", "ics-check"); var c = h("input"); c.type = "checkbox"; c.checked = !!f[k[0]];
          c.addEventListener("change", function () { f[k[0]] = c.checked; runM(); });
          w.appendChild(c); w.appendChild(h("span", null, k[1])); acts.appendChild(w);
        });
        var del = h("button", "ics-small", "Remove"); del.type = "button";
        del.addEventListener("click", function () { state.filters.splice(i, 1); drawFilters(); runM(); });
        acts.appendChild(del);
        row.appendChild(acts);
        var err = h("p", "ics-err"); err.setAttribute("data-i", String(i)); row.appendChild(err);
        fl.appendChild(row);
      });
    }

    function pill(cls, num, text) { var s = h("span", "ics-pill " + cls); s.appendChild(h("b", null, String(num))); s.appendChild(document.createTextNode(" " + text)); return s; }
    function mailById(id) { for (var i = 0; i < S.mails.length; i++) if (S.mails[i].id === id) return S.mails[i]; return null; }

    function runM() {
      var r = runMail(S.mails, state.filters);
      state.mail = r;
      Array.prototype.forEach.call(fl.querySelectorAll(".ics-count"), function (c) { var i = +c.getAttribute("data-i"); c.textContent = r.perFilter[i] + (r.perFilter[i] === 1 ? " match" : " matches"); });
      Array.prototype.forEach.call(fl.querySelectorAll(".ics-err"), function (c) {
        var i = +c.getAttribute("data-i"), msg = "";
        try { if (state.filters[i].q.trim()) parse(state.filters[i].q); else msg = "Empty query: this filter matches nothing."; } catch (e) { msg = "Not understood: " + e.message + ". This filter matches nothing."; }
        c.textContent = msg;
      });
      mHead.innerHTML = "";
      var big = h("div", "ics-big" + (r.hidden ? " is-bad" : ""));
      big.appendChild(h("b", null, String(r.hidden)));
      big.appendChild(h("span", null, r.hidden === 1 ? " important mail hidden from the inbox" : " important mails hidden from the inbox"));
      mHead.appendChild(big);
      var pills = h("div", "ics-pills");
      pills.appendChild(pill("", r.sorted + " of " + S.mails.length, "sorted to the right label (" + (r.sortedPct10 / 10).toFixed(1) + "%)"));
      pills.appendChild(pill(r.conflicts ? "is-warn" : "", r.conflicts, "with two or more labels"));
      pills.appendChild(pill("", r.missed, "missed their label"));
      pills.appendChild(pill("", r.inbox, "left in the inbox"));
      mHead.appendChild(pills);
      mList.innerHTML = "";
      function block(title, ids, cls) {
        if (!ids.length) return;
        var d = h("div", "ics-block " + cls);
        d.appendChild(h("span", "ics-clabel", title + " (" + ids.length + ")"));
        var ul = h("ul");
        ids.slice(0, 8).forEach(function (id) {
          var m = mailById(id), det = r.detail[id];
          var li = h("li");
          li.appendChild(h("b", null, m.name + ": "));
          li.appendChild(document.createTextNode(m.subject + " · wanted " + m.want + " · got " + (det.labels.length ? det.labels.join(" + ") : "no label") + (det.inbox ? "" : ", out of the inbox")));
          ul.appendChild(li);
        });
        d.appendChild(ul);
        if (ids.length > 8) d.appendChild(h("p", "ics-more", "and " + (ids.length - 8) + " more"));
        mList.appendChild(d);
      }
      block("Important mail hidden", r.hiddenIds, "is-bad");
      block("Caught by two labels", r.conflictIds, "is-warn");
      block("Missed its label", r.missedIds, "");
      host.setAttribute("data-hidden", String(r.hidden));
      host.setAttribute("data-sorted", String(r.sorted));
    }

    function runC() {
      var r = runCal(S.requests, state.cal, S.core, S.days.length);
      state.calr = r;
      cHead.innerHTML = "";
      var big = h("div", "ics-big" + (r.clientDeclined ? " is-bad" : ""));
      big.appendChild(h("b", null, r.days120 + " of " + S.days.length));
      big.appendChild(h("span", null, " days with a free block of 2 hours or more"));
      cHead.appendChild(big);
      var pills = h("div", "ics-pills");
      pills.appendChild(pill("", r.gaps90, "free blocks of 90+ min"));
      pills.appendChild(pill(r.clientDeclined ? "is-bad" : "", r.declined, "declined (" + r.clientDeclined + " client)"));
      pills.appendChild(pill("", r.moved, "moved"));
      pills.appendChild(pill(r.overrun ? "is-warn" : "", r.overrun, "min after 17:30"));
      if (state.cal.focus) pills.appendChild(pill(r.focusLost ? "is-warn" : "", r.focusLost, "focus min lost to meetings"));
      cHead.appendChild(pills);
      drawWeek(r);
      cList.innerHTML = "";
      var moved = [], declined = [];
      S.requests.forEach(function (q) { if (r.status[q.id] === "moved") moved.push(q); if (r.status[q.id] === "declined") declined.push(q); });
      [["Declined by auto-decline", declined, "is-bad"], ["Moved to another slot", moved, ""]].forEach(function (g) {
        if (!g[1].length) return;
        var d = h("div", "ics-block " + g[2]);
        d.appendChild(h("span", "ics-clabel", g[0] + " (" + g[1].length + ")"));
        var ul = h("ul");
        g[1].forEach(function (q) { ul.appendChild(h("li", null, S.days[q.day] + " " + hhmm(q.start) + " · " + q.title + (q.who === "client" ? " (client)" : ""))); });
        d.appendChild(ul); cList.appendChild(d);
      });
      host.setAttribute("data-days120", String(r.days120));
    }

    function drawWeek(r) {
      week.innerHTML = "";
      var t0 = 480, t1 = 1170, H = 276;
      var ruler = h("div", "ics-ruler");
      for (var m = t0; m <= t1; m += 120) { var tk = h("span", "ics-tick", hhmm(m)); tk.style.top = ((m - t0) / (t1 - t0) * H) + "px"; ruler.appendChild(tk); }
      week.appendChild(ruler);
      S.days.forEach(function (dn, d) {
        var col = h("div", "ics-day");
        var dnm = h("span", "ics-dname"); dnm.appendChild(h("b", null, dn)); dnm.appendChild(h("span", null, r.longest[d] + " min")); col.appendChild(dnm);
        var lane = h("div", "ics-lane"); lane.style.height = H + "px";
        var core = h("div", "ics-core"); core.style.top = ((S.core[0] - t0) / (t1 - t0) * H) + "px"; core.style.height = ((S.core[1] - S.core[0]) / (t1 - t0) * H) + "px"; lane.appendChild(core);
        if (state.cal.focus) { var fb = h("div", "ics-focus"); fb.style.top = ((state.cal.focus[0] - t0) / (t1 - t0) * H) + "px"; fb.style.height = ((state.cal.focus[1] - state.cal.focus[0]) / (t1 - t0) * H) + "px"; lane.appendChild(fb); }
        r.placed[String(d)].forEach(function (x) {
          var q = null; S.requests.forEach(function (y) { if (y.id === x[2]) q = y; });
          var b = h("div", "ics-mtg" + (q.who === "client" ? " is-client" : "") + (r.status[q.id] === "moved" ? " is-moved" : ""));
          b.style.top = ((Math.max(x[0], t0) - t0) / (t1 - t0) * H) + "px";
          b.style.height = Math.max(3, (Math.min(x[1], t1) - Math.max(x[0], t0)) / (t1 - t0) * H - 1) + "px";
          b.title = hhmm(x[0]) + " to " + hhmm(x[1]) + " · " + q.title;
          lane.appendChild(b);
        });
        col.appendChild(lane); week.appendChild(col);
      });
      var key = h("p", "ics-key");
      [["ics-k-none", "minutes under each day = its longest free gap"], ["ics-k-mtg", "meeting"], ["ics-k-client", "client meeting"], ["ics-k-moved", "moved"], ["ics-k-focus", "focus block"], ["ics-k-core", "core day 09:00 to 17:30"]].forEach(function (k) {
        var s = h("span", "ics-kitem"); s.appendChild(h("i", k[0])); s.appendChild(document.createTextNode(k[1])); key.appendChild(s);
      });
      week.appendChild(key);
    }

    function syncForm() {
      sLen.value = String(state.cal.defaultLen); sBuf.value = state.cal.buffer;
      sWs.value = String(state.cal.whStart); sWe.value = String(state.cal.whEnd);
      sFo.value = state.cal.focus ? state.cal.focus.join("-") : ""; cAd.checked = !!state.cal.autoDecline;
    }

    function show() {
      tM.classList.toggle("is-on", state.tab === "mail"); tC.classList.toggle("is-on", state.tab === "cal");
      mp.style.display = state.tab === "mail" ? "" : "none"; cp.style.display = state.tab === "cal" ? "" : "none";
    }

    function setRung(id) {
      var p = preset(id);
      state.rung = p.id; state.filters = clone(p.filters); state.cal = clone(p.cal);
      Array.prototype.forEach.call(rungRow.querySelectorAll(".ics-preset"), function (b) { b.classList.toggle("is-on", b.getAttribute("data-id") === p.id); });
      note.textContent = p.note || "";
      drawFilters(); syncForm(); runM(); runC(); show();
      return { mail: state.mail, cal: state.calr };
    }

    setRung(state.rung);
    return {
      setRung: setRung,
      tab: function (t) { state.tab = t; show(); },
      setFilters: function (f) { state.filters = clone(f); drawFilters(); runM(); return state.mail; },
      setCal: function (c) { state.cal = clone(c); syncForm(); runC(); return state.calr; },
      state: function () { return { rung: state.rung, mail: state.mail, cal: state.calr }; }
    };
  }

  function init() {
    var hosts = document.querySelectorAll(".ics-bench");
    var api = null;
    Array.prototype.forEach.call(hosts, function (el) { var a = mount(el); if (!api) api = a; });
    root.ICS_BENCH = api;
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})(this);
