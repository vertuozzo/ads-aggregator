from datetime import date
from typing import List, Dict, Any

from ads_aggregator.clients.base import BaseAdsClient, ApiConnectionError, InvalidCredentialsError
from ads_aggregator.clients.mock_data import MOCK_TIKTOK_CAMPAIGNS, MOCK_TIKTOK_ADS


class TikTokAdsClient(BaseAdsClient):
    """
    Пример расширения системы: клиент для TikTok Ads API.
    Реальная логика SDK здесь опущена, но структура полностью готова.
    """

    def __init__(self, api_config: Dict[str, Any], mock_api_calls: bool = True):
        super().__init__("tiktok")
        self.api_config = api_config
        self.mock_api_calls = mock_api_calls
        if not self.mock_api_calls:
            self._initialize_api()

    def _initialize_api(self):
        try:
            # Здесь могла бы быть инициализация клиента TikTok SDK
            # tiktok_client = TikTokClient(app_id=self.api_config['app_id'], ...)
            pass
        except KeyError as e:
            raise InvalidCredentialsError(f"Missing key in TikTok config: {e}")

    def fetch_campaigns(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        if self.mock_api_calls:
            return MOCK_TIKTOK_CAMPAIGNS

        raise ApiConnectionError("Real TikTok API call is not implemented.")

    def fetch_ads(self, campaign_id: str, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        if self.mock_api_calls:
            return MOCK_TIKTOK_ADS.get(campaign_id, [])

        raise ApiConnectionError("Real TikTok API call for ads is not implemented.")
