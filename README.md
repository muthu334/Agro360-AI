# Agro360 AI 🌱

### AI-Powered Seed-to-Sale Agricultural Intelligence

**Snapdragon Global Hackathon 2026 | Version 5.0**

Agro360 AI is an intelligent agricultural decision-support platform designed to assist farmers throughout the agricultural lifecycle — from crop selection and cultivation to harvest planning and market analysis.

The platform combines machine learning, weather intelligence, historical agricultural data, resource optimization and verified Snapdragon NPU model execution.

## 1. Problem Statement

Farmers face several challenges:

- Uncertainty in crop selection and market prices.
- Inefficient utilization of water and fertilizers.
- Limited access to data-driven cultivation guidance.
- Difficulties in managing agricultural expenses.
- Uncertainty in expected yield and profitability.
- Limited access to suitable buyers.

Agro360 AI addresses these challenges through an integrated agricultural decision-support platform.

## 2. Key Features

| Module | Functionality |
|---|---|
| My Farm Today | Daily farm guidance and seven-day weather-based scenarios |
| Smart Crop Planner | Crop selection based on environmental and financial inputs |
| Crop Analyzer | Growth-stage analysis and water requirement estimation |
| Nutrient Management | Remaining fertilizer nutrient calculation |
| Sensor Readiness | Simulated agricultural zone monitoring |
| Market Intelligence | Historical price analysis and forecasting |
| Yield Prediction | Machine learning using historical district-level agricultural data |
| Mixed-Crop Optimization | Land, water and budget-constrained crop allocation |
| Harvest & Profit | Estimated revenue, expenses and profitability |
| Buyer Marketplace | Simulated buyer matching and reservations |
| Snapdragon Evidence | CPU and cloud NPU inference comparison |

## 3. System Architecture

```text
Farmer / User
      |
Agro360 AI Dashboard
      |
Python Application Backend
      |
      +-- Weather Intelligence
      +-- Machine Learning Models
      +-- Nutrient & Water Analysis
      +-- Crop Resource Optimization
      +-- Market Intelligence
      +-- Local SQLite Database
      |
ONNX Model Export
      |
Qualcomm AI Hub
      |
Snapdragon X Elite NPU Validation
```

## 4. Technology Stack

| Category | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python |
| Machine Learning | Scikit-learn |
| Algorithms | Random Forest, Ridge Regression |
| Optimization | Linear Programming |
| Numerical Computing | NumPy |
| Database | SQLite |
| Weather Intelligence | Open-Meteo API |
| Model Format | ONNX |
| Local AI Inference | ONNX Runtime CPU |
| Hardware Acceleration | Qualcomm Snapdragon X Elite NPU |
| Cloud Validation | Qualcomm AI Hub |
| Accessibility | Partial Tamil language support and browser voice assistance |

## 5. Real Agricultural Data Integration

### Historical Maize Yield

- Region: Erode, Tamil Nadu, India
- Season: Kharif
- Valid historical observations: 19
- Training observations: 14
- Chronological holdout observations: 5
- Evaluation metric: Mean Absolute Error (MAE)

The model analyzes historical district-level yield trends. Its results represent district-level scenarios rather than individual farm predictions.

### Agricultural Market Data

An official AGMARKNET mandi snapshot dated 15 December 2026 is included.

Reported tomato price: ₹27.50/kg.

This snapshot supports price comparison and scenario planning. A single-day observation is insufficient for historical market forecasting.

The separate tomato price forecasting demonstration uses synthetic historical data.

## 6. Snapdragon NPU Validation

Selected machine learning models were exported to ONNX and evaluated through Qualcomm AI Hub on Snapdragon X Elite hardware.

### Hardware Benchmark

| Metric | Maize Yield Model | Tomato Price Model |
|---|---:|---:|
| Minimum inference time | 32 µs | 32 µs |
| Median inference time | 36 µs | 37 µs |
| Estimated inference memory | 1 MB | 1 MB |
| Reported NPU entries | 4/4 | 3/3 |
| Dataset | Historical agricultural data | Synthetic data |
| Execution | Cloud Snapdragon NPU | Cloud Snapdragon NPU |

Target hardware: Snapdragon X Elite CRD

Runtime: Qualcomm QNN Execution Provider

### Maize Yield Model Evaluation

| Evaluation method | MAE (kg/acre) |
|---|---:|
| Naive historical baseline | 856.20 |
| CPU Ridge model | 611.06 |
| Snapdragon NPU model | 610.99 |

**Approximately 28.64% lower MAE compared with the historical baseline.**

Maximum CPU–NPU prediction difference: approximately 0.721 kg/acre.

The results demonstrate numerical consistency between CPU and NPU model execution on the evaluated records.

### Qualcomm AI Hub Job References

- Maize yield model: `jpejvl8v5`
- Tomato price model: `j5wj98l4g`

Local ONNX CPU inference was also successfully verified.

The complete web application currently runs on a local CPU. Snapdragon NPU execution has been verified for selected exported models through Qualcomm AI Hub, not for the entire application.

No CPU-to-NPU speedup or energy-saving claim has been established.

Additional evidence is available in [SNAPDRAGON.md](SNAPDRAGON.md) and [evidence](evidence/).

## 7. Mixed-Crop Optimization

Agro360 AI optimizes crop allocation based on available agricultural resources.

Supported crops:

- Tomato
- Onion
- Maize
- Groundnut

### Example Demonstration

| Parameter | Value |
|---|---:|
| Available land | 5 acres |
| Available budget | ₹3,00,000 |
| Seasonal water availability | 12,000,000 litres |

### Optimized Crop Allocation

| Crop | Allocated area |
|---|---:|
| Tomato | 3.00 acres |
| Onion | 0.87 acres |
| Maize | 1.12 acres |
| Groundnut | 0 acres |
| Total | 4.99 acres |

| Estimated result | Value |
|---|---:|
| Budget utilization | ₹2,99,730 |
| Seasonal water requirement | 10,981,145 litres |
| Estimated surplus | ₹5,99,382 |
| Lower-price scenario surplus | ₹4,09,472 |

These are optimization results under specified historical and illustrative assumptions, not achieved or guaranteed agricultural profits.

## 8. Installation and Execution

### Requirements

- Python 3.12
- Modern web browser
- Internet connection for dependency installation and live weather retrieval

### Windows Installation

Download or clone the repository.

Open Command Prompt inside the project directory.

```cmd
py -3.12 -m venv .venv
```

Install dependencies:

```cmd
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Install optional ONNX dependencies:

```cmd
.venv\Scripts\python.exe -m pip install -r requirements-onnx.txt
```

Launch the application:

```cmd
.venv\Scripts\python.exe app.py --open
```

Open the dashboard:

http://127.0.0.1:8766

No additional physical hardware is required for the local software demonstration.

## 9. Demonstration Workflow

1. Open My Farm Today and load demo farm inputs.
2. Generate weather-based daily farm guidance.
3. Analyze crop growth stages and water requirements.
4. Review fertilizer nutrient calculations.
5. Demonstrate simulated sensor zone readings.
6. Open the Snapdragon Evidence workspace.
7. Evaluate the historical Maize model and compare CPU and recorded NPU outputs.
8. Transfer yield and market price assumptions into the mixed-crop planner.
9. Optimize crop allocation based on land, water and budget.
10. Review harvest profitability and simulated buyer matching.

## 10. Repository Structure

```text
Agro360-AI/
|
|-- app.py
|-- engine.py
|-- farm.py
|-- decision.py
|-- maintenance.py
|-- inference.py
|-- benchmark.py
|-- export_maize_onnx.py
|-- export_price_onnx.py
|
|-- static/
|-- data/
|-- data_examples/
|-- evidence/
|-- tests/
|
|-- requirements.txt
|-- requirements-onnx.txt
|-- SNAPDRAGON.md
|-- SENSOR_ROADMAP.md
|-- TEST_RESULTS_V5.md
|-- README.md
|-- .gitignore
```

## 11. Testing and Validation

The prototype has undergone local functional testing and selected model validation.

Run the automated regression tests using:

```cmd
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Detailed documentation:

- [Snapdragon Validation](SNAPDRAGON.md)
- [Benchmark Evidence](evidence/)
- [Version 5 Test Results](TEST_RESULTS_V5.md)
- [Sensor Integration Roadmap](SENSOR_ROADMAP.md)

## 12. Future Scope

- Distributed agricultural IoT sensor nodes.
- Soil moisture, temperature and humidity monitoring.
- Validated soil nutrient measurement.
- LoRa-based field communication.
- Centralized farm gateway.
- Real-time sensor-driven agricultural intelligence.
- Larger regional agricultural training datasets.
- Historical market price forecasting using real data.
- Complete Snapdragon-powered application deployment.
- Mobile application and expanded regional language support.
- Verified farmer-to-buyer marketplace integration.

## 13. Data Sources and References

- [AGMARKNET — Government Agricultural Market Data](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi)
- [Directorate of Economics and Statistics](https://data.desagri.gov.in/website/crops-report-district-level-web)
- [Open-Meteo Weather API](https://open-meteo.com/)
- [FAO Crop Water Requirements](https://www.fao.org/4/s2022e/s2022e07.htm)
- [TNAU Agritech Portal](https://agritech.tnau.ac.in/)
- [Qualcomm AI Hub](https://aihub.qualcomm.com/)

## 14. Limitations and Responsible Use

Agro360 AI is a research and hackathon prototype.

- Physical agricultural sensors are not currently connected.
- Sensor zone readings are simulated or manually imported.
- Some machine learning workflows use synthetic training data.
- Fertilizer calculations require locally approved nutrient targets.
- Weather forecasts are estimates, not direct field measurements.
- Profit estimates are not guaranteed financial returns.
- Marketplace buyers and reservations are simulated.
- No automatic irrigation, fertilizer dosing or real financial transactions are implemented.
- The application is intended for local single-user demonstration.
- Dataset redistribution rights and benchmark screenshot permissions must be reviewed before public release.

Field validation and professional agricultural guidance are required before real-world deployment.

---

### Agro360 AI

**From Seed to Sale — Intelligent Decisions for Sustainable Agriculture.**

Developed for Snapdragon Global Hackathon 2026.
