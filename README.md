# Satellite Index Analysis

[![Tests](https://github.com/Ykpern/satellite-index-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/satellite-index-analysis/actions/workflows/tests.yml)

A vegetation index combines near-infrared and red reflectance values into a normalized per-pixel quantity. This small synthetic raster experiment compares index summaries and change between scenes.

## How it works

The index module computes NDVI-like values and a thresholded fraction on arrays. The independent change detector pairs valid pixels across consecutive scenes, excludes zero-denominator cases and reports mean difference and count of increases/decreases above its demonstration change threshold.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/satellite-index-analysis.git
cd satellite-index-analysis
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`scenes` contains an ID plus aligned rectangular `nir` and `red` arrays.

| Field | Shape in the fixture |
| --- | --- |
| `scenes` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "scenes": [
    {
      "id": "a",
      "nir": [
        [
          3,
          0,
          1
        ]
      ],
      "red": [
        [
          1,
          0,
          1
        ]
      ]
    },
    {
      "id": "b",
      "nir": [
        [
          4,
          0,
          3
        ]
      ],
      "red": [
        [
          1,
          0,
          1
        ]
      ]
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `scenes` | Core per-scene index summaries | 2 items; first: `{"id": "a", "valid_pixels": 2, "missing": 1, "mean_ndvi": 0.25, "vegetated_fraction": 0.5, "mean_change": null}` |
| `engineering_analysis.changes` | Pairwise valid pixels and index changes | `[{"from": "a", "to": "b", "valid_pixels": 2, "mean_change": 0.3, "increased": 1, "decreased": 0}]` |

The `engineering_analysis` section comes from `change_detection.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Modify one valid pixel between scenes and keep a zero-denominator pixel unchanged; inspect valid counts and mean change.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`vegetation_index.py`](vegetation_index.py) | Compute vegetation index values. |
| [`scene_analysis.py`](scene_analysis.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`change_detection.py`](change_detection.py) | Track valid pixel change. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `change_detection.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_change_detection.py`](test_change_detection.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['changes'][0]['valid_pixels'], 2)
self.assertEqual(report['changes'][0]['increased'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_vegetation_index.py
python test_scene_analysis.py
python test_server.py
python test_change_detection.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

These are fabricated arrays; no georeferencing, atmospheric correction, real remote-sensing products or scientific validation is included.
