# Disease watch in Agro360 AI v6.1

The dashboard screens available forecast days for the saved crop. The manual screen accepts a single scenario. The four guides describe signs to look for. A farmer who reports leaf spots today sees a prompt to inspect even if weather data is missing. Missing days do not count as clear days.

All four crops use the original demo rule of rain above 0 mm with peak relative humidity of at least 80%. These daily values can occur at different times. The app does not measure leaf wetness. This rule prioritizes field checks and has no calibrated probability or verified disease prediction accuracy. A dry forecast cannot exclude infection. Consult a local extension specialist about symptoms.

## Field guides

The linked extension sources support symptom descriptions. The shared weather threshold is an illustrative project assumption.

- Tomato — [Early blight](https://extension.colostate.edu/resource/tomato-early-blight/). Check older leaves for brown spots with target-like rings.
- Onion — [Purple blotch](https://ipm.ucanr.edu/home-and-landscape/purple-blotch/). Look for elongated purple or brown patches on leaves.
- Groundnut — [Early leaf spot](https://extension.okstate.edu/fact-sheets/print-publications/epp-entomology-and-plant-pathologhy/foliar-diseases-of-peanut-epp-7655.pdf). Look for round brown spots with yellow edges.
- Maize — [Northern corn leaf blight](https://www.udel.edu/academics/colleges/canr/cooperative-extension/fact-sheets/northern-corn-leaf-blight/). Look for long, cigar-shaped tan or grey lesions on the leaves.

## Tests on 19 December 2026

The Windows v6.1 run passed all 51 tests in 1.028 seconds including ONNX Runtime CPU. The tomato screen showed Inspect for the wet example and Routine for the dry example. [View both screens](README.md#tomato-scouting-comparison-on-windows).

Python 3.12 development environment, 51 tests, 50 passed, one skipped because optional ONNX packages were unavailable. Seven new tests cover the guides, weather boundaries, missing data, manual water calculations, invalid crop names and daily observations. A Node.js check using a simulated DOM and local HTTP server exercised the daily watch and crop-to-market workflow. TEST_RESULTS_V6.md records the earlier v6.0 run. The walkthrough combines earlier planning and marketplace screenshots with v6.1 wet and dry Windows screens and a proposed weather station.

## Reproducibility checks

The review used a controlled seven-day forecast response to check peak humidity, the 80% boundary, rain, same-day cache fallback and an offline start without weather. The two manual scenarios reproduced 28,606 L and 1,17,131 L. Raising the temperature to 35 °C triggered a separate heat alert. Zone preview checks covered low moisture, stale readings, invalid humidity and missing time zones. These software checks do not establish forecast accuracy, sensor reliability or disease detection accuracy.
