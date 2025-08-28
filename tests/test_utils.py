import unittest

from ads_aggregator.utils import calculate_metrics

class TestUtils(unittest.TestCase):

    def test_calculate_metrics_normal(self):
        """Тест с обычными данными."""
        data = {"impressions": 1000, "clicks": 50, "spend": 25.0}
        result = calculate_metrics(data)
        self.assertIn("ctr", result)
        self.assertIn("cpc", result)
        self.assertAlmostEqual(result["ctr"], 5.0)
        self.assertAlmostEqual(result["cpc"], 0.5)

    def test_calculate_metrics_zero_impressions(self):
        """Тест с нулевыми показами, CTR должен быть 0."""
        data = {"impressions": 0, "clicks": 0, "spend": 0.0}
        result = calculate_metrics(data)
        self.assertAlmostEqual(result["ctr"], 0.0)
        self.assertAlmostEqual(result["cpc"], 0.0)

    def test_calculate_metrics_zero_clicks(self):
        """Тест с нулевыми кликами, CTR и CPC должны быть 0."""
        data = {"impressions": 1000, "clicks": 0, "spend": 10.0}
        result = calculate_metrics(data)
        self.assertAlmostEqual(result["ctr"], 0.0)
        self.assertAlmostEqual(result["cpc"], 0.0)

    def test_calculate_metrics_no_spend(self):
        """Тест с кликами, но без затрат, CPC должен быть 0."""
        data = {"impressions": 1000, "clicks": 50, "spend": 0.0}
        result = calculate_metrics(data)
        self.assertAlmostEqual(result["ctr"], 5.0)
        self.assertAlmostEqual(result["cpc"], 0.0)

    def test_calculate_metrics_immutable(self):
        """Тест проверяет, что исходный словарь не изменяется."""
        data = {"impressions": 1000, "clicks": 50, "spend": 25.0}
        _ = calculate_metrics(data)
        self.assertNotIn("ctr", data)
        self.assertNotIn("cpc", data)

if __name__ == '__main__':
    unittest.main()
