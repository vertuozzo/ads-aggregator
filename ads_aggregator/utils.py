from typing import Dict, Any


def calculate_metrics(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Рассчитывает CTR и CPC для словаря с данными.
    Возвращает новый словарь с добавленными метриками.
    """

    result = data.copy()
    impressions = result.get("impressions", 0)
    clicks = result.get("clicks", 0)
    spend = result.get("spend", 0.0)

    # CTR = (clicks / impressions) * 100
    result["ctr"] = round((clicks / impressions) * 100, 2) if impressions > 0 else 0.0

    # CPC = spend / clicks
    result["cpc"] = round(spend / clicks, 2) if clicks > 0 else 0.0

    return result
