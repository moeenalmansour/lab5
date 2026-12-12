"""Lab 5: build deliberately shifted requests and an Evidently drift report.

Reference = the training data (data/churn_v1.csv).
Current   = the same customers, shifted: shorter tenure, higher bills,
            more support calls, more fiber. This mimics a change in who
            is calling the API.
Run from the project root:  python drift/make_drift_report.py [--send]
"""
import json
import sys
import urllib.request

import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

URL = "http://127.0.0.1/predict"
FEATURES = ["tenure_months", "monthly_charges", "contract", "internet_service", "support_calls"]

reference = pd.read_csv("data/churn_v1.csv")[FEATURES]

current = reference.sample(600, random_state=7).reset_index(drop=True)
current["tenure_months"] = (current["tenure_months"] * 0.4).round().astype(int)
current["monthly_charges"] = (current["monthly_charges"] * 1.4).clip(upper=130).round(2)
current["support_calls"] = (current["support_calls"] + 2).clip(upper=6)
current.loc[current.sample(frac=0.6, random_state=7).index, "internet_service"] = "fiber"
current.to_csv("drift/shifted_requests.csv", index=False)

report = Report([DataDriftPreset()])
result = report.run(current_data=current, reference_data=reference)
result.save_html("drift/drift_report.html")
print("Saved drift/drift_report.html and drift/shifted_requests.csv")

if "--send" in sys.argv:
    sent = 0
    for row in current.to_dict(orient="records"):
        req = urllib.request.Request(
            URL, data=json.dumps(row).encode(), headers={"Content-Type": "application/json"}
        )
        try:
            urllib.request.urlopen(req, timeout=5).read()
            sent += 1
        except Exception as exc:  # keep going if one request fails
            print("request failed:", exc)
    print(f"Sent {sent} shifted requests to {URL}")
