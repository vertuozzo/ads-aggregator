from abc import ABC, abstractmethod
from datetime import date
from typing import List, Dict, Any


class ApiException(Exception):
    """Базовый класс для всех ошибок, связанных с API клиентов."""
    pass


class ApiConnectionError(ApiException):
    """Возникает при проблемах с сетью, таймаутах, недоступности сервиса."""
    pass


class InvalidCredentialsError(ApiException):
    """Возникает при неверных токенах, ключах API, правах доступа."""
    pass


class BaseAdsClient(ABC):
    """
    Абстрактный базовый класс для клиентов рекламных платформ.
    Определяет общий интерфейс для получения данных о кампаниях и креативах.
    """

    def __init__(self, platform_name: str):
        self.platform_name = platform_name

    @abstractmethod
    def fetch_campaigns(self, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """
        Получает список кампаний и их статистику за заданный период.
        В случае ошибки должен вызывать ApiException или его наследников.
        """
        pass

    @abstractmethod
    def fetch_ads(self, campaign_id: str, start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """
        Получает список креативов (объявлений) для конкретной кампании и их статистику.
        В случае ошибки должен вызывать ApiException или его наследников.
        """
        pass
