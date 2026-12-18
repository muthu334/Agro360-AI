# Snapdragon evidence for Agro360 AI v6.0

The v6 dashboard reuses the recorded v5 model benchmarks. The automation upgrade did not introduce a new cloud benchmark.

The two exported Ridge models were tested via Qualcomm AI Hub Workbench on Snapdragon X Elite CRD (Windows 11, SC8380XP), 15 December 2026. The complete dashboard was not deployed on Snapdragon. The Intel laptop uses local CPU inference. Cloud tests used QNN EP 2.5.0 and ONNX Runtime 1.30.0 (per screenshots). No CPU-to-NPU speedup or end-to-end latency claim.

| Metric | Price model | Maize holdout model |
|---|---:|---:|
| Training data | Synthetic | 19 historical records, 14 training / 5 holdout |
| Input | Random | 5 historical start-year offsets |
| Minimum inference | 32 µs | 32 µs |
| Median inference | 37 µs | 36 µs |
| Estimated peak inference memory | 1 MB | 1 MB |
| Reported NPU entries | 3/3 | 4/4 |
| First app load memory | 203 MB | 204 MB |
| First app load time | 1.47 s | 534 ms |

Reported entries include input/output (not all are learned layers). No CPU/GPU fallback is reported for these entries. The Maize profile reports HTP FP16 enabled. Historical baseline MAE 856.1962 kg/acre; sklearn MAE 611.0593; recorded NPU MAE 610.9936; reduction against baseline 28.64%; maximum sklearn–NPU difference 0.7213 kg/acre. This is a tiny holdout, not a general accuracy guarantee. Price and maize have different inputs and no direct performance comparison is implied.

Cloud evidence: [price compile](https://workbench.aihub.qualcomm.com/jobs/jp0nrden5/), [price inference](https://workbench.aihub.qualcomm.com/jobs/j5wj98l4g/), [maize compile](https://workbench.aihub.qualcomm.com/jobs/jp1r8vq85/), [maize inference](https://workbench.aihub.qualcomm.com/jobs/jpejvl8v5/). Account access may be required. Screenshots in `evidence/`.

## Local use

`python -m pip install -r requirements-onnx.txt` enables optional ONNX Runtime CPU for the live price and yield workflows. Fitted models are exported to ONNX in memory, and each result is checked against sklearn; an explicitly labeled sklearn CPU fallback is used when unavailable or outside tolerance. Training still uses sklearn. The benchmark page compares locally reproduced predictions against recorded NPU values. The crop planner's random forest, rules, linear optimizer and web server are not NPU-accelerated. The original price exporter is a holdout demonstration; the live forecast fits a separate refit model. The Maize exporter retains the exact holdout and refit separation.

Reproduce optional standalone exports from the project directory:

```
python export_price_onnx.py
python export_maize_onnx.py
```

Do not share AI Hub tokens or store credentials in the repository. The optional cloud SDK (`qai-hub`) is not required to run v6. For future ARM64 deployment install a supported native runtime/QNN stack following official docs, and verify operator placement, numeric parity, and whole-app behavior. Cloud evidence is not proof of native application deployment.

References: https://aihub.qualcomm.com/ and https://onnxruntime.ai/docs/execution-providers/QNN-ExecutionProvider.html
