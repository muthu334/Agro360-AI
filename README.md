# Agro360 AI v6.0
## Smart Agriculture & Crop Management

Plan a crop, check daily field priorities, estimate saleable harvest and compare simulated buyers by net proceeds after transport. The prototype runs locally on one computer. The marketplace is a simulation. It sends no orders, payments or external messages.

**Windows validation** · [44 of 44 tests passed](TEST_RESULTS_V6.md) on 18 December 2026, including ONNX Runtime CPU.

## Run on Windows
Extract the ZIP. In the folder containing app.py, use Python 3.12 and Command Prompt.

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py --open
```

For optional local ONNX CPU inference, install requirements-onnx.txt with the same Python interpreter. Run the tests with `.venv\Scripts\python.exe -m unittest discover -s tests -v`. The local URL is http://127.0.0.1:8766. Only run on a trusted computer. Internet is needed to install packages and retrieve forecasts. The local marketplace and saved benchmark work without an account.

## Demonstration

1. In My farm today, save a demo profile or use an existing profile. The app reuses location, acreage, crop, dates and irrigation efficiency where applicable. It checks forecast availability, field alerts, approaching maturity and eligible offers. Daily guidance refreshes hourly on the daily page. Local buyer data refreshes every minute on the daily or market page while visible. No background service is installed.
2. Compare crops using seasonal assumptions. The first crop with no constraint warnings fills Harvest & profit. The mixed planner suggests the largest positive allocation and offers per-crop review buttons. If a scenario has no eligible crop, prior harvest inputs remain unchanged. Review the source label. Manual edits take priority during this session.
3. Under Harvest & profit, review the figures and calculate economics. Automatic selling cost multiplies saleable quantity by an editable example rate. Manual mode uses total costs. Example inputs for Tomato are 3 acres, 9,000 kg/acre, ₹27.50/kg, ₹75,000/acre cultivation, 5% loss and ₹1.50/kg selling. This gives 25,650 kg, ₹38,475 selling costs and ₹4,41,900 estimated surplus.
4. Review the unpublished marketplace draft. The saved profile provides a projected date for the same crop only. Enter a date if unknown or past. Confirm actual stock before publishing. Duplicate listings can double-count physical stock. Data edits and drafts are session-only until explicitly saved or posted.
5. Compare simulated demand before publishing. For a demo with a ₹25/kg gross floor, enter two Tomato buyer requirements with deadlines on or after the harvest. Use ₹26 less ₹1 transport and ₹28 less ₹4. The ₹25 net offer ranks above ₹24. A ₹25 minimum net filter excludes the second offer. The ranking considers transport only. It does not subtract the harvest planner’s selling expenses a second time. Offers require at least 1 kg. Publish and reserve only with the relevant buttons.
6. In Snapdragon evidence, compare local Ridge evaluation with recorded Qualcomm AI Hub results. The two exported models were profiled separately on a cloud Snapdragon X Elite. The full app runs on CPU. No local NPU performance or energy claim is made.

## Evidence and boundaries

The Erode maize year-only Ridge model used 14 district records for training and underestimated all five test years. Recorded NPU MAE was 610.99 kg/acre versus 856.20 for the historical baseline. The projection is for 2023–24. The AGMARKNET snapshot covers one day. Crop planner Random Forest models and default price histories use synthetic examples. Resource optimization uses linear programming. Matching, water and nutrient calculations use rules. No physical sensors, automatic dosing, real buyer discovery or guaranteed field results. Verify data permissions and remove secrets before sharing. See [benchmark notes](SNAPDRAGON.md), [data provenance](evidence/README.md) and [test notes](TEST_RESULTS_V6.md).
