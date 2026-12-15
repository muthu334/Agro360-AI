# V4 test evidence
- 32 automated unittest cases passed (v1–v3 regression tests plus eight new v4 tests). Data-import and market API fixtures are synthetic, not field validation.
- 13 HTTP smoke requests passed locally (HTML, JS, CSS, info/profile/market endpoints, optimization, mandi/yield imports, new listing and matching). API snapshot was tested using mocked response only, not an actual API key or live data.
- JavaScript syntax checks passed. Full interactive browser workflow, Tamil speech availability, Windows upgrade execution and real API connection require laptop testing.
- Optional ONNX export and QNN runtime not tested here; installation blocked. No NPU performance claim.
- Crop classifier and farm yield model remain synthetic-trained. Imported district trends are separate and can explicitly transfer scenario inputs to mixed-crop planning.
