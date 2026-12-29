"""Build site/data.js: the aggregated figures behind the web page.

Reads data/clean/ only. Per month: England totals (NHS providers), and for every trust that
submitted data in the latest month its total, over-52-week and within-18-week counts.
For the latest month it also keeps each trust's specialties, most over-52-week waits first.
Trusts with no data in the latest month are listed by name with their last month of data.
"""
import csv, collections, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
HOME = "RK5"  # Sherwood Forest Hospitals
KEYS = {"0-18 weeks": "w18", "52+ weeks": "o52"}


def short_specialty(name):
    """'General Surgery Service' -> 'General Surgery'; 'Other - Medical Services' -> 'Other medical'."""
    if name.startswith("Other - "):
        rest = name[len("Other - "):].removesuffix(" Services")
        return "Other" if rest == "Other" else "Other " + rest.lower()
    return name.removesuffix(" Service")


def read(name):
    return list(csv.DictReader(open(CLEAN / f"{name}.csv", encoding="utf-8-sig")))


providers = {r["provider_code"]: r["provider_name"] for r in read("dim_provider")}
specialties = {r["specialty_code"]: short_specialty(r["specialty_name"]) for r in read("dim_specialty")}

by_trust = collections.defaultdict(lambda: collections.defaultdict(int))  # (prov, month) -> key -> n
by_spec = collections.defaultdict(lambda: collections.defaultdict(int))   # (prov, spec, month) -> key -> n
months = set()
for r in read("fact_rtt"):
    m, p, s, n = r["month"], r["provider_code"], r["specialty_code"], int(r["pathways"])
    months.add(m)
    for d in (by_trust[(p, m)], by_spec[(p, s, m)]):
        d["tot"] += n
        if r["band"] in KEYS:
            d[KEYS[r["band"]]] += n

months = sorted(months)
latest = months[-1]
england = {k: [sum(v[k] for (p, m), v in by_trust.items() if m == mo) for mo in months] for k in ("tot", "o52", "w18")}

trusts = {}
current = sorted((p for (p, m) in by_trust if m == latest), key=lambda c: providers[c])
for p in current:
    t = {"name": providers[p]}
    for k in ("tot", "o52", "w18"):
        t[k] = [by_trust[(p, mo)][k] if (p, mo) in by_trust else None for mo in months]
    spec = [(specialties[s], v["tot"], v["o52"]) for (pp, s, m), v in sorted(by_spec.items()) if pp == p and m == latest]
    t["spec"] = [list(x) for x in sorted(spec, key=lambda x: -x[2])]  # stable: ties stay in specialty-code order
    trusts[p] = t

nodata = sorted([providers[p], max(m for q, m in by_trust if q == p)] for p in {q for q, _ in by_trust} - set(current))

data = {"nhs": {"months": months, "england": england, "trusts": trusts, "nodata": nodata, "home": HOME}}
out = ROOT / "site" / "data.js"
out.write_text("window.DATA=" + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n")
print(out, f"{out.stat().st_size / 1e3:.0f} KB", f"{len(trusts)} trusts", f"{len(months)} months")
