# Satellite Index Analysis

Compute normalized difference vegetation index over synthetic band arrays.

## Overview

- NIR and red band normalization
- Zero-denominator handling
- Vegetation threshold summary

## Architecture

Co-registered numerical arrays are processed pixel by pixel with an explicit missing-value rule.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Synthetic bands only; actual remote sensing requires georeferencing, calibration and quality masks.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
