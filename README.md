# Satellite Index Analysis

A vegetation index combines near-infrared and red reflectance values into a normalized per-pixel quantity. This small synthetic raster experiment compares index summaries and change between scenes.

[![Tests](https://github.com/Ykpern/satellite-index-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/satellite-index-analysis/actions/workflows/tests.yml)

## Two scenes with a missing pixel

The two tiny NIR/red arrays both contain a zero-denominator pixel. The change detector compares two valid positions and reports an average change of 0.3, with one increased pixel.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core per-scene index summaries | 2 items; first: `{"id": "a", "valid_pixels": 2, "missing": 1, "mean_ndvi": 0.25, "vegetated_fraction": 0.5, "mean_change": null}` | `scenes` |
| Pairwise valid pixels and index changes | `[{"from": "a", "to": "b", "valid_pixels": 2, "mean_change": 0.3, "increased": 1, "decreased": 0}]` | `engineering_analysis.changes` |

`scenes` contains an ID plus aligned rectangular `nir` and `red` arrays.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `scenes`: array (2 items; object).

## Pair valid observations across scenes

The index module computes NDVI-like values and a thresholded fraction on arrays. The independent change detector pairs valid pixels across consecutive scenes, excludes zero-denominator cases and reports mean difference and count of increases/decreases above its demonstration change threshold.

A scene-wide mean and a paired-pixel change do not necessarily use the same sample set. Exclude undefined ratios rather than filling them with zero; arrays are synthetic, not calibrated satellite imagery.

### Paired-scene vegetation change

The change detector compares aligned valid pixels in adjacent synthetic scenes and excludes zero-denominator observations from the change summary.

```mermaid
flowchart TD
    A["Consecutive NIR and red scene pairs"] --> B["Pair corresponding pixels"]
    B --> C{"Both index denominators nonzero?"}
    C -->|No| D["Exclude invalid pair"]
    C -->|Yes| E["Calculate before and after normalized index"]
    E --> F["Calculate index difference"]
    F --> G{"Change exceeds positive threshold?"}
    G -->|Yes| H["Count increase"]
    G -->|No| I{"Below negative threshold?"}
    I -->|Yes| J["Count decrease"]
    I -->|No| K["Retain small change without threshold count"]
    H --> L["Accumulate valid difference"]
    J --> L
    K --> L
    D --> M{"More pixel pairs?"}
    L --> M
    M -->|Yes| B
    M -->|No| N["Report mean change and valid pixel count"]
```

## Interpretation limits

These are fabricated arrays; no georeferencing, atmospheric correction, real remote-sensing products or scientific validation is included.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/satellite-index-analysis.git
cd satellite-index-analysis
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`vegetation_index.py`](vegetation_index.py) | Compute vegetation index values | `ndvi`, `fraction` |
| [`scene_analysis.py`](scene_analysis.py) | Scene change summary (scenario orchestration) | `base_run`, `run` |
| [`change_detection.py`](change_detection.py) | Track valid pixel change | `index`, `analyze` |

## Follow-up experiment

Modify one valid pixel between scenes and keep a zero-denominator pixel unchanged; inspect valid counts and mean change.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_change_detection.py`](test_change_detection.py) checks the sample invariants, including:

```python
self.assertEqual(report['changes'][0]['valid_pixels'], 2)
self.assertEqual(report['changes'][0]['increased'], 1)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_vegetation_index.py
python test_scene_analysis.py
python test_server.py
python test_change_detection.py
python test_client.py
python test_batch_runner.py
```
