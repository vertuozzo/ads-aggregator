from itertools import cycle
from typing import List, Dict, Any, Literal

from ads_aggregator.utils import calculate_metrics

TStrategy = Literal["round_robin", "best_ctr", "lowest_cpc"]


class CreativeRotator:
    """
    Управляет выбором следующего креатива для показа на основе заданной стратегии.
    """

    def __init__(self, creatives: List[Dict[str, Any]]):
        if not creatives:
            raise ValueError("Creative list cannot be empty.")

        # Убедимся, что у всех креативов есть метрики CTR и CPC
        self.creatives = [calculate_metrics(c) for c in creatives]
        self._round_robin_cycle = cycle(self.creatives)

    def choose_next(self, strategy: TStrategy = "round_robin") -> Dict[str, Any]:
        """
        Выбирает следующий креатив по заданной стратегии.

        :param strategy: "round_robin", "best_ctr" или "lowest_cpc".
        :return: Словарь с данными выбранного креатива.
        """
        match strategy:
            case "round_robin":
                return next(self._round_robin_cycle)

            case "best_ctr":
                return max(self.creatives, key=lambda c: c.get("ctr", 0))

            case "lowest_cpc":
                # Выбираем только из тех креативов, у которых был хотя бы 1 клик (т.е. есть CPC)
                creatives_with_cpc = [c for c in self.creatives if c.get("clicks", 0) > 0]
                if not creatives_with_cpc:
                    # Если ни у одного креатива нет кликов, возвращаем первый по round-robin
                    return next(self._round_robin_cycle)
                return min(creatives_with_cpc, key=lambda c: c.get("cpc", float('inf')))

            case _:
                raise ValueError(f"Unknown strategy: {strategy}")
