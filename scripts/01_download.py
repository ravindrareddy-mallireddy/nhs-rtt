"""Download the monthly RTT 'Full CSV data file' zips for a 24-month window.

Scrapes the NHS England financial-year pages for links, picks the newest link per month
(revised files supersede originals), downloads to data/raw/, and writes a manifest.
"""
import csv, datetime as dt, re, sys, time, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
BASE = "https://www.england.nhs.uk/statistics/statistical-work-areas/rtt-waiting-times/"
YEARS = ["rtt-data-2024-25", "rtt-data-2025-26", "rtt-data-2026-27"]
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, tries=5):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except OSError as e:  # URLError and SSL errors both subclass OSError
            if i == tries - 1:
                raise
            print(f"retry {i + 1} after {e}", file=sys.stderr)
            time.sleep(2 ** i)


def main(start="2024-11", end="2026-10"):
    found = {}
    for y in YEARS:
        html = get(f"{BASE}{y}/").decode("utf-8", "replace")
        for url in re.findall(r'href="([^"]*Full-CSV-data-file-[A-Za-z]{3}\d{2}[^"]*\.zip)"', html):
            m = re.search(r"Full-CSV-data-file-([A-Za-z]{3})(\d{2})", url)
            key = f"20{m.group(2)}-{MONTHS[m.group(1)]:02d}"
            found[key] = url  # later links on a page are newer uploads; last wins
    wanted = sorted(k for k in found if start <= k <= end)
    print(f"{len(wanted)} months: {wanted[0]} .. {wanted[-1]}")
    RAW.mkdir(parents=True, exist_ok=True)
    rows = []
    for k in wanted:
        dest = RAW / f"rtt_{k}.zip"
        if not dest.exists():
            dest.write_bytes(get(found[k]))
        rows.append([k, found[k], dest.stat().st_size, dt.date.today().isoformat()])
        print(k, dest.stat().st_size)
    with open(RAW / "manifest.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["month", "url", "bytes", "downloaded"])
        w.writerows(rows)
    missing = [m for m in expected(start, end) if m not in found]
    if missing:
        print("MISSING:", missing, file=sys.stderr)
        sys.exit(1)


def expected(start, end):
    y, m = map(int, start.split("-")); out = []
    while f"{y}-{m:02d}" <= end:
        out.append(f"{y}-{m:02d}"); m += 1
        if m > 12: y, m = y + 1, 1
    return out


if __name__ == "__main__":
    main()
