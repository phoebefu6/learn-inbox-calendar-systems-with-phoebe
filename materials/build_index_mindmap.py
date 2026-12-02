"""Write window.MINDMAP_DATA into index.html with json.dumps (never string interpolation).
Run from the repo root: python3 materials/build_index_mindmap.py"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = [
    ("A week you\ncan see", "01-a-week-you-can-see.html", "#34D399",
     ["The settings layer", "Shape of free time", "The six-row audit"]),
    ("Labels that fit\nhow you look", "02-labels-that-fit-how-you-look.html", "#34D399",
     ["Labels vs folders", "Filing or searching", "A six-label scheme"]),
    ("Filters\nand rules", "03-filters-and-rules.html", "#FBBF24",
     ["Search operators", "Order and stop rules", "Skip the inbox risk"]),
    ("The rule\ntester", "04-the-rule-tester.html", "#FB923C",
     ["Important mail hidden", "Label before you skip", "Break it on purpose"]),
    ("Calendar\ndefaults", "05-calendar-defaults.html", "#FB923C",
     ["Duration and buffer", "Working hours warn", "Focus time declines"]),
    ("Shortcuts, links,\nweekly reset", "06-shortcuts-links-and-a-weekly-reset.html", "#F87171",
     ["Eight keys first", "Scheduling link manners", "The Friday reset"]),
]
for _, _, _, cs in S:
    assert all(len(x) <= 24 for x in cs), cs
data = {"title": "Inbox &\nCalendar Systems", "centerColor": "#061F2B", "sessions": [
    {"label": l, "href": "courses/" + h, "color": c,
     "concepts": [{"label": x, "href": "courses/" + h} for x in cs]} for l, h, c, cs in S]}
p = ROOT / "index.html"
s = p.read_text()
block = "<script>\nwindow.MINDMAP_DATA = " + json.dumps(data, indent=1, ensure_ascii=False) + ";\n</script>"
s2 = re.sub(r"<script>\nwindow\.MINDMAP_DATA = .*?;\n</script>", lambda m: block, s, flags=re.S)
assert block in s2
p.write_text(s2)
print("mindmap nodes:", 1 + len(S) + sum(len(x[3]) for x in S))
