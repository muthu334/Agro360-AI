# From forecasts to field measurements

**Current release.** A forecast helps a farmer plan tomorrow’s inspection. A weather station would answer a different question — how much rain actually fell at this location? Comparing the two could help a farmer review the water estimate after a local shower.

## Proposed first pilot

| Part | Measurement or task | Check before use |
| --- | --- | --- |
| [SHT31](https://sensirion.com/products/catalog/SHT31-DIS-F) in a ventilated radiation shield | Air temperature (°C) and relative humidity (%) | Compare with a reference instrument and keep the sensor away from direct sun and spray. |
| [Tipping-bucket rain gauge](https://www.weather.gov/asos/TippingBucket.html) | Count tips and multiply by the calibrated mm per tip | Level the gauge, clear debris and compare totals against a manual gauge. |
| [ESP32](https://documentation.espressif.com/ESP32_datasheet_en.pdf) with protected power supply and enclosure | Timestamp readings and tip counts, buffer data during outages and send over Wi-Fi | Check timestamps, duplicate records, battery life and signal coverage. Use a separate LoRa radio and gateway if required. |

Start at one representative site. Mark each observation with its source and location. Compute daily maximum temperature, peak humidity and accumulated rain by local day in Asia/Kolkata. Keep partial-day observations separate from full-day forecasts. Missing data must remain unknown. Never add measured rain to forecast rain for the same interval.

The current zone preview accepts temperature, humidity and soil moisture. Rainfall needs a new input and storage path. A future gateway should validate and authenticate observations before import. Keep the existing server local. Retain forecast ET0 because these three instruments alone cannot measure all its inputs.

Compare observed and forecast values over wet and dry periods. Record missed alerts and false alarms against actual inspections. Consider a leaf-wetness sensor and crop-specific validation before making stronger claims. The farmer retains control of irrigation.

## Current working software
The Crop analyzer uses weather forecasts, dates, user-reported observations and the soil-test recommendation entered by the farmer. The Sensor readiness page accepts a JSON array of readings. It provides a simulated three-zone example, checks units, thresholds and timestamps, and produces inspection priorities. The local POST endpoint `/api/sensor` processes this data but does not collect it continuously. The existing server binds to localhost only.

## Future field design
Divide the farm into management zones based on crop, soil, topography, irrigation layout and variability; choose the number of sensors and sampling locations after a site survey. One sensor at the center does not measure an entire farm. Place calibrated soil-water sensors at representative root-zone depths. Add weather and irrigation measurements as appropriate.

| Hardware | Role | Limitation |
|---|---|---|
| Calibrated soil moisture probe | Volumetric water content by zone | Needs soil-specific calibration, representative placement |
| Air temperature/RH sensor | Local microclimate | Shield from direct sun, install correctly |
| Rain gauge | Actual local rainfall | Maintain and calibrate |
| Flow meter | Irrigation volume delivered | Requires calibration and proper installation |
| Soil pH/EC measurement | Soil chemistry indicators | Does not directly measure plant-available NPK |
| Periodic laboratory soil test | Nutrient status and locally approved fertilizer targets | Not continuous; do not substitute cheap NPK probes without validation |
| ESP32 node and LoRa radio (optional) | Local data collection and long-range communication | Coverage depends on terrain and installation; test link quality |
| Gateway with internet or local LAN | Collect readings and forward to future authenticated service | Offline buffering and data integrity required |

## Future data flow
Zone nodes -> LoRa or Wi-Fi -> gateway -> authenticated ingestion and persistent time-series storage -> validation, quality flags and timestamps -> crop analyzer -> actionable Tamil/English alerts -> farmer confirmation. Add automated scheduled sampling and notifications after validation. Integrate actual root-zone moisture with a calibrated water balance rather than directly converting a moisture percentage into litres. Continue periodic soil testing for fertilizer planning. No autonomous pump or dosing control in the hackathon version; any later actuation requires fail-safe controls and manual override.

## Data contract implemented for local preview
POST `/api/sensor` with JSON:
```json
{"mode":"sensor_import","low":20,"high":35,"zones":[{"zone":"North","vwc":24.5,"temp":29.1,"humidity":78,"timestamp":"2026-12-15T09:00:00+05:30"}]}
```
`vwc` is volumetric water content percent, `temp` is °C, `humidity` is relative humidity percent. Thresholds are illustrative, not universal. Timestamp must include timezone; readings older than 24 hours or more than five minutes in the future are flagged. Replace example timestamp with actual sampling time. The endpoint returns zone statuses only; future gateway authentication, persistence, per-zone thresholds, telemetry fusion and continuous polling are not implemented.
