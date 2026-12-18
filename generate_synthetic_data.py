"""Generate SYNTHETIC AFP surveillance data for demonstration.
No real cases, places or people are used."""
import numpy as np, pandas as pd

rng = np.random.default_rng(2025)
zones = pd.DataFrame({
    "zone": [f"Zone {i}" for i in range(1, 7)],
    "population_under15": [412000, 286000, 235000, 198000, 167000, 121000],
    # how strong surveillance is in each zone (affects detection and timeliness)
    "_strength": [1.15, 1.0, 0.9, 0.75, 0.6, 1.05],
})
rows = []
case_no = 0
for _, z in zones.iterrows():
    expected = z.population_under15 / 1e5 * 2.4 * z._strength   # cases detected in a year
    for _ in range(int(round(expected))):
        case_no += 1
        onset = pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(rng.integers(0, 365)))
        notify_delay = int(rng.gamma(2.0, 2.4 / z._strength))
        invest_delay = int(rng.choice([0, 1, 2, 3, 4], p=[.35, .3, .2, .1, .05]))
        notified = onset + pd.Timedelta(days=notify_delay)
        investigated = notified + pd.Timedelta(days=invest_delay)
        s1 = investigated + pd.Timedelta(days=int(rng.choice([0, 1, 2], p=[.6, .3, .1])))
        s2 = s1 + pd.Timedelta(days=int(rng.choice([1, 2], p=[.85, .15])))
        lab_days = int(rng.choice([1, 2, 3, 4, 5, 6], p=[.25, .3, .2, .12, .08, .05]))
        received = s2 + pd.Timedelta(days=lab_days)
        result = received + pd.Timedelta(days=int(rng.integers(5, 18)))
        rows.append({
            "epid_number": f"ETH-ZN-25-{case_no:03d}",
            "zone": z.zone,
            "age_years": int(rng.integers(0, 15)),
            "sex": rng.choice(["Male", "Female"]),
            "date_onset": onset.date(), "date_notified": notified.date(),
            "date_investigated": investigated.date(),
            "date_stool1": s1.date(), "date_stool2": s2.date(),
            "date_received_lab": received.date(),
            "specimen_condition": rng.choice(["Good", "Poor"], p=[.95, .05]),
            "date_lab_result": result.date(),
            "final_classification": "Non-polio AFP",
        })
pd.DataFrame(rows).to_csv("data/afp_cases_synthetic.csv", index=False)
zones.drop(columns="_strength").to_csv("data/population_synthetic.csv", index=False)
print(f"Synthetic data written: {len(rows)} AFP cases")
