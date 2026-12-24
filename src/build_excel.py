"""Build the Excel workbook: outputs/oil_gas_market_workbook.xlsx

Run from the repository root:

    python src/build_excel.py

The analysis sheets are formulas that read the data sheets, so changing the
country or the year in Excel recalculates everything.
"""

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

import forecasting as fc
import oil_data
import prices

OUT_FILE = oil_data.ROOT / "outputs" / "oil_gas_market_workbook.xlsx"
LAST_YEAR = 2025
FONT = "Arial"
NAVY, BLUE, ORANGE, AQUA, GREY, LIGHT = "1F3044", "257DE0", "F47230", "00B894", "666666", "EEF3F9"
INPUT_FILL = PatternFill("solid", fgColor="FFF6CC")
MBD, PCT, CHANGE, RATIO, PRICE = "#,##0.0", "0.0%", "+0.0;-0.0;0.0", "0.00", "$#,##0.00"

# Names make the formulas readable: d_production instead of 'Data'!$I$2:$I$5709.
COUNTRY_NAMES = {
    "d_country": "country", "d_year": "year", "d_region": "region", "d_opec": "opec",
    "d_production": "oil_production_kbd", "d_consumption": "oil_consumption_kbd",
    "d_gas_production": "gas_production_bcm", "d_gas_consumption": "gas_consumption_bcm",
}
TOTAL_NAMES = {
    "t_name": "country", "t_year": "year",
    "t_production": "oil_production_kbd", "t_consumption": "oil_consumption_kbd",
}
PRICE_NAMES = {"p_year": "year", "p_brent": "brent_usd_per_barrel"}


def write(ws, cell, value, fmt=None, bold=False, color="000000", size=10, fill=None, align=None):
    c = ws[cell]
    c.value = value
    c.font = Font(name=FONT, bold=bold, color=color, size=size)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if align:
        c.alignment = align
    return c


def header(ws, row, labels, first_col=1):
    for i, label in enumerate(labels):
        write(ws, f"{get_column_letter(first_col + i)}{row}", label, bold=True, color="FFFFFF",
              fill=PatternFill("solid", fgColor=NAVY),
              align=Alignment(horizontal="left" if i == 0 else "right", vertical="center", wrap_text=True))
    ws.row_dimensions[row].height = 32


def new_sheet(wb, name, title, subtitle, widths):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    write(ws, "A1", title, bold=True, size=16, color=NAVY)
    write(ws, "A2", subtitle, color=GREY)
    ws.row_dimensions[1].height = 26
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


def style_chart(chart, title, y_title, width=20, height=9):
    chart.title, chart.y_axis.title = title, y_title
    chart.width, chart.height = width, height
    chart.roundedCorners = False
    chart.x_axis.delete = chart.y_axis.delete = False
    chart.title.overlay = chart.y_axis.title.overlay = False
    chart.x_axis.number_format = chart.y_axis.number_format = "0"
    chart.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E4E4E4"))
    if chart.legend:
        chart.legend.position, chart.legend.overlay = "b", False


def line_chart(ws, title, y_title, columns, header_row, last_row, colors, first_row=None, dashes=(), **size):
    """A line chart with years in column A and one line per listed column."""
    chart = LineChart()
    for col in columns:
        chart.add_data(Reference(ws, min_col=col, min_row=header_row, max_row=last_row), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=header_row + 1, max_row=last_row))
    if len(columns) == 1:
        chart.legend = None
    for i, series in enumerate(chart.series):
        series.graphicalProperties.line.solidFill = colors[i]
        series.graphicalProperties.line.width = 28000
        series.smooth = False
        if i in dashes:
            series.graphicalProperties.line.dashStyle = "dash"
    style_chart(chart, title, y_title, **size)
    chart.x_axis.tickLblSkip = chart.x_axis.tickMarkSkip = max(1, (last_row - header_row) // 10)
    chart.x_axis.tickLblPos = "low"
    return chart


def data_sheet(wb, name, table, names):
    """Write a table as plain values and give its columns names for formulas."""
    ws = wb.create_sheet(name)
    ws.append(list(table.columns))
    for row in table.astype(object).where(table.notna(), None).itertuples(index=False):
        ws.append(list(row))
    last_col, last_row = get_column_letter(len(table.columns)), len(table) + 1
    for row in ws.iter_rows(min_row=1, max_row=last_row):
        for cell in row:
            cell.font = Font(name=FONT, size=10)
            if isinstance(cell.value, float):
                cell.number_format = "#,##0.00"
    header(ws, 1, table.columns)
    for i, column in enumerate(table.columns, start=1):
        ws.column_dimensions[get_column_letter(i)].width = max(12, min(26, len(column) + 4))
    ws.freeze_panes = "C2" if len(table.columns) > 2 else "A2"
    ws.auto_filter.ref = f"A1:{last_col}{last_row}"
    for defined, column in names.items():
        letter = get_column_letter(list(table.columns).index(column) + 1)
        wb.defined_names[defined] = DefinedName(defined, attr_text=f"'{name}'!${letter}$2:${letter}${last_row}")


def value_or_blank(measure, country, year, divide=1000):
    """Formula for one country and year. Blank when EI reports nothing."""
    match = f'd_country,{country},d_year,{year}'
    return f'=IF(COUNTIFS({match},{measure},">=0")=0,"",SUMIFS({measure},{match})/{divide})'


def world_sheet(wb):
    ws = new_sheet(wb, "World", "World oil production, consumption and price",
                   "Volumes in million barrels a day (mb/d). Brent price in US dollars a barrel, not adjusted for inflation.",
                   [9, 13, 13, 14, 12, 12, 14, 14, 14])
    header(ws, 4, ["Year", "Production", "Consumption", "EI's OPEC group", "OPEC share", "Brent price",
                   "Production change", "Consumption change", "Brent change"])
    for row, year in enumerate(range(1965, LAST_YEAR + 1), start=5):
        write(ws, f"A{row}", year, align=Alignment(horizontal="left"))
        write(ws, f"B{row}", f'=SUMIFS(t_production,t_name,"Total World",t_year,A{row})/1000', MBD)
        write(ws, f"C{row}", f'=SUMIFS(t_consumption,t_name,"Total World",t_year,A{row})/1000', MBD)
        write(ws, f"D{row}", f"=SUMIFS(d_production,d_opec,1,d_year,A{row})/1000", MBD)
        write(ws, f"E{row}", f"=D{row}/B{row}", PCT)
        if year >= 1987:
            write(ws, f"F{row}", f"=SUMIFS(p_brent,p_year,A{row})", PRICE)
        if year > 1965:
            write(ws, f"G{row}", f"=B{row}/B{row - 1}-1", PCT)
            write(ws, f"H{row}", f"=C{row}/C{row - 1}-1", PCT)
        if year > prices.FIRST_FULL_YEAR:
            write(ws, f"I{row}", f"=F{row}/F{row - 1}-1", PCT)
    last = row
    first_change = 5 + prices.FIRST_FULL_YEAR + 1 - 1965
    ws.freeze_panes = "B5"
    ws.add_chart(line_chart(ws, "World oil production and consumption", "mb/d", [2, 3], 4, last, [BLUE, ORANGE]), "K4")
    share = line_chart(ws, "EI's OPEC group: share of world production", "Share", [5], 4, last, [BLUE])
    share.y_axis.number_format = "0%"
    ws.add_chart(share, "K23")
    write(ws, "K43", "Do prices and volumes move together?", bold=True, size=12, color=NAVY)
    write(ws, "K44", "Correlation of yearly changes, 1989 to 2025. 1 = always together, 0 = no straight-line link.", color=GREY)
    write(ws, "K45", "Brent and world consumption")
    write(ws, "P45", f"=CORREL(I{first_change}:I{last},H{first_change}:H{last})", RATIO, bold=True)
    write(ws, "K46", "Brent and world production")
    write(ws, "P46", f"=CORREL(I{first_change}:I{last},G{first_change}:G{last})", RATIO, bold=True)
    write(ws, "K47", "This shows a link, not a cause. The 1987 price covers only part of the year, so changes start in 1989.", color=GREY)


def explorer_sheet(wb, names):
    ws = new_sheet(wb, "Country explorer", "Country explorer",
                   "Pick a country in the yellow cell. Oil in million barrels a day (mb/d), gas in billion cubic metres (bcm).",
                   [14, 14, 14, 14, 14, 14, 4])
    write(ws, "A4", "Country", bold=True)
    write(ws, "B4", "US", bold=True, color="0000FF", fill=INPUT_FILL)
    ws.merge_cells("B4:C4")
    choice = DataValidation(type="list", formula1=f"='Lists'!$A$2:$A${len(names) + 1}", allow_blank=False)
    ws.add_data_validation(choice)
    choice.add("B4")
    write(ws, "D4", "A blank cell means EI reports no separate figure. It does not mean zero.", color=GREY)
    header(ws, 6, ["Year", "Oil production", "Oil consumption", "Production / consumption", "Gas production", "Gas consumption"])
    header(ws, 6, ["Oil production", "Oil consumption"], first_col=24)
    write(ws, "X5", "Chart helper: an error value here leaves a gap in the line", color=GREY)
    for row, year in enumerate(range(1965, LAST_YEAR + 1), start=7):
        write(ws, f"A{row}", year, align=Alignment(horizontal="left"))
        write(ws, f"B{row}", value_or_blank("d_production", "$B$4", f"A{row}"), "#,##0.00")
        write(ws, f"C{row}", value_or_blank("d_consumption", "$B$4", f"A{row}"), "#,##0.00")
        write(ws, f"D{row}", f'=IF(OR(B{row}="",C{row}=""),"",IF(C{row}=0,"",B{row}/C{row}))', RATIO)
        write(ws, f"E{row}", value_or_blank("d_gas_production", "$B$4", f"A{row}", 1), MBD)
        write(ws, f"F{row}", value_or_blank("d_gas_consumption", "$B$4", f"A{row}", 1), MBD)
        write(ws, f"X{row}", f'=IF(B{row}="",NA(),B{row})', MBD, color=GREY)
        write(ws, f"Y{row}", f'=IF(C{row}="",NA(),C{row})', MBD, color=GREY)
    ws.column_dimensions["X"].width = ws.column_dimensions["Y"].width = 14
    ws.freeze_panes = "B7"
    ws.add_chart(line_chart(ws, "Oil production and consumption", "mb/d", [24, 25], 6, row, [BLUE, ORANGE], width=21, height=10), "H6")


def lists_sheet(wb, names):
    """Country list for the dropdown, and production in the ranking year."""
    ws = wb.create_sheet("Lists")
    header(ws, 1, ["Country", "Production (mb/d)", "Sort key"])
    for row, name in enumerate(names, start=2):
        write(ws, f"A{row}", name)
        write(ws, f"B{row}", f"=SUMIFS(d_production,d_country,A{row},d_year,Rankings!$B$4)/1000", MBD)
        # A tiny amount per row keeps two equal countries from sharing a rank.
        write(ws, f"C{row}", f"=B{row}-ROW()/10^9", "0.000000")
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = ws.column_dimensions["C"].width = 18
    ws.freeze_panes = "A2"


def rankings_sheet(wb, names, count=15):
    ws = new_sheet(wb, "Rankings", "Largest oil producers",
                   "Pick a year in the yellow cell. Volumes in million barrels a day (mb/d).", [8, 24, 13, 13, 14, 15, 14, 4])
    write(ws, "A4", "Year", bold=True)
    write(ws, "B4", LAST_YEAR, bold=True, color="0000FF", fill=INPUT_FILL, align=Alignment(horizontal="left"))
    choice = DataValidation(type="whole", operator="between", formula1="1975", formula2=str(LAST_YEAR),
                            showErrorMessage=True, errorTitle="Year", error=f"Type a year from 1975 to {LAST_YEAR}.")
    ws.add_data_validation(choice)
    choice.add("B4")
    write(ws, "C4", f"Any year from 1975 to {LAST_YEAR}", color=GREY)
    header(ws, 6, ["Rank", "Country", "Production", "World share", "Consumption", "Production / consumption", "Change over 10 years"])
    ws["B6"].alignment = Alignment(horizontal="left", vertical="center")
    last_name = len(names) + 1
    for rank in range(1, count + 1):
        row = 6 + rank
        write(ws, f"A{row}", rank, align=Alignment(horizontal="left"))
        write(ws, f"B{row}", f"=INDEX(Lists!$A$2:$A${last_name},MATCH(LARGE(Lists!$C$2:$C${last_name},A{row}),Lists!$C$2:$C${last_name},0))", bold=True)
        write(ws, f"C{row}", f"=SUMIFS(d_production,d_country,B{row},d_year,$B$4)/1000", MBD)
        write(ws, f"D{row}", f'=C{row}/(SUMIFS(t_production,t_name,"Total World",t_year,$B$4)/1000)', PCT)
        write(ws, f"E{row}", value_or_blank("d_consumption", f"B{row}", "$B$4"), MBD)
        write(ws, f"F{row}", f'=IF(E{row}="","",C{row}/E{row})', RATIO)
        write(ws, f"G{row}", f'=IF(COUNTIFS(d_country,B{row},d_year,$B$4-10,d_production,">=0")=0,"",C{row}-SUMIFS(d_production,d_country,B{row},d_year,$B$4-10)/1000)', CHANGE)
    total = row + 1
    write(ws, f"B{total}", f"Top {count} together", bold=True)
    write(ws, f"C{total}", f"=SUM(C7:C{row})", MBD, bold=True)
    write(ws, f"D{total}", f"=SUM(D7:D{row})", PCT, bold=True)
    for col in "ABCDEFG":
        ws[f"{col}{total}"].border = Border(top=Side(style="thin", color=NAVY))
    write(ws, f"A{total + 2}", "Blank = not reported separately. The USSR is not ranked, so rankings before 1985 leave it out.", color=GREY)
    chart = BarChart()
    chart.type, chart.gapWidth, chart.legend = "bar", 50, None
    chart.add_data(Reference(ws, min_col=3, min_row=6, max_row=16), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=2, min_row=7, max_row=16))
    chart.series[0].graphicalProperties.solidFill = BLUE
    style_chart(chart, "Ten largest producers in the chosen year", "mb/d", width=19, height=11)
    chart.x_axis.scaling.orientation = "maxMin"
    chart.y_axis.crosses = "max"
    ws.add_chart(chart, "I6")


def regions_sheet(wb, regions):
    years = [1965, 1975, 1985, 1995, 2005, 2015, 2025]
    ws = new_sheet(wb, "Regions", "Where the world's oil comes from", "Share of world oil production.", [22] + [11] * 8)
    header(ws, 4, ["Region", *years, "Change since 2015"])
    for row, region in enumerate(regions, start=5):
        write(ws, f"A{row}", region, bold=True)
        for i in range(len(years)):
            col = get_column_letter(i + 2)
            write(ws, f"{col}{row}", f'=SUMIFS(d_production,d_region,$A{row},d_year,{col}$4)/SUMIFS(t_production,t_name,"Total World",t_year,{col}$4)', PCT)
        write(ws, f"I{row}", f"=(H{row}-G{row})*100", '+0.0" pts";-0.0" pts";0.0" pts"')
    write(ws, f"A{row + 1}", "Total (must be 100%)", color=GREY)
    for i in range(len(years)):
        col = get_column_letter(i + 2)
        write(ws, f"{col}{row + 1}", f"=SUM({col}5:{col}{row})", PCT, color=GREY)
    chart = BarChart()
    chart.type, chart.gapWidth = "bar", 60
    for col, color in [(2, "B9C4D0"), (8, BLUE)]:
        chart.add_data(Reference(ws, min_col=col, min_row=4, max_row=row), titles_from_data=True)
        chart.series[-1].graphicalProperties.solidFill = color
    chart.set_categories(Reference(ws, min_col=1, min_row=5, max_row=row))
    style_chart(chart, "Share of world oil production, 1965 and 2025", "Share", width=20, height=11)
    chart.y_axis.number_format = "0%"
    chart.x_axis.scaling.orientation = "maxMin"
    chart.y_axis.crosses = "max"
    ws.add_chart(chart, "A15")


def forecast_sheet(wb, results):
    ws = new_sheet(wb, "Forecast", "Oil production outlook to 2030",
                   "Million barrels a day (mb/d). A scenario based on data to 2025 only, not a prediction.", [22] + [13] * 13)
    write(ws, "A3", "It does not include the 2026 Middle East supply disruptions.", bold=True, color="B03A2E")
    header(ws, 5, ["", *(c.replace("Russian Federation", "Russia") for c in fc.PRODUCERS)])
    labels = ["Name in the data", "Method chosen on data to 2020", "Production in 2025", "Yearly change used"]
    for row, label in enumerate(labels, start=6):
        write(ws, f"A{row}", label)
    for col, country in zip("BCD", fc.PRODUCERS):
        write(ws, f"{col}6", country)
        write(ws, f"{col}7", results[country][0])
        write(ws, f"{col}8", f"=SUMIFS(d_production,d_country,{col}6,d_year,{LAST_YEAR})/1000", "0.00")
        write(ws, f"{col}9", f'=IF({col}7="No change",0,({col}8-SUMIFS(d_production,d_country,{col}6,d_year,{LAST_YEAR - 10})/1000)/10)', "+0.00;-0.00;0.00")
        for row in range(6, 10):
            ws[f"{col}{row}"].alignment = Alignment(horizontal="right")
    ws.column_dimensions["A"].width = 32
    for col in "BCD":
        ws.column_dimensions[col].width = 19
    write(ws, "A10", '"Drift" continues the average yearly change of the last 10 years. "No change" repeats the 2025 level.', color=GREY)

    top = 12
    header(ws, top, ["Year"] + [f"{c.replace('Russian Federation', 'Russia')} {kind}" for c in fc.PRODUCERS for kind in ("forecast", "low", "high")])
    header(ws, top, [f"Typical error: {c.replace('Russian Federation', 'Russia')}" for c in fc.PRODUCERS], first_col=12)
    for step in range(1, fc.HORIZON + 1):
        row = top + step
        write(ws, f"A{row}", LAST_YEAR + step, align=Alignment(horizontal="left"))
        for i, (source, country) in enumerate(zip("BCD", fc.PRODUCERS)):
            forecast, low, high = (get_column_letter(2 + 3 * i + k) for k in range(3))
            error = get_column_letter(12 + i)
            outlook = results[country][2]
            write(ws, f"{error}{row}", float((outlook["high"] - outlook["forecast"]).iloc[step - 1]), "0.00", color="0000FF")
            write(ws, f"{forecast}{row}", f"={source}$8+{source}$9*($A{row}-{LAST_YEAR})", MBD, bold=True)
            write(ws, f"{low}{row}", f"=MAX(0,{forecast}{row}-{error}{row})", MBD)
            write(ws, f"{high}{row}", f"={forecast}{row}+{error}{row}", MBD)
    write(ws, f"A{row + 1}", "Typical error = RMSE of the chosen method at the same distance ahead, over all past tests. Calculated in src/forecasting.py.", color=GREY)

    top = 21
    write(ws, f"A{top - 1}", "How well did each method do?", bold=True, size=12, color=NAVY)
    header(ws, top, ["Country", "Method", "Error to 2020 (MAPE)", "Error 2021-25 (MAPE)", "Error 2021-25 (MAE, mb/d)", "Chosen"])
    ws[f"B{top}"].alignment = Alignment(horizontal="left", vertical="center")
    row = top
    for country in fc.PRODUCERS:
        chosen, scores, _ = results[country]
        for method in fc.METHODS:
            row += 1
            write(ws, f"A{row}", country)
            write(ws, f"B{row}", method)
            write(ws, f"C{row}", scores.loc[("selection", method), "MAPE"] / 100, PCT)
            write(ws, f"D{row}", scores.loc[("test", method), "MAPE"] / 100, PCT)
            write(ws, f"E{row}", scores.loc[("test", method), "MAE"], "0.00")
            write(ws, f"F{row}", "yes" if method == chosen else "", bold=True, align=Alignment(horizontal="right"))
            if method == chosen:
                for col in "ABCDEF":
                    ws[f"{col}{row}"].fill = PatternFill("solid", fgColor=LIGHT)
    write(ws, f"A{row + 1}", "The method was chosen on the first error only. MAPE = average error in percent. Calculated in Python (notebook 3).", color=GREY)

    top = 35
    header(ws, top, ["Year"] + [f"{c.replace('Russian Federation', 'Russia')} {kind}" for c in fc.PRODUCERS for kind in ("actual", "outlook")])
    for row, year in enumerate(range(2005, LAST_YEAR + fc.HORIZON + 1), start=top + 1):
        write(ws, f"A{row}", year, align=Alignment(horizontal="left"))
        for i, source in enumerate("BCD"):
            actual, outlook = get_column_letter(2 + 2 * i), get_column_letter(3 + 2 * i)
            if year <= LAST_YEAR:
                write(ws, f"{actual}{row}", f"=SUMIFS(d_production,d_country,{source}$6,d_year,$A{row})/1000", MBD)
            if year >= LAST_YEAR:
                write(ws, f"{outlook}{row}", f"={source}$8+{source}$9*($A{row}-{LAST_YEAR})", MBD)
    chart = line_chart(ws, "Production to 2025 and outlook to 2030", "mb/d", range(2, 8), top, row,
                       [BLUE, BLUE, ORANGE, ORANGE, AQUA, AQUA], dashes=(1, 3, 5), width=22, height=11)
    ws.add_chart(chart, "H20")


def summary_sheet(wb):
    ws = wb.active
    ws.title = "Summary"
    ws.sheet_view.showGridLines = False
    for col, width in zip("ABCD", [46, 16, 16, 70]):
        ws.column_dimensions[col].width = width
    write(ws, "A1", "Global oil and gas market workbook", bold=True, size=18, color=NAVY)
    write(ws, "A2", "Annual data, 1965 to 2025. Every number below is a formula that reads the data sheets.", color=GREY)
    ws.row_dimensions[1].height = 30
    header(ws, 4, ["Key figure", "2015", "2025", "What it means"])
    ws["D4"].alignment = Alignment(horizontal="left", vertical="center", indent=2)
    row15, row25 = 5 + 2015 - 1965, 5 + 2025 - 1965
    world15, world25 = f"World!B{row15}", f"World!B{row25}"

    def country(name, year, measure="d_production"):
        return f'SUMIFS({measure},d_country,"{name}",d_year,{year})/1000'

    top3 = "({}+{}+{})/{}"
    names = fc.PRODUCERS
    rows = [
        ("World oil production (mb/d)", f"={world15}", f"={world25}", MBD, "Crude oil, condensate and natural gas liquids"),
        ("World oil consumption (mb/d)", f"=World!C{row15}", f"=World!C{row25}", MBD, "Counts some liquids that production does not, so it sits higher"),
        ("US production (mb/d)", "=" + country("US", 2015), "=" + country("US", 2025), MBD, "The US rise is almost as large as the world's net rise"),
        ("US, Saudi Arabia and Russia, share of world", "=" + top3.format(*(country(n, 2015) for n in names), world15),
         "=" + top3.format(*(country(n, 2025) for n in names), world25), PCT, "Three countries produce over 40% of the world's oil"),
        ("EI's OPEC group, share of world", f"=World!E{row15}", f"=World!E{row25}", PCT, "One fixed list for all years. It includes the UAE, which left in May 2026"),
        ("US production / consumption", "=" + country("US", 2015) + "/(" + country("US", 2015, "d_consumption") + ")",
         "=" + country("US", 2025) + "/(" + country("US", 2025, "d_consumption") + ")", RATIO, "Above 1 means more produced than used"),
        ("China production / consumption", "=" + country("China", 2015) + "/(" + country("China", 2015, "d_consumption") + ")",
         "=" + country("China", 2025) + "/(" + country("China", 2025, "d_consumption") + ")", RATIO, "China produces about a quarter of the oil it uses"),
        ("Average Brent price (US dollars a barrel)", f"=World!F{row15}", f"=World!F{row25}", PRICE, "Not adjusted for inflation"),
    ]
    for row, (label, before, after, fmt, meaning) in enumerate(rows, start=5):
        write(ws, f"A{row}", label, bold=True)
        write(ws, f"B{row}", before, fmt)
        write(ws, f"C{row}", after, fmt, bold=True)
        write(ws, f"D{row}", meaning, color=GREY, align=Alignment(horizontal="left", indent=2))
        ws.row_dimensions[row].height = 20
    write(ws, "A15", "What is in this workbook", bold=True, size=12, color=NAVY)
    guide = [
        ("World", "Production, consumption, OPEC share and price for every year"),
        ("Country explorer", "Pick any country and see its history (yellow cell)"),
        ("Rankings", "Pick any year from 1975 and see the 15 largest producers (yellow cell)"),
        ("Regions", "Each region's share of world production"),
        ("Forecast", "Outlook to 2030 for three producers, with the test results"),
        ("Data countries", "The clean data. One row per country and year"),
        ("Data totals", "Published totals. Never add these to the country rows"),
        ("Data prices", "Average Brent price per year"),
        ("Lists", "Support sheet for the dropdown and the ranking"),
    ]
    for row, (name, text) in enumerate(guide, start=16):
        link = write(ws, f"A{row}", name, color="0563C1")
        link.hyperlink = f"#'{name}'!A1"
        link.font = Font(name=FONT, size=10, color="0563C1", underline="single")
        write(ws, f"B{row}", text)
    write(ws, "A26", "Sources and limits", bold=True, size=12, color=NAVY)
    notes = [
        "Volumes: Energy Institute, Statistical Review of World Energy 2026. The data belongs to the Energy Institute, so check its terms before sharing this file publicly.",
        "Prices: US Energy Information Administration, Europe Brent Spot Price FOB, annual (release of 21 October 2026).",
        "Production and consumption are not trade figures. A country can import and export at the same time.",
        "The data ends in 2025. It does not show the 2026 supply disruptions or the UAE leaving OPEC.",
    ]
    for row, note in enumerate(notes, start=27):
        write(ws, f"A{row}", note)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def build(out_file=OUT_FILE):
    countries, totals = oil_data.build()
    brent = prices.load_brent()
    production = countries.pivot(index="year", columns="country", values="oil_production_kbd") / 1000
    results = {c: fc.run_country(production[c]) for c in fc.PRODUCERS}
    names = sorted(countries.loc[countries["row_type"] == "country", "country"].unique())
    latest = countries[countries["year"] == LAST_YEAR].groupby("region")["oil_production_kbd"].sum()

    wb = Workbook()
    summary_sheet(wb)
    world_sheet(wb)
    explorer_sheet(wb, names)
    rankings_sheet(wb, names)
    regions_sheet(wb, latest.sort_values(ascending=False).index)
    forecast_sheet(wb, results)
    data_sheet(wb, "Data countries", countries, COUNTRY_NAMES)
    data_sheet(wb, "Data totals", totals, TOTAL_NAMES)
    data_sheet(wb, "Data prices", brent.reset_index(), PRICE_NAMES)
    lists_sheet(wb, names)
    for name, color in {"World": BLUE, "Country explorer": BLUE, "Rankings": BLUE, "Regions": BLUE, "Forecast": ORANGE}.items():
        wb[name].sheet_properties.tabColor = color
    out_file.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_file)
    return out_file


if __name__ == "__main__":
    print(f"Saved {build()}")
