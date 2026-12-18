# Agro360 AI v6.0 verification

## Windows run · 18 December 2026

The team’s Windows test log shows **44 tests passed in 0.791 seconds**, with zero failures, errors or skips. The run includes the optional ONNX Runtime CPU test and all six v6 workflow tests. The elapsed time covers the test suite and does not measure model inference latency.

| Workflow test | Check |
|---|---|
| Automatic matches and stock | Recalculate eligible quantities after a partial reservation and reject overbooking |
| Deadlines | Exclude demand that expires before harvest |
| Fractional price | Accept a ₹27.50/kg minimum |
| Net floor | Include an offer at the exact threshold and exclude an offer below it |
| New demand | Refresh matches without booking any quantity |
| Read-only preview | Keep inventory unchanged during draft review |

## Reproduce

With Python 3.12 and the virtual environment described in the README, run these commands in the project directory.

```bat
.venv\Scripts\python.exe -m pip install -r requirements-onnx.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The separate development environment ran 43 tests successfully and skipped the optional ONNX test because the runtime was unavailable there.

## Windows dashboard checks

The crop planner transferred the five-acre Tomato example to the profit planner. The calculated draft contained 39,904.75 kg at ₹25/kg. After a compatible simulated demand was posted, the draft displayed 10,000 kg at ₹28/kg after transport. The ₹29/kg net limit excluded this offer and ₹27/kg restored it. No reservation was needed for this preview.

The local Windows run tested software behavior. Recorded Snapdragon cloud results are documented separately in [SNAPDRAGON.md](SNAPDRAGON.md). The tests do not establish agronomic accuracy, commercial demand or on-device NPU deployment.
