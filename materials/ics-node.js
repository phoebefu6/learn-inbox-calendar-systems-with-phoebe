// Node twin of materials/ics_reference.py: runs the browser engine (assets/ics-live.js) headless.
//   node materials/ics-node.js ladder > node.json    every preset, mail + calendar
//   node materials/ics-node.js test                  the shared operator unit tests (ics_rule_tests.json)
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..");
const ICS = require(path.join(ROOT, "assets/ics-live.js"));
const txt = fs.readFileSync(path.join(ROOT, "assets/ics-sample.js"), "utf8");
const S = JSON.parse(txt.slice(txt.indexOf("window.ICS_SAMPLE = ") + 20, txt.lastIndexOf(";")));
const cmd = process.argv[2] || "ladder";
if (cmd === "ladder") {
  process.stdout.write(JSON.stringify(ICS.ladder(S), null, 1));
} else {
  const cases = JSON.parse(fs.readFileSync(path.join(__dirname, "ics_rule_tests.json"), "utf8"));
  const base = { name: "", from: "", to: ["ops@corrievane.example"], subject: "", snippet: "", att: [], age: 0, unread: true };
  let fails = 0;
  for (const c of cases) {
    const m = Object.assign({}, base, c.mail || {});
    const st = { labels: c.labels || [], unread: m.unread };
    let got;
    try { got = ICS.match(ICS.parse(c.q), m, st); } catch (e) { if (!(e instanceof ICS.QueryError)) throw e; got = "error"; }
    if (got !== c.expect) { fails++; console.log("FAIL", c.q, "expected", c.expect, "got", got); }
  }
  console.log(`${cases.length - fails}/${cases.length} cases pass in node`);
  process.exit(fails ? 1 : 0);
}
