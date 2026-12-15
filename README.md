# Agro360 AI v5.0 — Final Snapdragon Edition

Local seed-to-sale decision support prototype. v5 adds a **Snapdragon evidence** workspace, bundled historical Maize data and one-day mandi snapshot, optional ONNX Runtime CPU inference for Ridge workflows, and reproducible comparison with recorded cloud NPU outputs. Existing farm, nutrient and marketplace data are preserved during upgrade.

## Run on Windows

Existing installation: stop the server with Ctrl+C, extract the upgrade ZIP, double-click `APPLY_V5_UPGRADE.bat`. Start from the original project folder using `.venv\Scripts\python.exe app.py --open`. Refresh Chrome with Ctrl+F5. No API token required for the benchmark page. ONNX packages were previously installed on the user's laptop.

Fresh installation: create a Python 3.12 virtual environment, install `requirements.txt`, optionally `requirements-onnx.txt`, then run `python app.py --open`. The app listens only on localhost port 8766. Use `python -m unittest discover -s tests -v` for regression tests. No account or hardware required for local demo; weather API requires internet.

## Demonstration order

1. My farm today: fill demo or use existing profile, generate seven-day guidance.
2. Crop analyzer: estimate water and growth stage, review nutrient targets.
3. Snapdragon evidence: run local Maize evaluation, compare recorded NPU outputs, transfer historical yield scenario to crop mix. Load reported tomato price and transfer that assumption too.
4. Mixed-crop planner: optimize within budget, land and water constraints; review downside scenario.
5. Harvest & profit, buyer marketplace: demonstrate simulated reservations.

## Verified and remaining

See `SNAPDRAGON.md`, `evidence/README.md` and `TEST_RESULTS_V5.md`. Real-data Maize holdout validated on cloud NPU (five records); price NPU model trained on synthetic data. Real market snapshot supports comparison, not historical forecasting. The full app remains local CPU, and the optional local ONNX path needs verification on the user's machine. Hardware/sensor integration is future work. No actual irrigation, fertilizer dosing, buyers or payments. Estimates are not agronomic instructions or guaranteed returns.

## Repository hygiene

Do not commit `.venv`, local databases, backups, credentials, farm details or cloud tokens. The bundled government data and benchmark screenshots are user-supplied; check source redistribution terms and screenshot permissions before making a repository public. Use a private repository initially. Submission rules and actual final upload are separate tasks.

---

## Archived v1–v4 documentation

The following material describes earlier releases; historical statements about pending NPU tests are superseded by the v5 evidence above.

# Agro360 AI — Seed-to-Sale Intelligence

Snapdragon Global Hackathon 2026 | Smart Agriculture & Crop Management

**Version 0.1: local functional software prototype.** No sensors, drones, or additional hardware required. The application uses actual local ML inference, but crop/yield training data and bundled market history are synthetic. Do not use this prototype to make farm investment, irrigation, pesticide or clinical decisions. No real buyers, orders or payments are connected. Snapdragon NPU optimization is not implemented or verified.

## Run on Windows
1. Install Python 3.11 or 3.12 (64-bit), with PATH enabled. Download from python.org.
2. Extract the ZIP. Open `Agro360-AI` and inspect `start_windows.bat` in Notepad if desired; it creates a virtual environment, installs NumPy/scikit-learn and launches the local server.
3. Double-click `start_windows.bat`. Internet is required for initial dependency installation. Keep the terminal open.
4. Open http://127.0.0.1:8766. No account, API key or external hardware required for offline demo.

Manual equivalent (Command Prompt):
```
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py --open
```
Mac/Linux: `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements.txt`, `python app.py --open`.

## Demonstration workflow (3–4 minutes)
- Overview: show the data provenance and local model report.
- Crop planner: default 5-acre scenario, compare crops; show budget/water flags and transfer a selected crop to profit calculator.
- Cultivation alerts: use illustrative inputs; high humidity and rain trigger a scouting message. Optional live model forecast from Open-Meteo via coordinates. No farm-wide satellite or plant-level diagnosis is implemented.
- Market forecast: run default synthetic series; show the 7-day forecast and chronological holdout MAE against last-price baseline. Import actual single-market history to evaluate independently.
- Harvest & profit: adjust loss, cost and selling price; inspect break-even and downside scenario.
- Marketplace: create a 1,000 kg Tomato listing, minimum price ₹20/kg, harvest date within 60 days. Find compatible fictional buyers. The ₹27/kg food processor with ₹1.50/kg transport has higher net proceeds per kg than the ₹28/kg retailer with ₹4.50/kg transport. Reserve some quantity; available stock and buyer demand decrease persistently. Post your own fictional buyer demand to test filtering.

## Models and data
- Crop random forest classifier: 960 generated samples across Tomato, Onion, Groundnut, Maize. Seasonal water, rainfall, temperature and pH ranges are illustrative assumptions. Class weights are not agronomic probabilities. Constraints are explicit rules. Model rank prioritizes absence of constraint flags, then classification weight, then scenario profit. The model does not optimize a mixed-crop portfolio or use real future prices in crop planning.
- Yield random forest regression: same generated scenario count, crop ID, temperature, water and user-reported stress assumption. Holdout performance is a software sanity check, not evidence of field accuracy. Model should be replaced or retrained using permissioned real regional crop records.
- Market price ridge regression: 7 lagged daily prices plus weekly features; train/test split in chronological order. Holdout MAE is one-step, future predictions are recursive for 1–14 days. Default 84 observations are synthetic. Imported data is user supplied and not independently verified. No current live mandi prices are bundled. Input CSV requires date,price columns, one crop/market, consecutive days, at least 30 records, INR/kg. Convert INR/quintal to INR/kg by dividing by 100 before importing. See `data/example_prices.csv` (synthetic format example). Do not assume a forecast outperforms the baseline.
- Risk alerts: transparent heuristic conditions, not a trained disease classifier. Water balance is a rough estimate based on user-supplied crop coefficient, ET0, effective rainfall assumption and efficiency; no soil water storage, local agronomic validation, fertilizer or pesticide dosage recommendations.
- Profit: arithmetic with explicit input costs and losses. ±20% price scenarios are not confidence intervals.
- Marketplace: deterministic constrained ranking by net proceeds/kg, not ML. No external buyers, user authentication, logistics, legal contracts, real transactions, or payment gateway. Local SQLite reservations are atomic and reduce both quantities. Database file generated at first run; deleting `data/market.sqlite3` while server is stopped resets demo data.

## Data sources for next iteration
- AGMARKNET: https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi — source for real prices, not downloaded in this version.
- Open-Meteo: https://open-meteo.com/ — optional runtime forecast, internet required. Read and comply with provider terms for production use.
- TNAU Agritech: https://agritech.tnau.ac.in/ — recommended source for validating local cultivation advice.
- e-NAM: https://www.enam.gov.in/ — complementary market resource; no integration in current version.
- Qualcomm AI Hub: https://aihub.qualcomm.com/ — candidate model optimization resource. Current scikit-learn models use CPU; do not claim NPU inference. Verify Windows ARM Python dependencies and target hardware, evaluate ONNX export and compatible runtime before submission.

## Architecture
Browser HTML/CSS/JS → loopback Python HTTP API → scikit-learn inference / deterministic business rules → local SQLite. External network only when user explicitly requests weather. No authentication: local single-user demonstration, not for public hosting. Avoid entering personal or confidential farmer records.

## Testing
`python -m unittest discover -s tests -v` — nine automated tests covering crop constraints, price forecast/import, risk, profit, input validation and reservation logic. JS syntax checked; full browser test blocked in build environment. Verify locally. Weather live retrieval not verified because external data requests were blocked.

## Submission
Publish source on GitHub after reviewing it and removing any local data or secrets; add team/mentor details; record real screen capture; test on Snapdragon-powered PC; check exact Unstop upload form. Project matches supplied theme; software-only organizer acceptance not independently confirmed. No submission made. Final deadline supplied: 20 December 2026, 11:19 PM IST.

## v2.0 — crop maintenance upgrade (15 December 2026)

New navigation: **Crop analyzer**, **Sensor readiness**. Existing crop planning, price models, weather, profit and local marketplace remain available. The ET0/weather decimal validation bug is fixed. No new Python packages are required.

### Upgrade the existing Windows installation
1. Stop the running server with Ctrl+C in Command Prompt. Back up the existing Agro360-AI folder (including `data/market.sqlite3` if present).
2. Extract `Agro360_AI_v2_Upgrade.zip` directly into the existing Agro360-AI folder; accept replacement of `app.py`, `static/index.html`, `static/app.js`, and `README.md`. It also adds `maintenance.py`, `tests/test_maintenance.py` and `SENSOR_ROADMAP.md`. Do not delete `.venv` or `data`.
3. From the same folder run `.venv\Scripts\python.exe app.py --open`. No reinstall needed. Refresh the browser with Ctrl+F5.
4. Open Crop analyzer, choose crop, date, duration and observed stage. Fetch forecast if desired or use clearly labeled manual values. Press Analyze crop & water. For fertilizer testing, click Load labeled demo then Calculate remaining nutrients; replace example values with approved crop-specific fertilizer targets before real use.
5. Open Sensor readiness, Load simulated zones, then Analyze zone readings. This is a working simulation / import interface, not connected hardware.

### Methods and boundaries
- Stage: approximate fraction of user-entered season duration, with an observed-stage override. Default season lengths are demo assumptions, not variety-specific harvest guarantees.
- Water: FAO training manual chapter 3 table 8 stage-average Kc; crop ET = ET0 × Kc. Effective rain is assumed 70% capped at crop ET; gross deficit divided by irrigation efficiency. No soil storage or root-zone balance; verify in the field. Forecasts are not measurements. Source: https://www.fao.org/4/s2022e/s2022e07.htm
- Fertilizer: the user enters locally approved seasonal N, P2O5, K2O fertilizer targets, in kg/ha or kg/acre, and nutrient amounts already applied in kg across the whole plot. The app converts to remaining nutrient and equivalent single-primary-nutrient product mass using the label grade. It does not derive fertilizer targets from raw soil NPK values. Mixed formulations need separate accounting. Consult TNAU / local extension: https://agritech.tnau.ac.in/ . Demo targets are fictional and not an agronomic recommendation.
- Maintenance screening and nutrient calculations are rules and arithmetic, not new ML models. Earlier ML models still use synthetic training data; real agricultural validation and NPU testing remain pending.
- Sensor preview accepts timestamped zone readings, validates ranges and warns about stale timestamps and moisture thresholds. No real sensor, MQTT, remote gateway, pump or dosing control is implemented. See SENSOR_ROADMAP.md.

## v3.0 — My farm today

Save one local farm profile, then reopen the application to retrieve the weather automatically and generate a seven-day forecast-based water scenario and daily maintenance guidance. The page refreshes hourly while open; it is not a background monitoring service. Village search (Open-Meteo geocoding, India) and browser GPS are optional and require network/location permission as applicable. Confirm coordinates; no actual soil readings are inferred. A same-day cached forecast can be displayed with an explicit warning if refresh fails; no invented live readings are substituted. Optional field observations expire after the day. The new daily dashboard supports selected Tamil labels and translated core maintenance advice, not full-app localization.

The saved nutrient plan uses reviewed seasonal N/P2O5/K2O fertilizer targets and whole-plot applied totals. Text extraction accepts explicit labeled lines such as `Fertilizer N: 100 kg/ha`, `Fertilizer P2O5: 50 kg/ha`, `Fertilizer K2O: 50 kg/ha`. It is a conservative text parser, not scanned-card OCR; raw soil NPK values are deliberately not interpreted as fertilizer targets. No automatic dose schedule is prescribed. Changing crop, planting date, coordinates or plot area resets the saved plan and observations. Farm settings live in `data/farm.sqlite3`, separate from marketplace data. Back up both before upgrades and do not publish these DBs to GitHub.

Real market data: use the existing consecutive daily CSV importer (`date,price` in INR/kg, >=30 days, one crop/market/variety). Source: https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi. Convert INR/quintal to INR/kg when applicable. Do not fabricate missing days. The bundled data remain synthetic and no live market API or real trained farm dataset is included. Weather source: https://open-meteo.com/en/docs . Forecast outputs are estimates, not measurements. No NPU claim.

### Upgrade existing Windows installation

1. Stop all Agro360 servers (Ctrl+C in their Command Prompt windows). Keep the existing folder and data.
2. Extract the v3 upgrade ZIP. Run `APPLY_V3_UPGRADE.bat` from its extracted folder if the original project is in `%USERPROFILE%\Downloads\Agro360_AI_Source\Agro360-AI`. The script refuses to proceed if ports 8766 or 8767 are occupied; backs up changed code; copies only the listed files. It does not install dependencies or modify `data` or `.venv`.
3. Alternatively copy the upgrade files (except the two upgrade helper scripts) into the original project folder after a backup, merging static/tests and replacing matching files.
4. From original project directory, run `.venv\Scripts\python.exe app.py --open`. Look for `Agro360 AI v3.0 at http://127.0.0.1:8766`; Ctrl+F5 in browser.
5. Open My farm today, click Fill demo inputs, then Save farm & generate guidance. Reopen page to verify saved profile. Use only labeled demo nutrient values for testing.

See TEST_RESULTS_V3.md for what was and was not verified.

## Version 4.0 — evidence and resource-constrained planning

V4 retains V3's farm profile, live Open-Meteo forecast, maintenance and local marketplace. This is a software prototype, not certified advice or a production marketplace.

**Upgrade:** stop all Agro360 servers (Ctrl+C), extract the v4 upgrade ZIP fully, double-click `APPLY_V4_UPGRADE.bat` inside the extracted folder. The script checks ports 8766/8767, backs up overwritten code and existing SQLite files, and preserves the original data and Python environment. On first start, the app adds an optional `min_net` listing field to the market database; existing rows are preserved. Start as usual from the original project directory using `.venv\Scripts\python.exe app.py --open`. Refresh Chrome with Ctrl+F5.

### Market & yield data
- Official AGMARKNET snapshot retrieval: user supplies their own data.gov.in API key, state, district and crop. The key is sent only to the official API and not saved by the app. The snapshot is up to 100 reported wholesale records, not a daily history or guaranteed current farmgate offer. Live service requires user-side testing.
- Historical CSV: filter to exact state/district/market/commodity/variety/grade. Input unit explicitly selected. Requires at least 30 consecutive dates in the most recent contiguous run for forecasting. No fabricated dates or conflicting duplicate prices. Old history forecasts immediately after the last date, not necessarily today. Chronological one-step holdout compared to naive last price.
- District yield history: area hectares, production tonnes; compute kg/acre and fit a regularized annual trend on at least eight unique matching years. Compare fixed chronological holdout against last training observation. District averages do not predict a particular farm.
- Optional examples `data_examples/DEMO_mandi.csv` and `DEMO_yield.csv` are **synthetic** import fixtures. For the former, select Tamil Nadu, Erode, Demo market, Tomato, Demo, FAQ and ₹/quintal. For the latter select Tamil Nadu, Erode, Tomato, Rabi. Source label must be `Synthetic demo fixture`. Replace with real data before reporting real-world accuracy.
- Official sources: https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi ; https://data.gov.in/apis/9ef84268-d588-465a-a308-a864a43d0070 ; https://data.desagri.gov.in/website/crops-report-district-level-web ; https://data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0 . Full source data was not downloaded in this environment; verify data licenses and units. Do not claim real dataset model validation until completed.

### Mixed-crop planner
Editable yield, price, cost, selling cost and water requirement per acre. Linear optimization maximizes surplus in a chosen price-decline scenario, subject to land, budget, total water and max crop share. May recommend idle land. Allocation rounded down to 0.01 acre. Verify agronomic feasibility and costs; no guaranteed profits. Import results can explicitly be transferred as editable assumptions. The original RF crop classifier remains synthetic-trained. Marketplace listings can now optionally specify minimum net ₹/kg after transport, in addition to gross minimum price. No real bookings.

### Accessibility / Snapdragon
Voice reads daily guidance using the browser's available device speech synthesis voices; Tamil speech requires a Tamil voice. Translation is still partial. Soil Health Card OCR and real sensors are not implemented. See `SNAPDRAGON.md` for optional export/runtime verification (not yet executed). Main application remains CPU-based.
