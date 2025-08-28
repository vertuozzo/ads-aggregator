import logging
from datetime import date
from typing import List, Dict, Any

try:
    from facebook_business.api import FacebookAdsApi
    from facebook_business.adobjects.adaccount import AdAccount
    from facebook_business.adobjects.campaign import Campaign
    from facebook_business.exceptions import FacebookRequestError
except ImportError:
    class FacebookRequestError(Exception):
        def api_error_code(self): return -1

        def api_error_message(self): return "Facebook SDK not installed"

from ads_aggregator.clients.base import BaseAdsClient, ApiConnectionError, InvalidCredentialsError
from ads_aggregator.clients.mock_data import MOCK_META_CAMPAIGNS, MOCK_META_ADS


class MetaAdsClient(BaseAdsClient):
    """Клиент для работы с Meta (Facebook) Marketing API с обработкой ошибок."""

    def __init__(self, api_config: Dict[str, Any], mock_api_calls: bool = True):
        super().__init__("meta")
        self.api_config = api_config
        self.mock_api_calls = mock_api_calls
        if not self.mock_api_calls:
            self._initialize_api()

    def _initialize_api(self):
        """Инициализирует API и проверяет наличие ключей в конфиге."""
        logging.info("Initializing Meta Ads API...")
        try:
            FacebookAdsApi.init(
                app_id=self.api_config['app_id'],
                app_secret=self.api_config['app_secret'],
                access_token=self.api_config['access_token'],
            )
        except KeyError as e:
            raise InvalidCredentialsError(f"Missing key in Meta config: {e}")
        except NameError:
            raise ImportError("Please install 'facebook-business' to use MetaAdsClient in non-mock mode.")
        logging.info("Meta Ads API initialized successfully.")

    def fetch_campaigns(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        if self.mock_api_calls:
            logging.info("Using mock data for Meta campaigns.")
            return MOCK_META_CAMPAIGNS

        try:
            logging.info(f"Fetching real Meta campaigns for ad account {self.api_config.get('ad_account_id')}")
            account = AdAccount(self.api_config['ad_account_id'])

            params = {
                'time_range': {'since': start_date.isoformat(), 'until': end_date.isoformat()},
                'level': 'campaign',
            }
            fields = [
                'campaign_id',
                'campaign_name',
                'impressions',
                'clicks',
                'spend',
            ]

            insights = account.get_insights(params=params, fields=fields)

            # Если ответ пустой, insights будет пустым итератором, и цикл вернет [].
            # Это штатная ситуация, не ошибка.
            formatted_campaigns = [
                {
                    "campaign_id": c['campaign_id'],
                    "name": c['campaign_name'],
                    "impressions": int(c['impressions']),
                    "clicks": int(c['clicks']),
                    "spend": float(c['spend']),
                } for c in insights
            ]
            logging.info(f"Successfully fetched {len(formatted_campaigns)} Meta campaigns.")
            return formatted_campaigns

        except FacebookRequestError as e:
            # Код 190 - одна из самых частых ошибок (невалидный/просроченный токен)
            # Код 100 - часто связан с неверными параметрами или правами доступа
            if e.api_error_code() in [100, 190]:
                logging.error(f"Meta API authentication/permission error: {e.api_error_message()}")
                raise InvalidCredentialsError(f"Meta API: {e.api_error_message()}")
            else:
                logging.error(f"Meta API connection error: {e.api_error_message()}")
                raise ApiConnectionError(f"Meta API request failed: {e}")
        except KeyError as e:
            raise InvalidCredentialsError(f"Missing 'ad_account_id' in Meta config: {e}")
        except Exception as e:
            # Обработка прочих ошибок (например, сетевых)
            logging.error(f"An unexpected error occurred with Meta API: {e}")
            raise ApiConnectionError(f"An unexpected error occurred with Meta API: {e}")

    def fetch_ads(self, campaign_id: str, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        if self.mock_api_calls:
            logging.info(f"Using mock data for Meta ads in campaign {campaign_id}.")
            return MOCK_META_ADS.get(campaign_id, [])

        try:
            logging.info(f"Fetching real Meta ads for campaign {campaign_id}")
            campaign = Campaign(campaign_id)
            params = {
                'time_range': {'since': start_date.isoformat(), 'until': end_date.isoformat()},
                'level': 'ad',
            }
            fields = [
                'ad_id',
                'ad_name',
                'impressions',
                'clicks',
                'spend',
            ]
            insights = campaign.get_insights(params=params, fields=fields)

            formatted_ads = [
                {
                    "ad_id": ad['ad_id'],
                    "ad_name": ad['ad_name'],
                    "impressions": int(ad['impressions']),
                    "clicks": int(ad['clicks']),
                    "spend": float(ad['spend']),
                } for ad in insights
            ]
            logging.info(f"Successfully fetched {len(formatted_ads)} Meta ads for campaign {campaign_id}.")
            return formatted_ads
        except FacebookRequestError as e:
            if e.api_error_code() in [100, 190]:
                raise InvalidCredentialsError(f"Meta API: {e.api_error_message()}")
            else:
                raise ApiConnectionError(f"Meta API request failed: {e}")
        except Exception as e:
            raise ApiConnectionError(f"An unexpected error occurred with Meta API for ads: {e}")
