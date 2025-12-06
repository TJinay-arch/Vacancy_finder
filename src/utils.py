from typing import List, Optional
from src.models import Vacancy
import re


def sort_vacancies_by_salary(vacancies: List[Vacancy]) -> List[Vacancy]:
    """
    Отсортировать вакансии по зарплате (по убыванию).
    Вакансии с неуказанной зарплатой идут последними.
    """
    return sorted(vacancies, key=lambda v: v.get_salary_value(), reverse=True)


def get_top_vacancies(vacancies: list[Vacancy], n: int) -> list[Vacancy]:
    """
    Возвращает топ-N вакансий по зарплате.
    n должно быть положительным числом.
    """
    if n < 1:
        raise ValueError("n должно быть положительным числом")
    sorted_vacancies = sorted(vacancies, key=lambda v: v.get_salary_value(), reverse=True)
    return sorted_vacancies[:n]

def filter_vacancies_by_keyword(vacancies: List[Vacancy], keyword: str) -> List[Vacancy]:
    """
    Отфильтровать вакансии по ключевому слову (без учёта регистра и частичное совпадение).

    Args:
        vacancies: Список вакансий
        keyword: Ключевое слово для поиска в названии и описании

    Returns:
        Список вакансий, содержащих ключевое слово
    """
    if not keyword.strip():
        return vacancies  # Возвращаем все вакансии, если ключевое слово пустое

    keyword = keyword.strip().lower()
    return [
        v for v in vacancies
        if keyword in v.title.lower() or keyword in v.description.lower()
    ]


def parse_salary_range(salary_str: Optional[str]) -> tuple[float, float]:
    """
    Разбирает строку с зарплатой и возвращает (min, max).
    """
    if not salary_str or salary_str == "Зарплата не указана":
        return 0.0, 0.0

    cleaned = salary_str.replace(",", "").replace("\u00A0", "")
    numbers = re.findall(r"\d+", cleaned)

    if not numbers:
        return 0.0, 0.0

    # Диапазон
    if "-" in cleaned and len(numbers) >= 2:
        min_val = float("".join(re.findall(r"\d+", cleaned.split("-", 1)[0].strip())))
        max_val = float("".join(re.findall(r"\d+", cleaned.split("-", 1)[1].strip())))
        return min_val, max_val

    # Одинаковые min и max для всех случаев
    value = float("".join(numbers))
    return value, value