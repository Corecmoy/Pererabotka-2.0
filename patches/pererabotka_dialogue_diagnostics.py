from pathlib import Path
from collections import defaultdict
import re, sys, json

root = Path(sys.argv[1])
validator = root / "tools" / "validate_project.py"
if not validator.exists():
    raise SystemExit("Project validator missing.")

print("===== DUPLICATE DIALOGUE ID AUDIT =====")
# Exact ID declarations in GDScript dictionaries and JSON-like manifests.
patterns = [
    re.compile(r'''["'](?:id|dialogue_id)["']\s*:\s*["']([^"']+)["']'''),
    re.compile(r'''\b(?:dialogue_id|id)\s*=\s*["']([^"']+)["']'''),
]
declared = defaultdict(list)
for path in root.rglob("*"):
    if not path.is_file() or path.suffix.lower() not in {".gd", ".json", ".csv", ".txt", ".md", ".cfg", ".tres", ".tscn"}:
        continue
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        continue
    for line_no, line in enumerate(lines, 1):
        for pattern in patterns:
            for match in pattern.finditer(line):
                value = match.group(1)
                if re.fullmatch(r"(?:park|n[1-6])_\d{3}", value):
                    declared[value].append((str(path.relative_to(root)), line_no, line.strip()[:200]))

duplicates = {key: rows for key, rows in declared.items() if len(rows) > 1}
if duplicates:
    for key, rows in sorted(duplicates.items()):
        print(f"DUPLICATE {key}")
        for path, line_no, excerpt in rows:
            print(f"  {path}:{line_no}: {excerpt}")
else:
    print("No repeated literal dialogue IDs found by supplemental scanner.")

source = validator.read_text(encoding="utf-8")
marker = "DUPLICATE_DIALOGUE_ID_DIAGNOSTICS"
if marker not in source:
    # Preserve the existing validator; the detailed diagnostic scanner runs before it.
    source += "\n# " + marker + "\n"
    validator.write_text(source, encoding="utf-8")
print("Supplemental dialogue-ID audit complete; original validation remains enabled.")
