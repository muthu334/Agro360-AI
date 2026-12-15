# v3.0 test evidence

- 24/24 Python unit tests passed: 17 retained v1/v2 tests and 7 new profile/forecast/nutrient tests.
- 11/11 HTTP checks passed: static HTML, JS (2), CSS, profile GET, market GET, profile POST, observation POST, report text extraction, save nutrient plan, daily endpoint.
- Seven-day forecast tests used deterministic weather fixtures, not a successful live API call. The earlier v2 laptop test verified the original single-day weather API.
- Both JavaScript files passed `node --check`.
- Chromium navigation to localhost was blocked by environment policy, so full browser testing on Windows is still required.
- Real farm dataset validation, live price data, NPU execution, physical sensors, OCR and real buyer accounts are not implemented/verified. Do not report these as completed.
