"""Read a JaCoCo XML file from the opt-in Android unit-coverage lane."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

report = Path(sys.argv[1])
if not report.is_file() or report.stat().st_size > 4_000_000:
    raise SystemExit("A bounded JaCoCo XML receipt is required.")
root = ET.parse(report).getroot()
if root.tag != "report":
    raise SystemExit("Not a JaCoCo report.")
packages = root.findall("./package[@name='com/intrepion/katahelloworld']")
files = [f for p in packages for f in p.findall("sourcefile")]
owned = [f for f in files if f.attrib.get("name") == "MainActivity.kt"]
if len(owned) != 1:
    raise SystemExit("MainActivity.kt missing or duplicated in coverage evidence.")
line_rows = owned[0].findall("line")
if not line_rows or len({l.attrib['nr'] for l in line_rows}) != len(line_rows):
    raise SystemExit("Missing or ambiguous authored line mapping.")
source = Path("android/app/src/main/java/com/intrepion/katahelloworld/MainActivity.kt")
source_lines = source.read_text().splitlines()
line_hits = line_misses = branch_hits = branch_misses = 0
for row in line_rows:
    nr, mi, ci, mb, cb = (int(row.attrib[k]) for k in ("nr", "mi", "ci", "mb", "cb"))
    if not 1 <= nr <= len(source_lines) or not source_lines[nr - 1].strip():
        raise SystemExit("Coverage maps outside an authored source line.")
    if min(mi, ci, mb, cb) < 0 or not mi + ci:
        raise SystemExit("Invalid JaCoCo line row.")
    line_hits += bool(ci)
    line_misses += not ci
    branch_hits += cb
    branch_misses += mb
if line_hits == 0:
    raise SystemExit("No authored activity lines were hit; check that the JaCoCo agent recorded the Robolectric app class.")
out = {"scope": [source.as_posix()]}
expected = {"LINE": (line_misses, line_hits), "BRANCH": (branch_misses, branch_hits)}
for kind in ("LINE", "BRANCH"):
    counters = owned[0].findall(f"counter[@type='{kind}']")
    if len(counters) > 1 or (kind == "LINE" and not counters):
        raise SystemExit(f"Invalid {kind} counter.")
    misses, hits = ([int(counters[0].get(k)) for k in ("missed", "covered")]
                     if counters else (0, 0))
    if misses < 0 or hits < 0 or (kind == "LINE" and (misses + hits == 0)):
        raise SystemExit(f"Invalid authored {kind} denominator.")
    if (misses, hits) != expected[kind]:
        raise SystemExit(f"Inconsistent authored {kind} counters.")
    out[kind.lower()] = {"covered": hits, "total": misses+hits,
                         "percent": 100*hits/(misses+hits) if misses+hits else None}
print(json.dumps(out, indent=2))
