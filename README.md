# AFP Surveillance Performance Indicators (Python)

A Python tool that calculates the main **Acute Flaccid Paralysis (AFP) surveillance indicators** by zone from an AFP case list. It produces a colour-coded scorecard, an indicator table and a short summary for surveillance review meetings.

> ⚠️ **All data in this repository are synthetic (simulated).** They do not describe any real cases, places or people.

## Indicators calculated

| Indicator | Definition | Target used |
|---|---|---|
| NP-AFP rate | Non-polio AFP cases per 100,000 children under 15 years, per year | ≥ 2 |
| Stool adequacy | Two specimens ≥ 24 h apart, within 14 days of onset, arriving in good condition | ≥ 80% |
| Notified ≤ 7 days | Cases notified within 7 days of paralysis onset | ≥ 80% |
| Investigated ≤ 48 h | Cases investigated within 48 hours of notification | ≥ 80% |
| Arrived at lab ≤ 3 days | Specimens reaching the laboratory within 3 days of collection | ≥ 80% |
| Lab result ≤ 14 days | Results available within 14 days of receipt in the laboratory | ≥ 80% |

Targets can be changed in the `TARGETS` setting at the top of `afp_indicators.py` to match national or regional standards.

![AFP scorecard](outputs/afp_scorecard.png)

## How to run

```bash
pip install -r requirements.txt
python generate_synthetic_data.py   # optional: recreate the demo data
python afp_indicators.py            # calculate indicators and draw the scorecard
```

To use your own data, keep the same column names as `data/afp_cases_synthetic.csv` and put your under-15 populations in `data/population_synthetic.csv`. If the data cover only part of the year, set `YEAR_FRACTION` (for example `0.5` for six months) so that the NP-AFP rate is annualized.

## Outputs

| File | Description |
|---|---|
| `outputs/afp_scorecard.png` | Scorecard of all indicators by zone, green when the target is met |
| `outputs/indicators_by_zone.csv` | Indicator values by zone and for the region |
| `outputs/summary_report.md` | Indicators against targets, zones below target and recommended actions |

## Author

**Bizuayhu Shimekaw Tedelaye**, MPH. Public health epidemiologist working on polio and VPD surveillance, outbreak response and health emergency preparedness.

## License

MIT
