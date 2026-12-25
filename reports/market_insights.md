# Market insights

**For:** a market intelligence team that follows oil supply. The recommendations are written as if for such a team; nobody commissioned this work.

**In short:** Supply growth in the last decade came almost entirely from the US. Fifteen countries make 81% of the oil. Plan with ranges, watch the US first, and add trade data before drawing conclusions about imports.

Annual data from 1965 to 2025. Volumes are in million barrels a day (mb/d). "Oil" means crude, condensate and natural gas liquids, so the figures are higher than crude-only ones.

## 1. The US drove almost all of the last decade's net growth

World production rose from 91.7 mb/d in 2015 to 100.6 mb/d in 2025. US production rose by 8.3 mb/d, equal to 93% of that net rise. Gains in Canada (+1.8), Brazil (+1.4) and Iran (+1.3) were largely cancelled by falls elsewhere, led by Venezuela (-1.8).

**So what?** World supply growth has leaned on one country. If US growth slows, others would have to add more than they have in the past ten years.

## 2. Production is concentrated, and its centre has moved

The US, Saudi Arabia and Russia produce 43% of the world's oil, up from 33% in 2005. Since 2015, North America's share has grown from 22% to 29%, while every other region's share has fallen.

The countries on the Energy Institute's (EI's) OPEC list produced 50% of the world's oil in 1973 and 34% in 2025. Between 2015 and 2025 their combined output fell by 0.1 mb/d, while everyone else added 9.0. That list is the same for every year. It includes the UAE, which left OPEC on 1 May 2026. Without the UAE, the 2025 share is 30%.

**So what?** The group has less weight in world supply than it once had, and losing the UAE reduces it further.

## 3. The US and China have moved in opposite directions

The US has produced more oil than it uses since 2023. China produces a quarter of what it uses, down from 36% in 2015, because its consumption rose by 5.5 mb/d while its production stayed flat.

**So what?** China depends more on oil from abroad than it did ten years ago. These figures do not show trade, so they cannot say who supplies it.

## 4. Prices and volumes move together only loosely

Brent averaged $69 a barrel in 2025, down from $101 in 2022. From 1989 to 2025, yearly changes in price had a correlation of 0.45 with changes in consumption and 0.31 with changes in production. Without the crisis years 2009 and 2020, those fall to 0.35 and 0.11.

**So what?** A change in price alone says little about output in the same year. This is a link, not a cause.

## 5. If past patterns continue, only the US grows to 2030

| Country | 2025 | 2030 outlook | Typical range |
|---|---|---|---|
| US | 21.1 | 25.2 | 22.4 to 28.0 |
| Saudi Arabia | 11.4 | 11.1 | 9.9 to 12.3 |
| Russia | 10.7 | 10.7 | 9.4 to 12.1 |

In the final test on 2021 to 2025, the chosen methods missed by 1.7% to 3.6% on average. That was partly luck: in earlier tests, up to 2020, they missed by 8% to 12%.

**So what?** Use the range, not the single number. The US has both the most growth and the widest range.

## 6. Most producers are past their peak

K-Means put 49 of the 50 producers into three groups, using size, ten-year growth and distance from their best year. Guyana is kept apart because it produced nothing in 2015.

| Group | Countries | Production 2025 | Share of world | Typical growth a year | Typical 2025 output, % of best year |
|---|---|---|---|---|---|
| Growing or steady | 15 | 82.0 | 81% | +1.0% | 95% |
| Past peak | 22 | 14.3 | 14% | -2.2% | 64% |
| Far below peak | 12 | 2.4 | 2% | -6.5% | 20% |
| New producer (Guyana) | 1 | 0.7 | 1% | | |

"Typical" is the median country.

**So what?** A few countries decide the world total, so they deserve most of the attention. The groups overlap (silhouette score 0.39), so check a country's own history before relying on its label.

## Recommendations

| # | Action | Who | Why | Try it first | How to tell it works |
|---|---|---|---|---|---|
| 1 | Follow US output monthly, and set an alert for a slowdown | Supply analysts | The US was 93% of net growth in ten years | Compare the alert with past US slowdowns, such as 2016 and 2020 | It flags a slowdown before the yearly data does |
| 2 | Plan with the forecast range, not the single number | Planning team | Past errors reached 8% to 12% | Redo one existing plan with the low, middle and high case | Actual output lands inside the range |
| 3 | Study the 15 "growing or steady" producers in depth, and update the rest once a year | Research lead | They make 81% of the oil | Do this for one quarter | Less time spent, with no large supply change missed |
| 4 | Add trade data before making claims about imports | Data team | China and India produce 25% and 13% of the oil they use, but this data does not show who supplies them | Start with China and India | Supplier shares can be reported with a source |
| 5 | Report OPEC with and without the UAE | Market analysts | The UAE left in May 2026, which cuts the 2025 share from 34% to 30% | Add both lines to the OPEC chart | Readers no longer mix up the two figures |
| 6 | Do not use price alone to predict output | Forecasting team | The correlation is 0.31, or 0.11 without 2009 and 2020 | Test price as an extra input on past years | Keep it only if the test error falls |

## What this cannot tell you

- **2026 is missing.** The data ends before the 2026 Middle East supply disruptions. Read the Saudi outlook as "what if 2026 had been a normal year".
- **The groups are a description.** They do not explain why a country's output fell: sanctions, war and ageing fields can look the same.
- **The forecast sees only past production.** It does not know about prices, policy, investment or wars.
- **There is no trade data.** Producing more than you use suggests exports, but does not measure them.
- **Prices are not adjusted for inflation.**

## Sources

- Volumes: Energy Institute, Statistical Review of World Energy 2026
- Prices: [US Energy Information Administration, Europe Brent Spot Price FOB, annual](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=pet&s=rbrte&f=a) (release of 21 October 2026)
- UAE leaving OPEC: [Journal of Petroleum Technology](https://jpt.spe.org/uae-to-exit-opec-after-60-years-citing-new-market-reality)
- 2026 supply disruptions: [EIA, Short-Term Energy Outlook](https://www.eia.gov/outlooks/steo/report/global_oil.php) (updated every month)
