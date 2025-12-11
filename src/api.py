from abc import ABC, abstractmethod
import requests
from typing import List, Dict, Any


class VacancyAPI(ABC):
    """Абстрактный класс для работы с API вакансий."""

    @abstractmethod
    def connect(self) -> bool:
        """Установить соединение с API."""
        pass

    @abstractmethod
    def get_vacancies(self, query: str, per_page: int = 10) -> List[Dict[str, Any]]:
        """Получить вакансии по запросу."""
        pass


class HeadHunterAPI(VacancyAPI):
    """Реализация API для hh.ru."""

    def __init__(self):
        self._base_url = "https://api.hh.ru/vacancies"
        self._headers = {"User-Agent": "HH-Vacancies-App/1.0"}
        self._session = requests.Session()  # Используем сессию для повторного использования соединений
        self._session.headers.update(self._headers)  # Устанавливаем заголовки на уровне сессии

    def connect(self) -> bool:
        """Проверить соединение с API."""
        try:
            response = self._session.head(self._base_url, timeout=5)
            return response.status_code in (200, 204)
        except requests.RequestException:
            return False

    def get_vacancies(self, query: str, per_page: int = 10) -> List[Dict[str, Any]]:
        """
        Получить вакансии с hh.ru.

        Args:
            query: поисковый запрос
            per_page: количество вакансий на страницу (максимум 100 согласно API hh.ru)

        Returns:
            Список вакансий в формате словаря

        Raises:
            ConnectionError: при ошибке подключения или сбое API
            ValueError: если параметры некорректны
        """
        if not query.strip():
            raise ValueError("Поисковый запрос не может быть пустым")

        if per_page < 1 or per_page > 100:
            raise ValueError("per_page должен быть от 1 до 100")

        if not self.connect():
            raise ConnectionError("Не удалось подключиться к API hh.ru")

        params = {
            "text": query.strip(),
            "per_page": per_page,
            "page": 0
        }

        try:
            response = self._session.get(self._base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get("items", [])
        except requests.RequestException as e:
            raise ConnectionError(f"Ошибка при обращении к API: {e}")
        except ValueError as e:
            raise ConnectionError(f"Ошибка при разборе JSON: {e}")