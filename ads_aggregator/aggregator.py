import logging
from datetime import date
from typing import List, Dict, Any

from ads_aggregator.clients.base import BaseAdsClient, ApiException
from ads_aggregator.utils import calculate_metrics

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class AdsAggregator:
    """
    Агрегирует данные от нескольких клиентов рекламных платформ,
    устойчиво обрабатывая ошибки от каждого из них.
    """

    def __init__(self, clients: List[BaseAdsClient]):
        if not clients:
            raise ValueError("At least one client must be provided.")
        self.clients = clients

    def get_aggregated_data(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """
        Собирает, обрабатывает и унифицирует данные от всех клиентов.
        """
        aggregated_result = []
        for client in self.clients:
            try:
                logging.info(f"--- Processing platform: {client.platform_name.upper()} ---")
                campaigns = client.fetch_campaigns(start_date, end_date)

                for campaign_data in campaigns:
                    ads_data = client.fetch_ads(campaign_data["campaign_id"], start_date, end_date)

                    processed_ads = []
                    for ad in ads_data:
                        processed_ad = {
                            "ad_id": ad.get("ad_id"),
                            "ad_name": ad.get("ad_name"),
                            "impressions": ad.get("impressions", 0),
                            "clicks": ad.get("clicks", 0),
                            "spend": ad.get("spend", 0.0)
                        }
                        processed_ads.append(calculate_metrics(processed_ad))

                    unified_campaign = {
                        "platform": client.platform_name,
                        "campaign_id": campaign_data.get("campaign_id"),
                        "name": campaign_data.get("name"),
                        "impressions": campaign_data.get("impressions", 0),
                        "clicks": campaign_data.get("clicks", 0),
                        "spend": campaign_data.get("spend", 0.0),
                        "ads": processed_ads,
                    }
                    aggregated_result.append(unified_campaign)

            except ApiException as e:
                logging.error(f"Failed to fetch data for {client.platform_name}. Reason: {e}")
            except Exception as e:
                logging.error(f"An unexpected critical error occurred for {client.platform_name}: {e}")

        return aggregated_result
