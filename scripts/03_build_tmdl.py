import pathlib, re, json
SM = pathlib.Path("powerbi/NHS_RTT.SemanticModel")

def tabs(text):
    """TMDL needs tab indentation: turn each leading group of 4 spaces into a tab."""
    out = []
    for line in text.strip("\n").split("\n"):
        n = len(line) - len(line.lstrip(" "))
        out.append("\t" * (n // 4) + line[n - n % 4:] if n % 4 else "\t" * (n // 4) + line.lstrip(" "))
    return "\n".join(out) + "\n"

def write(rel, text):
    p = SM / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(tabs(text))

(SM / "definition.pbism").parent.mkdir(parents=True, exist_ok=True)
(SM / "definition.pbism").write_text(json.dumps({"version": "4.0", "settings": {}}, indent=2) + "\n")

write("definition/database.tmdl", """
database NHS_RTT
    compatibilityLevel: 1600
""")

write("definition/model.tmdl", """
model Model
    culture: en-GB
    defaultPowerBIDataSourceVersion: powerBI_V3
    sourceQueryCulture: en-GB
    discourageImplicitMeasures

ref table fact_rtt
ref table dim_provider
ref table dim_specialty
ref table dim_band
ref table dim_date
ref table _Measures

ref expression DataFolder
""")

write("definition/expressions.tmdl", r"""
expression DataFolder = "C:\path\to\nhs-rtt\data\clean\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
""")

write("definition/relationships.tmdl", """
relationship fact_rtt_month_to_dim_date
    fromColumn: fact_rtt.month
    toColumn: dim_date.Date

relationship fact_rtt_provider_to_dim_provider
    fromColumn: fact_rtt.provider_code
    toColumn: dim_provider.provider_code

relationship fact_rtt_specialty_to_dim_specialty
    fromColumn: fact_rtt.specialty_code
    toColumn: dim_specialty.specialty_code

relationship fact_rtt_band_to_dim_band
    fromColumn: fact_rtt.band
    toColumn: dim_band.band
""")

def csv_partition(name, file, types):
    cols = ", ".join('{"%s", %s}' % (c, t) for c, t in types)
    return f"""
    partition {name} = m
        mode: import
        source =
            let
                Source = Csv.Document(File.Contents(DataFolder & "{file}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
                Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
                Typed = Table.TransformColumnTypes(Promoted, {{{cols}}}, "en-US")
            in
                Typed
"""

def col(name, dtype, fmt=None, summ="none", sort=None, hidden=False, key=False):
    s = f"\n    column {name}\n        dataType: {dtype}\n"
    if key: s += "        isKey\n"
    if hidden: s += "        isHidden\n"
    if fmt: s += f"        formatString: {fmt}\n"
    s += f"        summarizeBy: {summ}\n        sourceColumn: {name}\n"
    if sort: s += f"        sortByColumn: {sort}\n"
    return s

write("definition/tables/fact_rtt.tmdl", "table fact_rtt\n" +
      col("month", "dateTime", "dd mmm yyyy", hidden=True) +
      col("provider_code", "string", hidden=True) +
      col("specialty_code", "string", hidden=True) +
      col("band", "string", hidden=True) +
      col("pathways", "int64", "#,0", hidden=True) +
      csv_partition("fact_rtt", "fact_rtt.csv", [("month", "type date"), ("provider_code", "type text"),
                    ("specialty_code", "type text"), ("band", "type text"), ("pathways", "Int64.Type")]))

write("definition/tables/dim_provider.tmdl", "table dim_provider\n" +
      col("provider_code", "string", key=True) + col("provider_name", "string") +
      csv_partition("dim_provider", "dim_provider.csv", [("provider_code", "type text"), ("provider_name", "type text")]))

write("definition/tables/dim_specialty.tmdl", "table dim_specialty\n" +
      col("specialty_code", "string", key=True) + col("specialty_name", "string") +
      csv_partition("dim_specialty", "dim_specialty.csv", [("specialty_code", "type text"), ("specialty_name", "type text")]))

write("definition/tables/dim_band.tmdl", "table dim_band\n" +
      col("band", "string", sort="sort", key=True) + col("sort", "int64", hidden=True) +
      csv_partition("dim_band", "dim_band.csv", [("band", "type text"), ("sort", "Int64.Type")]))

def calc_col(name, dtype, fmt=None, sort=None, key=False, hidden=False):
    s = f"\n    column '{name}'\n        dataType: {dtype}\n        isNameInferred\n"
    if key: s += "        isKey\n"
    if hidden: s += "        isHidden\n"
    if fmt: s += f"        formatString: {fmt}\n"
    s += f"        summarizeBy: none\n        sourceColumn: [{name}]\n"
    if sort: s += f"        sortByColumn: '{sort}'\n"
    return s

write("definition/tables/dim_date.tmdl", "table dim_date\n    dataCategory: Time\n" +
      calc_col("Date", "dateTime", "dd mmm yyyy", key=True) +
      calc_col("Year", "int64", "0") +
      calc_col("Month Number", "int64", "0", hidden=True) +
      calc_col("Month Name", "string", sort="Month Number") +
      calc_col("Month Label", "string", sort="Month Index") +
      calc_col("Month Index", "int64", "0", hidden=True) + """
    partition dim_date = calculated
        mode: import
        source =
            ADDCOLUMNS(
                CALENDAR(DATE(2024, 11, 1), DATE(2026, 10, 31)),
                "Year", YEAR([Date]),
                "Month Number", MONTH([Date]),
                "Month Name", FORMAT([Date], "mmm"),
                "Month Label", FORMAT([Date], "mmm yyyy"),
                "Month Index", YEAR([Date]) * 12 + MONTH([Date])
            )
""")

measures = [
 ("Total Waiting", "SUM(fact_rtt[pathways])", "#,0", "Core", "Incomplete pathways (the waiting list)."),
 ("Waiting Within 18w", 'CALCULATE([Total Waiting], dim_band[band] = "0-18 weeks")', "#,0", "Core", None),
 ("Waiting 18-52w", 'CALCULATE([Total Waiting], dim_band[band] = "18-52 weeks")', "#,0", "Core", None),
 ("Waiting Over 52w", 'CALCULATE([Total Waiting], dim_band[band] = "52+ weeks")', "#,0", "Core", None),
 ("Share Within 18w", "DIVIDE([Waiting Within 18w], [Total Waiting])", "0.0%", "Core", "The 18-week standard measure."),
 ("Share Over 52w", "DIVIDE([Waiting Over 52w], [Total Waiting])", "0.0%", "Core", "The headline share reported in the news."),
 ("Total Waiting Latest", "CALCULATE([Total Waiting], fact_rtt[month] = MAX(fact_rtt[month]))", "#,0", "Latest month", "Total waiting in the latest month in the current filter."),
 ("Share Over 52w Latest", "CALCULATE([Share Over 52w], fact_rtt[month] = MAX(fact_rtt[month]))", "0.0%", "Latest month", None),
 ("Total Waiting LY", "CALCULATE([Total Waiting], SAMEPERIODLASTYEAR(dim_date[Date]))", "#,0", "Year on year", None),
 ("Total Waiting YoY Change", "IF(NOT ISBLANK([Total Waiting LY]), [Total Waiting] - [Total Waiting LY])", "+#,0;-#,0;0", "Year on year", None),
 ("Total Waiting YoY %", "DIVIDE([Total Waiting YoY Change], [Total Waiting LY])", "+0.0%;-0.0%;0.0%", "Year on year", None),
 ("Share Over 52w LY", "CALCULATE([Share Over 52w], SAMEPERIODLASTYEAR(dim_date[Date]))", "0.0%", "Year on year", None),
 ("Share Over 52w YoY Change", "IF(NOT ISBLANK([Share Over 52w LY]), [Share Over 52w] - [Share Over 52w LY])", "+0.0%;-0.0%;0.0%", "Year on year", "Percentage-point change."),
 ("England Total Waiting", "CALCULATE([Total Waiting], ALL(dim_provider))", "#,0", "England benchmark", "All NHS providers; ignores the provider filter but respects date, specialty and band."),
 ("England Share Over 52w", "CALCULATE([Share Over 52w], ALL(dim_provider))", "0.0%", "England benchmark", None),
 ("England Share Within 18w", "CALCULATE([Share Within 18w], ALL(dim_provider))", "0.0%", "England benchmark", None),
 ("Gap vs England Over 52w", "[Share Over 52w] - [England Share Over 52w]", "+0.0%;-0.0%;0.0%", "England benchmark", "Percentage points; negative is better than England."),
 ("Gap vs England Within 18w", "[Share Within 18w] - [England Share Within 18w]", "+0.0%;-0.0%;0.0%", "England benchmark", "Percentage points; positive is better than England."),
 ("Specialty Share of Over 52w", "DIVIDE([Waiting Over 52w], CALCULATE([Waiting Over 52w], ALL(dim_specialty)))", "0.0%", "Specialty", "Share of the selected provider's over-52-week waits that sit in each specialty."),
]
body = "table _Measures\n    isHidden\n"
for n, e, f, d, desc in measures:
    if desc: body += f"\n    /// {desc}"
    body += f"\n    measure '{n}' = {e}\n        formatString: {f}\n        displayFolder: {d}\n"
body += """
    column Dummy
        dataType: int64
        isHidden
        summarizeBy: none
        sourceColumn: Dummy

    partition _Measures = m
        mode: import
        source =
            let
                Source = #table(type table [Dummy = Int64.Type], {})
            in
                Source
"""
write("definition/tables/_Measures.tmdl", body)
print("written")
