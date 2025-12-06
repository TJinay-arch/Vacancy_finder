from abc import ABC, abstractmethod
from typing import List, Dict, Any
import json
import os
from src.models import Vacancy


class Storage(ABC):
    """Абстрактный класс для хранения вакансий."""

    @abstractmethod
    def add_vacancy(self, vacancy: Vacancy) -> None:
        """Добавить вакансию."""
        pass

    @abstractmethod
    def get_vacancies(self, **filters) -> List[Vacancy]:
        """Получить вакансии по фильтрам."""
        pass

    @abstractmethod
    def delete_vacancy(self, vacancy: Vacancy) -> bool:
        """Удалить вакансию. Возвращает True, если успешно удалена."""
        pass


class JSONStorage(Storage):
    """Хранение вакансий в JSON-файле с поддержкой вложенных директорий и безопасной записью."""

    def __init__(self, filename: str = "data/vacancies.json"):
        self._filename = filename
        # Создаём директорию, если её нет
        os.makedirs(os.path.dirname(self._filename), exist_ok=True)

        # Инициализируем файл, если он не существует
        if not os.path.exists(self._filename):
            self._save_data([])

    def _load_data(self) -> List[Dict[str, Any]]:
        """Загрузить данные из JSON-файла. Обрабатывает отсутствие файла и его повреждение."""
        if not os.path.exists(self._filename):
            return []

        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, PermissionError, OSError) as e:
            print(f"Ошибка чтения файла {self._filename}: {e}")
            return []

    def _save_data(self, data: List[Dict[str, Any]]) -> None:
        """Сохранить данные в JSON-файл с безопасным режимом записи."""
        try:
            # Записываем во временный файл, затем переименовываем — это предотвращает потерю данных при сбоях
            temp_filename = self._filename + ".tmp"
            with open(temp_filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(temp_filename, self._filename)  # Атомарная замена
        except (PermissionError, OSError) as e:
            raise OSError(f"Не удалось сохранить данные в {self._filename}: {e}")

    def add_vacancy(self, vacancy: Vacancy) -> None:
        """
        Добавить вакансию в хранилище.
        Не добавляет дубликаты по URL.
        """
        if not isinstance(vacancy, Vacancy):
            raise TypeError("Можно добавлять только объекты Vacancy")

        data = self._load_data()
        vacancy_dict = vacancy.to_dict()

        # Проверка на дубликат по URL
        if any(item["url"] == vacancy_dict["url"] for item in data):
            return

        data.append(vacancy_dict)
        self._save_data(data)

    def get_vacancies(self, **filters) -> List[Vacancy]:
        """
        Получить вакансии по фильтрам.
        Поддерживаемые фильтры:
        - keyword: ищет в названии и описании (без учёта регистра)
        - min_salary: минимальная зарплата (включительно)
        - title: фильтр по точному или частичному совпадению названия
        """
        data = self._load_data()
        result: List[Vacancy] = []

        keyword = filters.get("keyword", "").lower()
        min_salary = filters.get("min_salary", float("-inf"))
        title_filter = filters.get("title", "").lower()

        for item in data:
            vacancy = Vacancy.from_dict(item)

            # Фильтр по ключевому слову в названии или описании
            if keyword:
                if (keyword not in vacancy.title.lower() and
                        keyword not in vacancy.description.lower()):
                    continue

            # Фильтр по минимальной зарплате
            if vacancy.get_salary_value() < min_salary:
                continue

            # Фильтр по названию
            if title_filter and title_filter not in vacancy.title.lower():
                continue

            result.append(vacancy)

        return result

    def delete_vacancy(self, vacancy: Vacancy) -> bool:
        """
        Удалить вакансию по URL.
        Returns:
            True, если вакансия была найдена и удалена, иначе False
        """
        if not isinstance(vacancy, Vacancy):
            raise TypeError("Можно удалять только объекты Vacancy")

        data = self._load_data()
        url_to_delete = vacancy.url

        initial_count = len(data)
        filtered_data = [item for item in data if item["url"] != url_to_delete]
        if len(filtered_data) < initial_count:
            self._save_data(filtered_data)
            return True
        return False