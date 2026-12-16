"""Clean the monthly RTT extracts into a tidy fact table plus lookups.

Rules (also documented in docs/data_notes.md):
- Keep Part_2 'Incomplete Pathways' only: this is the waiting list.
- Keep NHS providers only: 3-character org codes starting with 'R'. Independent-sector
  providers (5-character codes such as NT30A) are dropped so the England benchmark is fair.
- Sum across commissioners: the fact is at provider x specialty x month x band.
- Drop the 'Total' specialty row (C_999) from the fact; use it to verify instead.
- Bands: 0-18 weeks, 18-52 weeks, 52+ weeks. Unknown-clock-start patients are excluded.
"""
import csv, glob, io, pathlib, re, sys, zipfile, collections, datetime as dt

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "clean"
OUT.mkdir(parents=True, exist_ok=True)
TOTAL_SPECIALTY = "C_999"
BANDS = ["0-18 weeks", "18-52 weeks", "52+ weeks"]


def band_of(col):
    """Map a weeks column header to a band, or None if it is not a weeks column."""
    m = re.fullmatch(r"Gt (\d+) To (\d+) Weeks SUM 1", col)
    if m:
        lo = int(m.group(1))
        return BANDS[0] if lo < 18 else BANDS[1] if lo < 52 else BANDS[2]
    if col == "Gt 104 Weeks SUM 1":
        return BANDS[2]
    return None


def is_nhs(code):
    return len(code) == 3 and code[0] == "R"


SMALL_WORDS = {"And": "and", "Of": "of", "For": "for", "Upon": "upon", "Nhs": "NHS"}


def tidy_name(raw):
    """Title-case an upper-case org name, keeping 'NHS', small words and apostrophes right."""
    words = re.sub(r"'S\b", "'s", raw.title()).split(" ")
    return " ".join(w if i == 0 and w != "Nhs" else SMALL_WORDS.get(w, w) for i, w in enumerate(words))


def main():
    fact = collections.defaultdict(int)       # (month, prov, spec, band) -> pathways
    check_total = collections.defaultdict(int)  # (month, prov) -> 'Total' column on C_999 row
    prov_names, spec_names = {}, {}
    mismatches, unknown_clock = [], collections.defaultdict(int)
    zips = sorted(glob.glob(str(RAW / "rtt_*.zip")))
    if len(zips) != 24:
        sys.exit(f"expected 24 zips, found {len(zips)}")
    for z in zips:
        month = pathlib.Path(z).stem.split("_")[1] + "-01"
        zf = zipfile.ZipFile(z)
        rd = csv.reader(io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding="utf-8-sig"))
        h = next(rd)
        ix = {c: i for i, c in enumerate(h)}
        band_cols = [(i, band_of(c)) for i, c in enumerate(h) if band_of(c)]
        assert len(band_cols) == 105, len(band_cols)
        i_part, i_prov, i_pname = ix["RTT Part Type"], ix["Provider Org Code"], ix["Provider Org Name"]
        i_spec, i_sname = ix["Treatment Function Code"], ix["Treatment Function Name"]
        i_tot, i_unk = ix["Total All"], ix["Patients with unknown clock start date"]
        for row in rd:
            if row[i_part] != "Part_2" or not is_nhs(row[i_prov]):
                continue
            prov, spec = row[i_prov], row[i_spec]
            prov_names[prov] = tidy_name(row[i_pname])
            spec_names[spec] = row[i_sname]
            nums = lambda v: int(float(v)) if v.strip() else 0
            if spec == TOTAL_SPECIALTY:
                check_total[(month, prov)] += nums(row[i_tot])
                continue
            unk = nums(row[i_unk]) if row[i_unk].strip() else 0
            unknown_clock[month] += unk
            for i, b in band_cols:
                if row[i].strip():
                    fact[(month, prov, spec, b)] += nums(row[i])
        print(month, "ok", file=sys.stderr)

    # Verify: specialty rows sum to the provider's C_999 total, month by month.
    sums = collections.defaultdict(int)
    for (m, p, s, b), v in fact.items():
        sums[(m, p)] += v
    for k, t in check_total.items():
        if sums.get(k, 0) != t:
            mismatches.append((k, sums.get(k, 0), t))

    with open(OUT / "fact_rtt.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "provider_code", "specialty_code", "band", "pathways"])
        for (m, p, s, b), v in sorted(fact.items()):
            w.writerow([m, p, s, b, v])
    with open(OUT / "dim_provider.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["provider_code", "provider_name"])
        w.writerows(sorted(prov_names.items()))
    with open(OUT / "dim_specialty.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["specialty_code", "specialty_name"])
        w.writerows(sorted((c, n) for c, n in spec_names.items() if c != TOTAL_SPECIALTY))
    with open(OUT / "dim_band.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["band", "sort"])
        w.writerows((b, i) for i, b in enumerate(BANDS, 1))

    print(f"fact rows: {len(fact):,}  providers: {len(prov_names)}  specialties: {len(spec_names) - 1}")
    print(f"provider-months checked against C_999 total: {len(check_total):,}  mismatches: {len(mismatches)}")
    for k, a, b in mismatches[:10]:
        print("  MISMATCH", k, "sum", a, "vs total", b)
    first, last = "2024-11-01", "2026-10-01"
    for m, label in ((first, "first"), (last, "last")):
        eng = sum(v for (mm, p, s, b), v in fact.items() if mm == m)
        rk5 = sum(v for (mm, p, s, b), v in fact.items() if mm == m and p == "RK5")
        print(f"{label} month {m}: England (NHS providers) {eng:,}  RK5 {rk5:,}")
    print("unknown-clock patients, last month:", unknown_clock[last])


if __name__ == "__main__":
    main()
