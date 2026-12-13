# DAX measures (copy and paste)

Generated from `powerbi/NHS_RTT.SemanticModel/definition/tables/_Measures.tmdl`, so it matches the TMDL model.
In Power BI Desktop: select the `fact_rtt` table (or a blank `_Measures` table), choose **Home → New measure**, paste one block, press Enter.
**Create them in the order shown.** Later measures use earlier ones, and Desktop rejects a reference to a measure that doesn't exist yet.
Then set the **Format** and **Display folder** from the lines under each block (Measure tools ribbon, and the Properties pane).

Prerequisite: the model needs the tables `fact_rtt`, `dim_provider`, `dim_specialty`, `dim_band`, `dim_date` with the relationships in `windows_setup.md`.

## Total Waiting

```dax
Total Waiting = SUM(fact_rtt[pathways])
```
- Format: `#,0`  |  Display folder: Core  |  Incomplete pathways (the waiting list).

## Waiting Within 18w

```dax
Waiting Within 18w = CALCULATE([Total Waiting], dim_band[band] = "0-18 weeks")
```
- Format: `#,0`  |  Display folder: Core

## Waiting 18-52w

```dax
Waiting 18-52w = CALCULATE([Total Waiting], dim_band[band] = "18-52 weeks")
```
- Format: `#,0`  |  Display folder: Core

## Waiting Over 52w

```dax
Waiting Over 52w = CALCULATE([Total Waiting], dim_band[band] = "52+ weeks")
```
- Format: `#,0`  |  Display folder: Core

## Share Within 18w

```dax
Share Within 18w = DIVIDE([Waiting Within 18w], [Total Waiting])
```
- Format: `0.0%`  |  Display folder: Core  |  The 18-week standard measure.

## Share Over 52w

```dax
Share Over 52w = DIVIDE([Waiting Over 52w], [Total Waiting])
```
- Format: `0.0%`  |  Display folder: Core  |  The headline share reported in the news.

## Total Waiting Latest

```dax
Total Waiting Latest = CALCULATE([Total Waiting], fact_rtt[month] = MAX(fact_rtt[month]))
```
- Format: `#,0`  |  Display folder: Latest month  |  Total waiting in the latest month in the current filter.

## Share Over 52w Latest

```dax
Share Over 52w Latest = CALCULATE([Share Over 52w], fact_rtt[month] = MAX(fact_rtt[month]))
```
- Format: `0.0%`  |  Display folder: Latest month

## Total Waiting LY

```dax
Total Waiting LY = CALCULATE([Total Waiting], SAMEPERIODLASTYEAR(dim_date[Date]))
```
- Format: `#,0`  |  Display folder: Year on year

## Total Waiting YoY Change

```dax
Total Waiting YoY Change = IF(NOT ISBLANK([Total Waiting LY]), [Total Waiting] - [Total Waiting LY])
```
- Format: `+#,0;-#,0;0`  |  Display folder: Year on year

## Total Waiting YoY %

```dax
Total Waiting YoY % = DIVIDE([Total Waiting YoY Change], [Total Waiting LY])
```
- Format: `+0.0%;-0.0%;0.0%`  |  Display folder: Year on year

## Share Over 52w LY

```dax
Share Over 52w LY = CALCULATE([Share Over 52w], SAMEPERIODLASTYEAR(dim_date[Date]))
```
- Format: `0.0%`  |  Display folder: Year on year

## Share Over 52w YoY Change

```dax
Share Over 52w YoY Change = IF(NOT ISBLANK([Share Over 52w LY]), [Share Over 52w] - [Share Over 52w LY])
```
- Format: `+0.0%;-0.0%;0.0%`  |  Display folder: Year on year  |  Percentage-point change.

## England Total Waiting

```dax
England Total Waiting = CALCULATE([Total Waiting], ALL(dim_provider))
```
- Format: `#,0`  |  Display folder: England benchmark  |  All NHS providers; ignores the provider filter but respects date, specialty and band.

## England Share Over 52w

```dax
England Share Over 52w = CALCULATE([Share Over 52w], ALL(dim_provider))
```
- Format: `0.0%`  |  Display folder: England benchmark

## England Share Within 18w

```dax
England Share Within 18w = CALCULATE([Share Within 18w], ALL(dim_provider))
```
- Format: `0.0%`  |  Display folder: England benchmark

## Gap vs England Over 52w

```dax
Gap vs England Over 52w = [Share Over 52w] - [England Share Over 52w]
```
- Format: `+0.0%;-0.0%;0.0%`  |  Display folder: England benchmark  |  Percentage points; negative is better than England.

## Gap vs England Within 18w

```dax
Gap vs England Within 18w = [Share Within 18w] - [England Share Within 18w]
```
- Format: `+0.0%;-0.0%;0.0%`  |  Display folder: England benchmark  |  Percentage points; positive is better than England.

## Specialty Share of Over 52w

```dax
Specialty Share of Over 52w = DIVIDE([Waiting Over 52w], CALCULATE([Waiting Over 52w], ALL(dim_specialty)))
```
- Format: `0.0%`  |  Display folder: Specialty  |  Share of the selected provider's over-52-week waits that sit in each specialty.
