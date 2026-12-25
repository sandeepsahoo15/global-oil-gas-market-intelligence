# DAX guide

A *measure* is a formula that Power BI works out again each time someone picks a filter. All 22 measures are in the `Energy` table.

## Three ideas used here

1. **One year at a time.** Production is a daily rate, so adding 2024 and 2025 would mean nothing. Each volume measure first finds `ChosenYear`, the latest year in the selection.
2. **`CALCULATE` changes the filters.** `REMOVEFILTERS(Country)` means "ignore the chosen country", which gives the world total for a share.
3. **`DIVIDE` is safer than `/`.** It returns a blank, not an error, when the bottom number is missing or zero.

Do not name a variable `Before`: Power BI reserves that word, and the measure fails.

## Five measures worth understanding first

### Data year

The latest year with data in the current selection. All volume measures use this one year, so years are never added together.

```dax
Data year =
CALCULATE(MAX(Energy[Year]), REMOVEFILTERS(Country))
```

### OPEC share of production

Uses the fixed OPEC list from EI for every year. It still includes the UAE, which left in May 2026.

```dax
OPEC share of production =
DIVIDE(
	CALCULATE([Oil production (mb/d)], Country[OPEC flag] = 1, REMOVEFILTERS(Country)),
	CALCULATE([Oil production (mb/d)], REMOVEFILTERS(Country))
)
```

### Production / consumption

Above 1 means more produced than used. Blank when either figure is not reported.

```dax
Production / consumption =
VAR Produced = [Oil production (mb/d)]
RETURN IF(NOT ISBLANK(Produced), DIVIDE(Produced, [Oil consumption (mb/d)]))
```

### Production change over 10 years (mb/d)

A country with no figure counts as zero, so new producers show their full output. Blank before 1975.

```dax
Production change over 10 years (mb/d) =
VAR ChosenYear = [Data year]
VAR EarlierValue = CALCULATE(SUM(Energy[Oil production kbd]), 'Year'[Year] = ChosenYear - 10) / 1000
VAR LatestValue = [Country production (mb/d)]
VAR IsCountry = CALCULATE(COUNTROWS(Country), KEEPFILTERS(Country[Row type] = "country")) > 0
RETURN IF(IsCountry && ChosenYear >= 1975 && NOT (ISBLANK(EarlierValue) && ISBLANK(LatestValue)), LatestValue - EarlierValue)
```

### Growth a year, 2015-2025

Average yearly growth. Blank for Guyana, which had no output in 2015. For a group it is the middle country.

```dax
Growth a year, 2015-2025 =
MEDIAN('Producer group'[Growth pct a year]) / 100
```

## All measures

| Measure | What it does |
|---|---|
| Data year | The latest year with data in the current selection. All volume measures use this one year, so years are never added together. |
| Oil production (mb/d) | Million barrels a day. |
| Oil consumption (mb/d) | Million barrels a day. |
| Gas production (bcm) | Billion cubic metres a year. |
| Country production (mb/d) | Leaves out the Other and USSR rows. Use it for rankings. |
| Share of world production | Production divided by the world total for the same year. |
| OPEC share of production | Uses the fixed OPEC list from EI for every year. It still includes the UAE, which left in May 2026. |
| Production / consumption | Above 1 means more produced than used. Blank when either figure is not reported. |
| Production change over 10 years (mb/d) | A country with no figure counts as zero, so new producers show their full output. Blank before 1975. |
| Production growth | Change from the year before. |
| Brent price (USD) | Average of the latest selected year. Not adjusted for inflation. |
| Brent change | Change from the year before. Starts in 1989, because the 1987 price covers only part of the year. |
| Actual (mb/d) | History in the forecast table. |
| Outlook (mb/d) | Scenario from data to 2025. Not a prediction. |
| Outlook low (mb/d) | Outlook minus the typical past error. |
| Outlook high (mb/d) | Outlook plus the typical past error. |
| Average error to 2020 | MAPE on the years used to choose the method. |
| Average error 2021-2025 | MAPE on the test years, which played no part in the choice. |
| Countries in group | Countries that produced oil in 2025. |
| Group production (mb/d) | Oil production in 2025. |
| Growth a year, 2015-2025 | Average yearly growth. Blank for Guyana, which had no output in 2015. For a group it is the middle country. |
| 2025 as % of best year | Compared with the highest year since 1965. For a group it is the middle country. |
