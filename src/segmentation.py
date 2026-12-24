"""Group oil producers that look alike, using K-Means.

Run from the repository root, after `python src/oil_data.py`:

    python src/segmentation.py

Each country is described by three facts: how much it produces, how fast that
changed over ten years, and how close it is to its own best year.
"""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

import oil_data

LAST_YEAR = 2025
YEARS_BACK = 10
GROUPS = 3
FEATURES = ["production_mbd", "growth_pct_a_year", "pct_of_peak"]
# From closest to the country's best year to furthest below it.
GROUP_NAMES = ["Growing or steady", "Past peak", "Far below peak"]
NEW_PRODUCER = "New producer"
OUT_DIR = oil_data.ROOT / "outputs" / "segmentation"


def producer_facts(countries, last_year=LAST_YEAR, years_back=YEARS_BACK):
    """One row per country that still produces oil, with the three facts."""
    rows = countries[countries["row_type"] == "country"]
    production = rows.pivot(index="year", columns="country", values="oil_production_kbd") / 1000
    latest = production.loc[last_year].dropna()
    latest = latest[latest > 0]
    before = production.loc[last_year - years_back].reindex(latest.index)
    facts = pd.DataFrame({
        "production_mbd": latest,
        "growth_pct_a_year": ((latest / before) ** (1 / years_back) - 1) * 100,
        "pct_of_peak": latest / production.max().reindex(latest.index) * 100,
    })
    return facts.join(rows.drop_duplicates("country").set_index("country")["region"])


def scale(facts):
    """Put the facts on one scale, so none of them counts more than the others.

    A few countries are far larger than the rest. The logarithm stops them
    from deciding the groups on their own.
    """
    values = facts[FEATURES].copy()
    values["production_mbd"] = np.log(values["production_mbd"])
    return StandardScaler().fit_transform(values)


def compare_group_counts(facts, counts=range(2, 8)):
    """Inertia and silhouette for several numbers of groups."""
    values = scale(facts.dropna())
    rows = []
    for count in counts:
        model = KMeans(count, n_init=20, random_state=0).fit(values)
        rows.append({
            "groups": count,
            "inertia": model.inertia_,
            "silhouette": silhouette_score(values, model.labels_),
            "smallest_group": np.bincount(model.labels_).min(),
        })
    return pd.DataFrame(rows).set_index("groups")


def add_groups(facts):
    """Name the group of every producer.

    A country with no output ten years ago has no growth rate, so it cannot be
    clustered. It is labelled a new producer instead.
    """
    known = facts.dropna(subset=FEATURES)
    labels = pd.Series(KMeans(GROUPS, n_init=20, random_state=0).fit_predict(scale(known)), known.index)
    order = known["pct_of_peak"].groupby(labels).median().sort_values(ascending=False).index
    names = dict(zip(order, GROUP_NAMES))
    grouped = facts.assign(group=labels.map(names).reindex(facts.index).fillna(NEW_PRODUCER))
    return grouped.sort_values("production_mbd", ascending=False)


def profile(grouped):
    """What a typical country in each group looks like."""
    table = grouped.groupby("group").agg(
        countries=("production_mbd", "size"),
        production_mbd=("production_mbd", "sum"),
        median_growth=("growth_pct_a_year", "median"),
        median_pct_of_peak=("pct_of_peak", "median"),
    )
    table["share_of_listed_pct"] = table["production_mbd"] / table["production_mbd"].sum() * 100
    return table.reindex([*GROUP_NAMES, NEW_PRODUCER])


if __name__ == "__main__":
    countries, _ = oil_data.build()
    facts = producer_facts(countries)
    grouped = add_groups(facts)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    compare_group_counts(facts).to_csv(OUT_DIR / "group_count_scores.csv")
    grouped.to_csv(OUT_DIR / "producer_groups.csv")
    profile(grouped).to_csv(OUT_DIR / "group_profile.csv")
    print(profile(grouped).round(1).to_string())
