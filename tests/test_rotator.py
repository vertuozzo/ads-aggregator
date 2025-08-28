import unittest

from ads_aggregator.rotator import CreativeRotator


class TestCreativeRotator(unittest.TestCase):

    def setUp(self):
        """Настройка тестовых данных перед каждым тестом."""
        self.mock_creatives = [
            # Creative с лучшим CTR
            {"ad_id": "ad1", "ad_name": "Best CTR Ad", "impressions": 100, "clicks": 10, "spend": 20.0},
            # CTR=10%, CPC=2.0
            # Creative с самым низким CPC
            {"ad_id": "ad2", "ad_name": "Lowest CPC Ad", "impressions": 200, "clicks": 5, "spend": 5.0},
            # CTR=2.5%, CPC=1.0
            # Creative без кликов
            {"ad_id": "ad3", "ad_name": "No Clicks Ad", "impressions": 500, "clicks": 0, "spend": 15.0},
            # CTR=0%, CPC=0
            # Creative со средними показателями
            {"ad_id": "ad4", "ad_name": "Average Ad", "impressions": 150, "clicks": 6, "spend": 9.0},  # CTR=4%, CPC=1.5
        ]
        self.rotator = CreativeRotator(self.mock_creatives)

    def test_initialization_with_empty_list(self):
        """Тест на выбрасывание исключения при пустом списке креативов."""
        with self.assertRaises(ValueError):
            CreativeRotator([])

    def test_strategy_best_ctr(self):
        """Тест стратегии выбора креатива с максимальным CTR."""
        chosen = self.rotator.choose_next(strategy="best_ctr")
        self.assertEqual(chosen["ad_name"], "Best CTR Ad")
        self.assertAlmostEqual(chosen["ctr"], 10.0)

    def test_strategy_lowest_cpc(self):
        """Тест стратегии выбора креатива с минимальным CPC."""
        chosen = self.rotator.choose_next(strategy="lowest_cpc")
        self.assertEqual(chosen["ad_name"], "Lowest CPC Ad")
        self.assertAlmostEqual(chosen["cpc"], 1.0)

    def test_strategy_lowest_cpc_with_no_clicks_creatives(self):
        """Тест lowest_cpc, когда есть креативы без кликов (они должны игнорироваться)."""
        creatives = [
            {"ad_id": "a", "ad_name": "Ad A", "impressions": 100, "clicks": 0, "spend": 10},
            {"ad_id": "b", "ad_name": "Ad B", "impressions": 100, "clicks": 2, "spend": 10},  # CPC=5.0
            {"ad_id": "c", "ad_name": "Ad C", "impressions": 100, "clicks": 5, "spend": 10},  # CPC=2.0
        ]
        rotator = CreativeRotator(creatives)
        chosen = rotator.choose_next(strategy="lowest_cpc")
        self.assertEqual(chosen["ad_name"], "Ad C")

    def test_strategy_round_robin(self):
        """Тест циклического перебора (round-robin)."""
        names = [c["ad_name"] for c in self.mock_creatives]

        # Проверяем, что за N вызовов мы получим все N креативов
        chosen_names = set()
        for _ in range(len(names)):
            chosen = self.rotator.choose_next(strategy="round_robin")
            chosen_names.add(chosen["ad_name"])
        self.assertEqual(set(names), chosen_names)

        # Проверяем, что следующий вызов начнет цикл заново
        first_choice = self.rotator.choose_next(strategy="round_robin")
        self.assertEqual(first_choice["ad_name"], names[0])

    def test_unknown_strategy(self):
        """Тест на выбрасывание исключения при неизвестной стратегии."""
        with self.assertRaises(ValueError):
            # mypy может подсветить это как ошибку, но для теста это нормально
            self.rotator.choose_next(strategy="best_spend")  # type: ignore


if __name__ == '__main__':
    unittest.main()
