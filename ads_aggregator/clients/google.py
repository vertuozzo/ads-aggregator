import logging
from datetime import date
from typing import List, Dict, Any

try:
    from google.ads.googleads.client import GoogleAdsClient as GoogleAdsApiClient
    from google.ads.googleads.errors import GoogleAdsException
    from google.oauth2 import service_account
except ImportError:
    class GoogleAdsException(Exception):
        def __init__(self, failure=None): self.failure = failure or {}


    class GoogleAdsApiClient:
        @classmethod
        def load_from_storage(cls, path):
            logging.warning("Google Ads SDK not installed. Running in dummy client mode.")
            return cls()

        @classmethod
        def load_from_dict(cls, config_dict):
            logging.warning("Google Ads SDK not installed. Running in dummy client mode.")
            return cls()

        def get_service(self, service_name):
            class DummyService:
                def search_stream(self, customer_id, query): return []

            return DummyService()

from ads_aggregator.clients.base import BaseAdsClient, ApiConnectionError, InvalidCredentialsError
from ads_aggregator.clients.mock_data import MOCK_GOOGLE_CAMPAIGNS, MOCK_GOOGLE_ADS


class GoogleAdsClient(BaseAdsClient):
    """Клиент для работы с Google Ads API с гибкой конфигурацией."""

    def __init__(self, api_config: Dict[str, Any], mock_api_calls: bool = True):
        super().__init__("google")
        self.client = None
        self.api_config = api_config
        self.mock_api_calls = mock_api_calls
        if not self.mock_api_calls:
            self._initialize_api()

    def _initialize_api(self):
        """
        Инициализирует API, используя конфигурацию для сервисного аккаунта,
        которая передается в SDK для самостоятельной обработки.
        """
        logging.info("Initializing Google Ads API via Service Account...")
        try:
            config_dict = {
                "developer_token": self.api_config['developer_token'],
                "login_customer_id": self.api_config['login_customer_id'],
                "customer_id": self.api_config['customer_id'],
                "json_key_file_path": str(self.api_config['json_key_file_path']),
                "impersonated_email": self.api_config['impersonated_email'],
                "use_proto_plus": True
            }

            self.client = GoogleAdsApiClient.load_from_dict(config_dict)

        except FileNotFoundError:
            raise InvalidCredentialsError(
                f"Service account key file not found at: {self.api_config.get('json_key_file_path')}")
        except KeyError as e:
            raise InvalidCredentialsError(
                f"Missing required key in Google config for service account: {e}. Check config.py.")
        except Exception as e:
            raise InvalidCredentialsError(f"Failed to initialize Google Ads client from service account. Details: {e}")

        logging.info("Google Ads API initialized successfully via Service Account.")

    def _execute_gaql_query(self, query: str) -> List[Any]:
        try:
            if self.client is None:
                raise InvalidCredentialsError("Google Ads client is not initialized.")

            customer_id = self.api_config['customer_id']
            ga_service = self.client.get_service("GoogleAdsService")
            stream = ga_service.search_stream(customer_id=customer_id, query=query)

            return [row for batch in stream for row in batch.results]
        except GoogleAdsException as e:
            error_messages, is_auth_error = [], False
            for error in e.failure.errors:
                if error.error_code.authentication_error or error.error_code.authorization_error:
                    is_auth_error = True
                error_messages.append(error.message)

            if is_auth_error:
                logging.error(f"Google API Auth/Authz Error: {', '.join(error_messages)}")
                raise InvalidCredentialsError(f"Google API: {', '.join(error_messages)}")
            else:
                logging.error(f"Google API query failed: {', '.join(error_messages)}")
                raise ApiConnectionError(f"Google API query failed. Details: {', '.join(error_messages)}")
        except KeyError as e:
            raise InvalidCredentialsError(f"Missing 'customer_id' key in Google config: {e}")
        except Exception as e:
            logging.error(f"An unexpected error occurred with Google API: {e}")
            raise ApiConnectionError(f"An unexpected error occurred with Google API: {e}")

    def fetch_campaigns(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        if self.mock_api_calls:
            logging.info("Using mock data for Google campaigns.")
            return MOCK_GOOGLE_CAMPAIGNS

        start_date_str, end_date_str = start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')
        query = f"""
            SELECT campaign.id, campaign.name, metrics.impressions, metrics.clicks, metrics.cost_micros
            FROM campaign
            WHERE segments.date BETWEEN '{start_date_str}' AND '{end_date_str}'
        """
        logging.info("Fetching real Google campaigns.")
        rows = self._execute_gaql_query(query)

        formatted_campaigns = [
            {
                "campaign_id": str(row.campaign.id),
                "name": row.campaign.name,
                "impressions": row.metrics.impressions,
                "clicks": row.metrics.clicks,
                "spend": row.metrics.cost_micros / 1_000_000.0,
            } for row in rows
        ]
        logging.info(f"Successfully fetched {len(formatted_campaigns)} Google campaigns.")
        return formatted_campaigns

    def fetch_ads(self, campaign_id: str, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        if self.mock_api_calls:
            logging.info(f"Using mock data for Google ads in campaign {campaign_id}.")
            return MOCK_GOOGLE_ADS.get(campaign_id, [])

        raise NotImplementedError("Real Google API call for ads is not implemented.")
