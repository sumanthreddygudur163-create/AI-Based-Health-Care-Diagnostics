# AI Based Health Care Diagnostics

**An interactive lab for exploring regression with synthetic healthcare data.** Follow a fictional case through a classifier, inspect each feature's contribution and compare three regression models on a separate numerical target.

**Portfolio by Sumanth Reddy Guduru** · CVR College of Engineering, Hyderabad

> This educational reconstruction uses invented data and new model fits. Its scores have no clinical meaning. Do not use it for diagnosis, screening or treatment.

## Try the demo

**[Open the live demo](https://sumanthreddygudur163-create.github.io/AI-Based-Health-Care-Diagnostics/)**

To run it offline, download [index.html](index.html) with GitHub’s **Download raw file** button and open it in your browser. Everything runs locally in one file. No installation, patient records, credentials or internet connection are needed once downloaded.

1. In **Explorer**, choose Diabetes, Heart disease or Hypertension. The feature names reflect the report's interface, while all values and outcomes are simulated.
2. Try Diabetes case 001. The classifier assigns class 1 a score of about 76.8%, yet the generated label is 0. Switch cases to see how the feature contributions change.
3. In **Feature explorer**, choose an input, toggle the linear fit or select a point to jump to that case.
4. Open **Compare models** to inspect test errors and case estimates. **Methodology** explains the simulation and split.

## How the data flows

```mermaid
flowchart LR
  A[Seeded synthetic data] --> B[750 training rows]
  A --> C[250 held-out rows]
  B --> D[Standardize and fit four models]
  D --> E[Coefficients and scales]
  C --> F[Evaluate predictions]
  D --> F
  F --> G[Standalone HTML]
  E --> G
  C --> G
```

Each of the three scenarios has eight generated features. Logistic regression learns a binary label. Linear, Ridge and Lasso regression estimate a continuous index. The two targets share a generated signal and use separate noise processes. Feature weights and sampling ranges are arbitrary. Training includes no patient data.

### Sample results

These figures describe the included simulation only. Accuracy uses a class threshold of 0.5. The three MAE columns measure absolute error in arbitrary index units.

| Scenario | Logistic accuracy | Linear MAE | Ridge MAE | Lasso MAE |
|---|---:|---:|---:|---:|
| Diabetes | 69.6% | 5.94 | 6.10 | 6.19 |
| Heart disease | 70.4% | 5.79 | 5.80 | 5.89 |
| Hypertension | 68.0% | 5.83 | 5.85 | 5.93 |

The chart's trend line is a descriptive fit for one displayed feature. The estimates in the comparison table come from multivariate models trained on a separate split.

## Reproduce and test

Use Python 3.12 and a virtual environment. Run these commands from the project directory.

```sh
python -m venv .venv
# macOS or Linux
source .venv/bin/activate
# Windows PowerShell users can instead run .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python train_models.py
python -m unittest -v
```

The training script rewrites only the model data block in `index.html`. Seeds 2026, 2027 and 2028 reproduce the three scenarios. The scaler fits only the first 750 rows per scenario.

With Node.js 20 or newer and Python available as `python`, run `node test_ui.mjs` to compare all 3,000 browser-side predictions to Python and exercise the interface logic with DOM stand-ins. This test does not verify visual layout.

## Optional local API

Run `python local_api.py` and open [the local demo](http://127.0.0.1:8050). This server uses only the Python standard library. It serves the demo and two read-only endpoints.

| Request | Response |
|---|---|
| `GET /api/health` | Service status and synthetic-data flag |
| `GET /api/predict?dataset=heart&case=11` | Class score, prediction, generated label, index and three numerical estimates |

Only case numbers 1 through 250 and dataset keys `diabetes`, `heart` and `hypertension` are accepted. Do not enter personal information. The local API is for development. GitHub Pages serves the standalone HTML without a Python process.

## Project files

| File | Contents |
|---|---|
| [index.html](index.html) | Interface, embedded model parameters, sample rows and JavaScript inference |
| [train_models.py](train_models.py) | Simulation, standardization, scikit-learn training, evaluation and export |
| [local_api.py](local_api.py) | Optional local JSON endpoints |
| [test_models.py](test_models.py) | Model, split, metric and API tests |
| [test_ui.mjs](test_ui.mjs) | JavaScript logic and Python parity checks |
| [requirements.txt](requirements.txt) | Python dependencies for training and model tests |
| [APPENDIX.md](APPENDIX.md) | Archived JavaScript excerpts from the report |

## Provenance

This portfolio project reconstructs the interface and regression workflow described in the April 2026 academic team report *Healthcare diagnosis using regression analysis*. The original report discusses Python, Flask, databases and machine learning. Its source appendix contains partial JavaScript appointment service listings. It does not include the training dataset, trained models or full frontend. The runnable code here is a new implementation of the educational demo.

The [appendix](APPENDIX.md) preserves the original excerpts separately. It is intentionally excluded from the running application. The original PDF and student identifiers are omitted.
