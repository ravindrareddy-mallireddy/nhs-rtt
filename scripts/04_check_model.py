"""Static checks on the TMDL model (no Power BI engine needed).

Verifies: file-level tab indentation, columns declared in each table match the CSV headers,
relationships point at declared columns, DAX measures only reference declared measures/columns/tables.
This does NOT prove the model loads in Power BI; open it in Desktop or Fabric to confirm.
"""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEF = ROOT / "powerbi" / "NHS_RTT.SemanticModel" / "definition"
CLEAN = ROOT / "data" / "clean"
errors = []
tables = {}  # name -> {"cols": set, "measures": set}

for f in sorted((DEF / "tables").glob("*.tmdl")):
    txt = f.read_text()
    for n, line in enumerate(txt.split("\n"), 1):
        if line.startswith(" "):
            errors.append(f"{f.name}:{n} indented with spaces")
    name = re.search(r"^table (\S+)", txt, re.M).group(1)
    cols = set(m.strip("'") for m in re.findall(r"^\tcolumn (\S.*?)$", txt, re.M))
    measures = set(re.findall(r"^\tmeasure '([^']+)'", txt, re.M))
    tables[name] = {"cols": cols, "measures": measures, "txt": txt}

for name in ("fact_rtt", "dim_provider", "dim_specialty", "dim_band"):
    header = next(csv.reader(open(CLEAN / f"{name}.csv")))
    if set(header) != tables[name]["cols"]:
        errors.append(f"{name}: model columns {sorted(tables[name]['cols'])} != csv {header}")

rel = (DEF / "relationships.tmdl").read_text()
for t, c in re.findall(r"(?:fromColumn|toColumn): (\w+)\.(\w+)", rel):
    if c not in tables.get(t, {}).get("cols", set()):
        errors.append(f"relationship references missing {t}.{c}")

all_measures = {m for t in tables.values() for m in t["measures"]}
for name, t in tables.items():
    for m in re.finditer(r"^\tmeasure '([^']+)' = (.*)$", t["txt"], re.M):
        expr = m.group(2)
        for ref in re.findall(r"(?<![\w'\]])\[([^\]]+)\]", expr):
            if ref not in all_measures:
                errors.append(f"measure '{m.group(1)}' references unknown measure [{ref}]")
        for tb, col in re.findall(r"(\w+)\[([^\]]+)\]", expr):
            if tb in tables and col not in tables[tb]["cols"]:
                errors.append(f"measure '{m.group(1)}' references missing column {tb}[{col}]")

print(f"tables: {sorted(tables)}")
print(f"measures: {len(all_measures)}")
print("OK" if not errors else "\n".join(errors))
sys.exit(1 if errors else 0)
