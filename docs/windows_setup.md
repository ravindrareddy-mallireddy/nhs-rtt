# Windows setup: build the report in Power BI Desktop

Power BI Desktop is free and runs only on Windows. A free Power BI licence is enough to build and save the report locally. Publishing online needs a Pro licence.

## 1. Get the project onto the Windows laptop
```powershell
git clone https://github.com/<your-account>/nhs-rtt.git
cd nhs-rtt
```
The cleaned data is not in git. Either:
- **Copy it across:** zip `data/clean/` on the Mac (about 6 MB) and unzip it into `nhs-rtt\data\clean\` on the laptop. This is the simplest.
- **Or rebuild it:** install Python 3, then run `python scripts\01_download.py` followed by `python scripts\02_clean.py` (about 90 MB of downloads).

You should end up with `fact_rtt.csv`, `dim_provider.csv`, `dim_specialty.csv`, `dim_band.csv` in `data\clean\`.

## 2. Load the data
1. Open Power BI Desktop. **Home → Get data → Text/CSV**.
2. Load the four CSV files. In the preview, check the types: `month` should be Date, `pathways` Whole number.
3. Click **Load**.

## 3. Date table
**Modeling → New table**, then paste:
```dax
dim_date =
ADDCOLUMNS(
    CALENDAR(DATE(2024, 11, 1), DATE(2026, 10, 31)),
    "Year", YEAR([Date]),
    "Month Number", MONTH([Date]),
    "Month Name", FORMAT([Date], "mmm"),
    "Month Label", FORMAT([Date], "mmm yyyy"),
    "Month Index", YEAR([Date]) * 12 + MONTH([Date])
)
```
Then:
- Select `dim_date`, **Table tools → Mark as date table**, and choose the `Date` column.
- Select the `Month Label` column, **Column tools → Sort by column → Month Index**.
- Select `Month Name`, sort by `Month Number`.
- Select `dim_band[band]`, sort by `sort`.

## 4. Relationships
Open **Model view** and create these, all many-to-one from the fact, single direction:

| From (many) | To (one) |
|---|---|
| `fact_rtt[month]` | `dim_date[Date]` |
| `fact_rtt[provider_code]` | `dim_provider[provider_code]` |
| `fact_rtt[specialty_code]` | `dim_specialty[specialty_code]` |
| `fact_rtt[band]` | `dim_band[band]` |

Turn off **File → Options → Current file → Data load → Time intelligence → Auto date/time**, so Desktop doesn't add hidden date tables.

## 5. Measures
Paste each measure from `docs/dax_measures.md`, in order. Put them in a table of their own if you like (Home → Enter data, name it `_Measures`, then hide the dummy column).

## 6. Check the numbers
Make a table visual with `dim_date[Month Label]` plus `Total Waiting`, `Waiting Over 52w`, `Share Over 52w`, and filter `dim_provider[provider_name]` to Sherwood Forest. Compare with `docs/expected_values.md`. Do the same with no provider filter for England.

Expected, as a quick check: Sherwood Forest, Oct 2026 = **32,724** waiting, **522** over 52 weeks (**1.6%**). If these don't match, stop and tell me what you see before building pages.

## 7. Report pages (suggested)
1. **Backlog:** cards for `Total Waiting Latest`, `Share Over 52w Latest`, `Total Waiting YoY %`; stacked bar of waiting by `dim_band[band]`.
2. **Trend:** line chart over `Month Label`, with `Share Over 52w` and `England Share Over 52w`.
3. **Specialty drill-down:** table by `dim_specialty[specialty_name]` with `Total Waiting`, `Share Over 52w`, `Specialty Share of Over 52w`, and a drill-through page to the bands.

Set a page-level filter on `dim_provider[provider_name]` to Sherwood Forest so the England measures act as the benchmark. Use one colour palette and font across pages.

## 8. Save and share
- Save as `powerbi\NHS_RTT.pbix` and commit it only if it is small and has no private data (this data is public).
- Export to PDF (**File → Export → PDF**) and take screenshots for the README.
- Publishing online needs a Pro licence, which your college may be able to assign.

## Optional: AI validation with the Modeling MCP
Not needed to finish the project. If you want it, Microsoft's local server runs on Windows only. The package wrapper is configured in your MCP client as:
```json
{ "mcpServers": { "powerbi-authoring-local": { "type": "local", "command": "npx", "args": ["-y", "@microsoft/powerbi-modeling-mcp", "--start"] } } }
```
It needs Node.js 18+, and you must accept Microsoft's licence terms yourself (the README explains how). It edits the model only, not report visuals.
