from typing import Optional, Any, List, Dict
import re


class Vacancy:
    """Модель вакансии с валидацией и сравнением по зарплате."""

    __slots__ = ("_title", "_url", "_salary", "_description")

    def __init__(
            self,
            title: str,
            url: str,
            salary: Optional[str] = None,
            description: Optional[str] = None
    ):
        self._title = self._validate_title(title)
        self._url = self._validate_url(url)  # Теперь принимает любые строки
        self._salary = self._validate_salary(salary)
        self._description = description or ""

    @staticmethod
    def _validate_title(value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Название вакансии не может быть пустым")
        return value.strip()

    @staticmethod
    def _validate_url(value: str) -> str:
        if not value or not value.strip():
            raise ValueError("URL вакансии не может быть пустым")
        return value.strip()

    @staticmethod
    def _validate_salary(value: Optional[str]) -> str:
        if value is None or not value.strip():
            return "Зарплата не указана"
        return value.strip()

    @property
    def title(self) -> str:
        return self._title

    @property
    def url(self) -> str:
        return self._url

    @property
    def salary(self) -> str:
        return self._salary

    @property
    def description(self) -> str:
        return self._description

    def get_salary_value(self) -> float:
        if self._salary == "Зарплата не указана":
            return 0.0

        cleaned = self._salary.replace(",", "").replace("\u00A0", "")
        numbers = re.findall(r"\d+", cleaned)

        if not numbers:
            return 0.0  # <-- ЭТОТ БЫЛ ПРОПУЩЕН

        if "-" in cleaned and len(numbers) >= 2:
            return (float("".join(numbers[0])) + float("".join(numbers[1]))) / 2

        return float("".join(numbers))

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.get_salary_value() == other.get_salary_value()

    def __lt__(self, other: Any) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.get_salary_value() < other.get_salary_value()

    def __le__(self, other: Any) -> bool:
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.get_salary_value() <= other.get_salary_value()

    def __str__(self) -> str:
        """Человекочитаемое представление вакансии."""
        return f'"{self._title}" - {self._salary} ({self._url})'

    def __repr__(self) -> str:
        """Представление объекта для отладки."""
        return f"Vacancy(title={self._title!r}, url={self._url!r}, salary={self._salary!r})"

    def to_dict(self) -> Dict[str, Any]:
        """Преобразовать вакансию в словарь для сохранения."""
        return {
            "title": self._title,
            "url": self._url,
            "salary": self._salary,
            "description": self._description
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Vacancy':
        """Создать вакансию из словаря."""
        return cls(
            title=data["title"],
            url=data["url"],
            salary=data.get("salary"),
            description=data.get("description")
        )

    @classmethod
    def cast_to_object_list(cls, vacancies_data: List[Dict[str, Any]]) -> List['Vacancy']:
        """
        Преобразовать список словарей в список объектов Vacancy.

        Args:
            vacancies_data: список словарей с данными о вакансиях

        Returns:
            Список объектов Vacancy
        """
        return [cls.from_dict(item) for item in vacancies_data]