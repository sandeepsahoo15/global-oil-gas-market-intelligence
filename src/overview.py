"""Draw the one-page market overview for the README.

Run from the repository root, after `python src/oil_data.py`:

    python src/overview.py
"""
import matplotlib.pyplot as plt

import oil_data
import prices
from charts import BLUE, INK, MUTED, ORANGE, RED, SOURCE, use_project_style

OUT_FILE = oil_data.ROOT / "images" / "overview.png"
CARD = "#eef4fc"


def add_card(fig, left, label, value, note):
    ax = fig.add_axes([left, 0.80, 0.175, 0.105], facecolor=CARD)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.grid(False)
    ax.text(0.07, 0.80, label, fontsize=9.5, color=MUTED, va="center")
    ax.text(0.07, 0.46, value, fontsize=19, fontweight="bold", va="center")
    ax.text(0.07, 0.15, note, fontsize=8.5, color=MUTED, va="center")


def draw(countries, totals, brent):
    use_project_style()
    world = totals[totals["country"] == "Total World"].set_index("year")
    made, used = world["oil_production_kbd"] / 1000, world["oil_consumption_kbd"] / 1000
    rows = countries[countries["row_type"] == "country"]
    production = rows.pivot(index="year", columns="country", values="oil_production_kbd") / 1000
    opec = countries[countries["opec"] == 1].groupby("year")["oil_production_kbd"].sum() / 10 / made
    last = int(made.index[-1])
    top3 = production.loc[last].nlargest(3).sum() / made[last] * 100

    fig = plt.figure(figsize=(12, 8.4))
    fig.text(0.05, 0.955, f"World oil market in {last}", fontsize=17, fontweight="bold")
    cards = [
        ("Oil production", f"{made[last]:.1f} mb/d", f"{made[last] - made[last - 10]:+.1f} since {last - 10}"),
        ("Oil consumption", f"{used[last]:.1f} mb/d", f"{used[last] - used[last - 10]:+.1f} since {last - 10}"),
        ("Share of the top 3", f"{top3:.0f}%", "US, Saudi Arabia, Russia"),
        ("Share of EI's OPEC list", f"{opec[last]:.0f}%", f"{opec[1973]:.0f}% in 1973"),
        ("Brent price", f"\\${brent[last]:.0f}", f"\\${brent[2022]:.0f} in 2022"),
    ]
    for position, card in enumerate(cards):
        add_card(fig, 0.05 + position * 0.188, *card)

    ax = fig.add_axes([0.05, 0.45, 0.50, 0.26])
    ax.plot(used, color=ORANGE, label="Consumption")
    ax.plot(made, color=BLUE, label="Production")
    ax.set_ylim(0, 115)
    ax.legend(frameon=False, loc="upper left", ncols=2)
    ax.set_title("World oil volumes, mb/d", loc="left", fontweight="bold", fontsize=11)

    ax = fig.add_axes([0.05, 0.08, 0.50, 0.26])
    ax.plot(brent, color=BLUE)
    ax.set_ylim(0, 125)
    ax.set_title("Brent price, US dollars a barrel, not adjusted for inflation", loc="left", fontweight="bold", fontsize=11)

    change = (production.loc[last].fillna(0) - production.loc[last - 10].fillna(0)).sort_values()
    bars = change[change.abs() > 0.5]
    ax = fig.add_axes([0.72, 0.08, 0.255, 0.63])
    ax.barh(bars.index, bars, color=[RED if value < 0 else BLUE for value in bars], height=0.62)
    for position, value in enumerate(bars):
        ax.text(value + (0.15 if value > 0 else -0.15), position, f"{value:+.1f}", va="center", ha="left" if value > 0 else "right")
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_xlim(-3.2, 9.8)
    ax.set_xticks([])
    ax.grid(False)
    ax.tick_params(axis="y", labelcolor=INK)
    ax.set_title(f"Production change since {last - 10}, mb/d", loc="left", fontweight="bold", fontsize=11)

    fig.text(0.05, 0.02, SOURCE + ". Brent: US EIA. mb/d = million barrels a day", fontsize=8, color=MUTED)
    return fig


if __name__ == "__main__":
    countries, totals = oil_data.build()
    draw(countries, totals, prices.load_brent()).savefig(OUT_FILE, facecolor="white")
    print(f"Saved {OUT_FILE}")
