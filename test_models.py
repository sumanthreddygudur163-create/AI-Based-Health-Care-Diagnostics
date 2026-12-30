"""Regression checks for the generated bundle, predictions, metrics and local API."""
from unittest import TestCase, main
import numpy as np
from local_api import DATA, PAGE, predict, route
from train_models import SCENARIOS, build, embed, make_samples, N_TRAIN, N_TEST


class Models(TestCase):
    def test_reproducible_training(self):
        actual = build()
        self.assertEqual(set(DATA), set(SCENARIOS))
        for k, d in DATA.items():
            self.assertEqual(d['examples'], actual[k]['examples'])
            for a, b in zip([d['logistic'], *d['models']], [actual[k]['logistic'], *actual[k]['models']], strict=True):
                np.testing.assert_allclose(a['coef'], b['coef'], atol=1e-6)
                self.assertAlmostEqual(a['bias'], b['bias'], places=5)

    def test_split_and_scaling(self):
        for k, d in DATA.items():
            x, labels, target = make_samples(SCENARIOS[k], d['seed'])
            self.assertEqual(len(d['examples']), N_TEST)
            np.testing.assert_allclose(np.mean(x[:N_TRAIN], axis=0), d['center'])
            np.testing.assert_allclose(np.std(x[:N_TRAIN], axis=0), d['scale'])
            np.testing.assert_array_equal(d['examples'], np.c_[x, target, labels][N_TRAIN:])

    def test_all_scores_and_metrics(self):
        for k, d in DATA.items():
            rows = [predict(k, n+1) for n in range(N_TEST)]
            p = np.array([r['probability'] for r in rows])
            self.assertTrue(((p >= 0) & (p <= 1)).all())
            label = np.array([r['generated_label'] for r in rows])
            y = np.array([r['generated_index'] for r in rows])
            self.assertAlmostEqual(np.mean(label == (p >= .5)), d['logistic']['accuracy'])
            self.assertAlmostEqual(np.mean((p-label)**2), d['logistic']['brier'])
            for m in d['models']:
                err = np.array([r['predictions'][m['name']] for r in rows])-y
                self.assertAlmostEqual(np.mean(np.abs(err)), m['mae'])
                self.assertAlmostEqual(np.sqrt(np.mean(err**2)), m['rmse'])
                self.assertAlmostEqual(1 - np.sum(err**2)/np.sum((y - y.mean())**2), m['r2'])

    def test_bundle(self):
        emit = embed(PAGE.decode(), DATA)
        self.assertEqual(emit, PAGE.decode())
        self.assertNotIn('<script src=', emit)
        self.assertNotIn('<form', emit)

    def test_api(self):
        self.assertEqual(route('/api/health')[0], 200)
        for k in SCENARIOS:
            for n in [1, 250]:
                self.assertEqual(route(f'/api/predict?dataset={k}&case={n}'), (200, predict(k, n)))

    def test_api_rejects_unknowns(self):
        for query in ['','dataset=heart','case=4', 'dataset=custom&case=1', 'dataset=heart&case=2&other=val',
                      'dataset=heart&case=3&case=4','dataset=heart&case=0','dataset=heart&case=251',
                      'dataset=heart&case=1.5','dataset=heart&case=-1']:
            self.assertEqual(route('/api/predict?' + query)[0], 400)
        self.assertEqual(route('/.env')[0], 404)


if __name__ == '__main__':
    main()
