"""AI Based Health Care Diagnostics — generate synthetic data and fit four models per scenario."""
from pathlib import Path
import json

import numpy as np
from sklearn.linear_model import Lasso, LinearRegression, LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, brier_score_loss, mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).parent
N_TRAIN, N_TEST = 750, 250
DATA_START = '<script id="model-data" type="application/json">'
DATA_END = '</script>'

# (display name, displayed unit, lower bound, upper bound, synthetic weight).
# Numbers are invented for teaching. They do not encode medical thresholds.
SCENARIOS = {
    'diabetes': [
        ('Glucose', 'mg/dL', 70, 195, .94), ('BMI', 'kg/m²', 18, 42, .63),
        ('Age', 'years', 20, 78, .42), ('Diastolic BP', 'mmHg', 50, 105, .22),
        ('Insulin', 'µU/mL', 30, 250, -.13), ('Skin thickness', 'mm', 10, 55, .06),
        ('Pregnancies', '', 0, 8, .15), ('Pedigree index', '', .1, 1.9, .31)
    ],
    'heart': [
        ('Max. heart rate', 'bpm', 95, 195, -.84), ('Age', 'years', 30, 80, .61),
        ('Cholesterol', 'mg/dL', 125, 345, .39), ('Resting BP', 'mmHg', 90, 175, .23),
        ('ST depression', 'mm', 0, 4.5, .34), ('Exercise angina', 'flag', 0, 1, .37),
        ('Fasting glucose flag', 'flag', 0, 1, .12), ('Sex code', 'code', 0, 1, .03)
    ],
    'hypertension': [
        ('Activity', 'min/wk', 0, 360, -.73), ('Age', 'years', 25, 77, .52),
        ('BMI', 'kg/m²', 18, 44, .45), ('Sodium', 'mg/day', 1100, 4600, .29),
        ('Stress index', '/ 10', 1, 10, .36), ('Alcohol', 'units/wk', 0, 18, .13),
        ('Smoking', 'flag', 0, 1, .14), ('Family history', 'flag', 0, 1, .32)
    ]
}


def make_samples(fields, seed):
    rng = np.random.default_rng(seed)
    cols, weights = [], []
    for name, unit, lo, hi, weight in fields:
        step = 0.01 if name == 'Pedigree index' else 0.1 if name in ('BMI', 'ST depression') else 1
        col = rng.integers(round(lo / step), round(hi / step) + 1, N_TRAIN + N_TEST) * step
        cols.append(np.round(col, 2))
        weights.append(weight)
    x = np.array(cols).T
    # Known design bounds, not sample estimates. Test rows never enter fitting.
    bounds = np.array([f[2:4] for f in fields])
    center = bounds.mean(axis=1)
    span = bounds[:, 1] - bounds[:, 0]
    signal = ((x - center) / span * 3) @ weights
    label = rng.binomial(1, 1 / (1 + np.exp(-signal)))
    index = np.round(50 + 10 * signal + rng.normal(0, 7, len(x)), 2)
    return x, label, index


def train(fields, seed):
    x, label, index = make_samples(fields, seed)
    scaler = StandardScaler().fit(x[:N_TRAIN])
    train_x = scaler.transform(x[:N_TRAIN])
    test_x = scaler.transform(x[N_TRAIN:])
    clf = LogisticRegression(max_iter=1000).fit(train_x, label[:N_TRAIN])
    probs = clf.predict_proba(test_x)[:, 1]
    y = index[N_TRAIN:]
    scores = []
    for title, model in [('Linear', LinearRegression()), ('Ridge', Ridge(alpha=60.0)),
                         ('Lasso', Lasso(alpha=0.5, max_iter=5000))]:
        model.fit(train_x, index[:N_TRAIN])
        estimate = model.predict(test_x)
        scores.append(dict(name=title, mae=float(mean_absolute_error(y, estimate)),
                           rmse=float(mean_squared_error(y, estimate) ** .5),
                           r2=float(r2_score(y, estimate)), bias=float(model.intercept_),
                           coef=model.coef_.tolist()))
    return dict(fields=[f[:2] for f in fields], center=scaler.mean_.tolist(), scale=scaler.scale_.tolist(),
                examples=np.column_stack([x[N_TRAIN:], y, label[N_TRAIN:]]).tolist(),
                logistic=dict(bias=float(clf.intercept_[0]), coef=clf.coef_[0].tolist(),
                              accuracy=float(accuracy_score(label[N_TRAIN:], probs >= .5)),
                              brier=float(brier_score_loss(label[N_TRAIN:], probs))),
                models=scores, seed=seed, trainSize=N_TRAIN)


def build():
    return {key: train(fields, 2026 + i) for i, (key, fields) in enumerate(SCENARIOS.items())}


def embed(html, data):
    if html.count(DATA_START) != 1:
        raise ValueError('Expected one model data block')
    head, rest = html.split(DATA_START)
    _, tail = rest.split(DATA_END, 1)
    encoded = json.dumps(data, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')
    return head + DATA_START + encoded + DATA_END + tail


if __name__ == '__main__':
    page = ROOT / 'index.html'
    updated = embed(page.read_text(encoding='utf-8'), build())
    page.write_text(updated, encoding='utf-8')
    print('Updated index.html with 3 synthetic scenarios, 12 fitted models and 750 example cases.')
