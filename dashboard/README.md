# Power BI dashboard

`OilGas.pbip` is a Power BI project. It opens in Power BI Desktop like a normal file, but it is saved as text, so GitHub can show what changed. It holds no data: Power BI reads the data from your computer.

## Open it

1. From the repository root, run `python src/oil_data.py` and then `python src/export_powerbi.py`. This writes seven CSV files to `data/powerbi/`.
2. Open `dashboard/OilGas.pbip` in Power BI Desktop.
3. Go to **Home > Transform data > Edit parameters**. Set `DataFolder` to the full path of your `data\powerbi` folder, with no `\` at the end.
4. Click **OK**, then **Apply changes** or **Refresh**.

To get a single file to share, use **File > Save as** and choose `.pbix`. That file contains the Energy Institute data, so do not put it in this public repository.

## Pages

| Page | Question it answers |
|---|---|
| Overview | How big is the market, and which regions supply it? |
| Producers | Who produces the most, and who is growing? |
| Producer groups | Which producers behave alike? |
| Balance and OPEC | How has OPEC's share changed, and who uses more than they produce? |
| Prices | Do prices and volumes move together? |
| Forecast | What is the outlook to 2030, and how reliable is it? |

## How the data fits together

`Country` and `Year` describe things. `Energy`, `Price`, `Forecast`, `Forecast score` and `Producer group` hold numbers and link to them. This is called a *star schema*.

Volume measures always use **one year**: the latest year in the selection. Adding a daily rate over several years would give a number with no meaning.

The measures are explained in [dax_guide.md](dax_guide.md).

## Your turn

1. Add a card for `Gas production (bcm)` to the Overview page.
2. Write a measure for the UAE's share of world production, then one for OPEC without the UAE. *Hint: start from `OPEC share of production`.*
3. Add a `Country` filter to the Producers page. What happens to the top ten chart, and why?
