"""AFP surveillance performance indicators by zone.

Author: Bizuayhu Shimekaw Tedelaye
Input : data/afp_cases_synthetic.csv and data/population_synthetic.csv
Output: outputs/indicators_by_zone.csv, outputs/afp_scorecard.png, outputs/summary_report.md

Run:  python afp_indicators.py
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

YEAR_FRACTION = 1.0   # share of the year covered by the data (1.0 = full year)
TARGETS = {           # indicator: (target, unit)
    "NP-AFP rate": (2.0, "per 100,000 <15y"),
    "Stool adequacy": (80, "%"),
    "Notified ≤7 days": (80, "%"),
    "Investigated ≤48 h": (80, "%"),
    "Arrived at lab ≤3 days": (80, "%"),
    "Lab result ≤14 days": (80, "%"),
}

Path("outputs").mkdir(exist_ok=True)
cases = pd.read_csv("data/afp_cases_synthetic.csv")
date_cols = [c for c in cases.columns if c.startswith("date_")]
cases[date_cols] = cases[date_cols].apply(pd.to_datetime)
pop = pd.read_csv("data/population_synthetic.csv")

# ---- Per-case flags --------------------------------------------------------
d = lambda a, b: (cases[b] - cases[a]).dt.days
cases["adequate"] = (
    (d("date_onset", "date_stool2") <= 14)
    & (d("date_stool1", "date_stool2") >= 1)            # two specimens ≥24 h apart
    & (cases["specimen_condition"] == "Good")
)
cases["notified_7d"] = d("date_onset", "date_notified") <= 7
cases["invest_48h"] = d("date_notified", "date_investigated") <= 2
cases["lab_3d"] = d("date_stool2", "date_received_lab") <= 3
cases["result_14d"] = d("date_received_lab", "date_lab_result") <= 14

# ---- Indicators by zone ----------------------------------------------------
def summarise(g):
    return pd.Series({
        "AFP cases": len(g),
        "NP-AFP cases": (g["final_classification"] == "Non-polio AFP").sum(),
        "Stool adequacy": 100 * g["adequate"].mean(),
        "Notified ≤7 days": 100 * g["notified_7d"].mean(),
        "Investigated ≤48 h": 100 * g["invest_48h"].mean(),
        "Arrived at lab ≤3 days": 100 * g["lab_3d"].mean(),
        "Lab result ≤14 days": 100 * g["result_14d"].mean(),
    })

ind = cases.groupby("zone").apply(summarise, include_groups=False).reset_index()
ind = pop.merge(ind, on="zone", how="left").fillna(0)
ind["NP-AFP rate"] = ind["NP-AFP cases"] / ind["population_under15"] * 1e5 / YEAR_FRACTION
total = pd.concat([pd.DataFrame([{
    "zone": "Region total",
    "population_under15": ind["population_under15"].sum(),
    **summarise(cases).to_dict(),
}])], ignore_index=True)
total["NP-AFP rate"] = total["NP-AFP cases"] / total["population_under15"] * 1e5 / YEAR_FRACTION
ind = pd.concat([ind, total], ignore_index=True)
cols = ["zone", "population_under15", "AFP cases", "NP-AFP cases"] + list(TARGETS)
ind = ind[cols].round(1)
ind[["population_under15", "AFP cases", "NP-AFP cases"]] = ind[["population_under15", "AFP cases", "NP-AFP cases"]].astype(int)
ind.to_csv("outputs/indicators_by_zone.csv", index=False)

# ---- Scorecard chart -------------------------------------------------------
names = list(TARGETS)
values = ind[names].to_numpy()
met = (values >= [TARGETS[n][0] for n in names]).astype(int)
fig, ax = plt.subplots(figsize=(11, 4.8))
ax.imshow(met, cmap=ListedColormap(["#F4B6B0", "#B7DFB9"]), aspect="auto", vmin=0, vmax=1)
for i in range(values.shape[0]):
    for j in range(values.shape[1]):
        txt = f"{values[i, j]:.1f}" if j == 0 else f"{values[i, j]:.0f}%"
        ax.text(j, i, txt, ha="center", va="center", fontsize=11,
                fontweight="bold" if ind.zone[i] == "Region total" else "normal")
ax.set_xticks(range(len(names)),
              [f"{n}\n(target ≥{TARGETS[n][0]:g}{'' if TARGETS[n][1] != '%' else '%'})" for n in names],
              fontsize=9)
ax.set_yticks(range(len(ind)), ind["zone"])
ax.axhline(len(ind) - 1.5, color="black", lw=1)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("AFP surveillance performance scorecard, 2025 (synthetic data)\n"
             "Green = target met · Red = below target", fontsize=12, loc="left")
plt.tight_layout()
plt.savefig("outputs/afp_scorecard.png", dpi=150)

# ---- Summary report --------------------------------------------------------
zones_only = ind[ind.zone != "Region total"]
lines = ["# AFP surveillance performance summary (synthetic data)", "",
         "| Indicator | Region | Target | Zones below target |", "|---|---|---|---|"]
for n in names:
    tgt = TARGETS[n][0]
    below = zones_only.loc[zones_only[n] < tgt, "zone"].tolist()
    reg = ind.loc[ind.zone == "Region total", n].iloc[0]
    unit = "" if n == "NP-AFP rate" else "%"
    lines.append(f"| {n} | {reg:.1f}{unit} | ≥{tgt:g}{unit} | {', '.join(below) or 'None'} |")
lines += ["", "## Recommended actions",
          "- Zones below the NP-AFP rate target: run active case search in priority health facilities and refresh community-based surveillance.",
          "- Zones below the stool adequacy or timeliness targets: review delays case by case, retrain focal persons and check specimen transport.",
          "- Share this scorecard at monthly surveillance review meetings and track progress against each target."]
Path("outputs/summary_report.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
