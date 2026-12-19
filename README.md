# Agro360 AI v6.1

**Smart Agriculture & Crop Management · Snapdragon Global Hackathon 2026**

[Presentation PDF](docs/Agro360_AI.pdf) · [Download the captioned walkthrough (1 min 52 sec)](https://raw.githubusercontent.com/muthu334/Agro360-AI/main/docs/Agro360_demo.mp4) · [Disease watch and tests](SCOUTING.md)

Muthu Palaniappan M, Bannari Amman Institute of Technology

A tomato buyer offers ₹28/kg. Another offers ₹26/kg. Which one pays the farmer more? With transport costs of ₹4/kg and ₹1/kg respectively, **the ₹26 offer leaves the farmer ₹1 more per kg**.

Agro360 AI connects crop planning, daily field checks, harvest estimates and buyer comparison in one local application. Farmers can follow a plan from acreage to saleable kilograms and see how costs change the decision.

[Run on Windows](#run-on-windows) · [Try the demo](#try-the-demo) · [Snapdragon results](#snapdragon-results) · [51 of 51 Windows tests passed](#verification)

The dashboard runs on the **local CPU**. Qualcomm AI Hub profiled two exported models on a cloud Snapdragon X Elite. Buyers and reservations are simulated. No orders, payments or messages leave the app.

## Three decisions to watch in the demo

- **00:08 · What fits the water budget?** Reducing the available water from 12 to 8 million litres changes the five-acre plan. The second plan leaves 1.28 acres unused.
- **00:24 · When should I inspect tomato leaves?** With a saved location, **My farm today** checks up to seven forecast days and refreshes hourly while the daily page is open. **Cultivation alerts** lets a reviewer change the weather offline and see the inspection priority and water estimate change.
- **00:56 · Which buyer qualifies?** A simulated offer leaves ₹28/kg after transport. A ₹29/kg minimum excludes it. A ₹27/kg minimum brings it back. For 10,000 kg the estimated proceeds are ₹2,80,000.

**Where the weather comes from.** Open-Meteo supplies forecast temperature, precipitation, humidity and reference evapotranspiration. The dashboard uses peak humidity and daily precipitation to flag inspection days. Temperature can trigger a separate heat alert. [A proposed field station](SENSOR_ROADMAP.md) would compare forecasts with local measurements. No physical station is connected.

## What the farmer can do

| Decision | How Agro360 helps |
| --- | --- |
| What needs attention today? | Reuses the saved farm profile to show forecast-based water estimates, crop age, field checks and approaching maturity. |
| When should I inspect leaves? | The v6.1 disease watch uses a shared weather rule, crop-specific symptom guides and today’s leaf-spot report. |
| What can I grow within my budget? | Compares crops and uses linear programming to allocate land under budget, water and crop-share limits. Land can remain unused. |
| How much can I sell? | Transfers eligible crop estimates to the harvest planner, applies harvest losses and calculates selling costs per saleable kg or from a manual total. |
| What if the price changes? | Shows estimated surplus, break-even price and scenarios with prices 20% lower or higher. |
| Which buyer fits my harvest? | Checks crop, stock, deadlines and price limits, then ranks offers by price after seller transport. |

## Inside the app

| Harvest & profit | Buyer marketplace |
| --- | --- |
| ![Five-acre tomato plan with 39,904.75 kg saleable and ₹59,857.13 estimated selling cost](docs/images/harvest.webp) | ![Local wholesaler at ₹24.50/kg and Chennai Supermarket at ₹24/kg after transport](docs/images/buyers.webp) |
| The planner labels the source of the yield estimate. The farmer can edit the selling rate. | The wholesaler offers ₹25/kg and the supermarket offers ₹28/kg. After transport, the wholesaler pays ₹0.50/kg more. |

## Run on Windows

Install Python 3.12, extract the full repository ZIP and open Command Prompt in the folder containing `app.py`. Run each line separately.

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py --open
```

Open [127.0.0.1:8766](http://127.0.0.1:8766) if the browser does not open automatically. Keep Command Prompt open while using the app. Press **Ctrl+C** there to stop the server. To restart, run the last command again.

Use a trusted computer. Package installation and live weather forecasts require internet access. The simulated marketplace and recorded benchmark run locally without a cloud account or field hardware.

## Try the demo

### Check the disease watch

To reproduce the screenshots offline, open **Cultivation alerts** and select Tomato. Enter 5 acres, 31 °C maximum temperature, 4.21 mm/day reference ET0, 1.1 crop coefficient and 0.8 irrigation efficiency. Keep these inputs fixed.

1. Enter **84% maximum humidity and 5 mm rain**. Click **Screen conditions**. Expect **Inspect** and an illustrative water estimate of **28,606 L**.
2. Change humidity to **60%** and rain to **0 mm**. Click **Screen conditions** again. Expect **Routine** and **1,17,131 L**.
3. For a separate heat check, raise the temperature to **35 °C**. The heat alert appears while the dry-day disease watch remains routine.

Rain lowers the estimated water deficit. Humidity affects the scouting flag. The water calculation assumes 70% effective rainfall and omits soil storage. The figures are examples for comparing scenarios.

#### Tomato scouting comparison on Windows

| 84% peak humidity and 5 mm rain | 60% peak humidity and 0 mm rain |
| --- | --- |
| ![Inspect, 1 of 1 flagged](docs/images/watch-wet.webp) | ![Routine, 0 of 1 flagged](docs/images/watch-dry.webp) |

The crop guide stays on early blight in both cases. The weather changes the inspection priority. Neither result establishes whether plants have the disease.

### 1. Transfer a crop plan

Save a tomato profile in **My farm today**. In **Crop planner**, compare crops and open **Harvest & profit**. The first crop without constraint warnings supplies the estimates. Check the source label and adjust the figures using farm records. Manual edits take priority for the session.

### 2. Check the harvest calculation

For a reproducible example, enter **3 acres** of tomato at **9,000 kg/acre**, **5% loss**, **₹27.50/kg** sale price and **₹75,000/acre** cultivation cost. Select **Automatic · per kg**, enter **₹1.50/kg** and click **Calculate economics**.

| Result | Calculation | Expected value |
| --- | --- | ---: |
| Saleable harvest | 3 × 9,000 × 0.95 | 25,650 kg |
| Revenue | 25,650 × ₹27.50 | ₹7,05,375 |
| Selling cost | 25,650 × ₹1.50 | ₹38,475 |
| Estimated surplus | ₹7,05,375 − ₹2,25,000 cultivation − ₹38,475 selling | **₹4,41,900** |

The selling rate is illustrative. Any omitted expenses will reduce the surplus.

### 3. Compare offers without reserving stock

Click **Create harvest listing**. Check the projected harvest date and quantity in the unpublished draft. Set the gross minimum to **₹25/kg**. Post two simulated tomato demands for 1,500 kg each, both due on or after harvest.

| Example buyer | Offer/kg | Seller transport/kg | Net/kg | Proceeds for 1,500 kg |
| --- | ---: | ---: | ---: | ---: |
| Nearby processor | ₹26 | ₹1 | **₹25** | ₹37,500 |
| Distant retailer | ₹28 | ₹4 | ₹24 | ₹36,000 |

Set **Minimum net price after transport** to ₹25/kg. Of these two offers, only the processor qualifies. Existing demo demand may also appear. The preview leaves stock unchanged. Publishing and reserving each require a separate click.

Buyer proceeds deduct transport only. The harvest planner calculates surplus separately. If your selling rate includes transport, avoid counting it twice. Confirm stock before publishing because duplicate listings can count the same harvest twice.

## System architecture

![The browser connects to a local Python server for daily guidance, crop planning, harvest estimates and buyer matching. SQLite stores farm and marketplace data.](docs/images/architecture.png)

**Technology stack** — Python 3.12, SQLite, NumPy, scikit-learn, SciPy, HTML, CSS and JavaScript. Optional ONNX Runtime runs selected models on CPU and checks results against scikit-learn. The app falls back to scikit-learn when needed.

## Snapdragon results

Qualcomm AI Hub profiled two Ridge models on a **Snapdragon X Elite CRD** using the QNN execution provider on 15 December 2026. Version 6 reuses the recorded v5 profiles. The figures measure individual model inference. They do not establish whole-app latency, CPU speedup or energy savings.

| Recorded cloud profile | Median inference | Minimum inference | Estimated peak inference memory |
| --- | ---: | ---: | ---: |
| [Erode maize yield](evidence/maize_metrics.webp) | 36 µs | 32 µs | 1 MB |
| [Tomato price demonstration](evidence/price_metrics.webp) | 37 µs | 32 µs | 1 MB |

**Maize evaluation.** The year-only model used 14 historical district records for training and five for evaluation. Mean absolute error was 856.20 kg/acre for the historical baseline, 611.06 for local scikit-learn and 610.99 for recorded NPU predictions. The recorded model reduced error by **28.64% against the historical baseline**. It underestimated every held-out year. Five years are too few to establish performance on individual farms.

The price profile used synthetic history and random inputs. It demonstrates model execution only. See [benchmark methods, placement and cloud jobs](SNAPDRAGON.md).

## Verification

**Windows, 19 December 2026.** All 51 v6.1 tests passed in 1.028 seconds, including the ONNX Runtime CPU test. The separate development run passed 50 tests and skipped one optional ONNX test. [Verification notes](SCOUTING.md)

The v6.0 [Windows test run on 18 December 2026](TEST_RESULTS_V6.md) passed **44 of 44 tests**, including ONNX Runtime CPU, buyer deadlines, minimum net prices, partial reservations and overbooking checks.

To include the optional ONNX test, run these commands from the project folder after the initial installation.

```bat
.venv\Scripts\python.exe -m pip install -r requirements-onnx.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Data and limitations

- **Historical data.** The Erode maize dataset contains 19 Kharif records. The refitted projection covers 2023–24. The Tamil Nadu AGMARKNET snapshot contains 4,904 rows from 15 December 2026, a single market day. See [sources and unit conversions](evidence/README.md).
- **Illustrative estimates.** The crop planner uses Random Forest models trained on synthetic examples. Default price histories are synthetic. Water and nutrient guidance uses rules and user inputs. Verify estimates against local records and soil tests.
- **Field integration.** The prototype accepts simulated or imported sensor readings. The [hardware roadmap](SENSOR_ROADMAP.md) covers calibrated soil moisture probes, rainfall measurements and irrigation flow meters. No physical sensors or automatic dosing are connected.

[Project repository](https://github.com/muthu334/Agro360-AI) · Maintained by [@muthu334](https://github.com/muthu334)
