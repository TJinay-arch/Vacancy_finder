from typing import Optional, Any, List, Dict
import re


class Vacancy:
    """Модель вакансии с валидацией и сравнением по зарплате."""

    __slots__ = ("_name", "_url", "_salary", "_description")

    def __init__(
            self,
            name: str,
            url: str,
            salary: Dict[str, int] | str = None,
            description: Optional[str] = None
    ):
        self._name = self._validate_name(name)
        self._url = self._validate_url(url)  # Теперь принимает любые строки
        self._salary = self._validate_salary(salary)
        self._description = description or ""

    @staticmethod
    def _validate_name(value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Название вакансии не может быть пустым")
        return value.strip()

    @staticmethod
    def _validate_url(value: str) -> str:
        if not value or not value.strip():
            raise ValueError("URL вакансии не может быть пустым")
        return value.strip()

    @staticmethod
    def _validate_salary(value: Dict[str, Any]) -> str:
        if not value:
            return "Зарплата не указана"

        if isinstance(value, str):
            if not value.strip():
                return "Зарплата не указана"

        if isinstance(value, dict):
            salary_from = value.get("from")
            salary_to = value.get("to")
            currency = value.get("currency", "")

            if salary_from and salary_to:
                return f"{salary_from} - {salary_to} {currency}"
            elif salary_from:
                return f"от {salary_from} {currency}"
            elif salary_to:
                return f"до {salary_to} {currency}"

        return "Зарплата не указана"

    @property
    def name(self) -> str:
        return self._name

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
            return 0.0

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
        return f'"{self._name}" - {self._salary} ({self._url})'

    def __repr__(self) -> str:
        """Представление объекта для отладки."""
        return f"Vacancy(name={self._name!r}, url={self._url!r}, salary={self._salary!r})"

    def to_dict(self) -> Dict[str, Any]:
        """Преобразовать вакансию в словарь для сохранения."""
        return {
            "name": self._name,
            "url": self._url,
            "salary": self._salary,
            "description": self._description
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Vacancy':
        """Создать вакансию из словаря."""
        return cls(
            name=data["name"],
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