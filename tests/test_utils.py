from typing import List
import pytest
from src.models import Vacancy
from src.utils import (
    sort_vacancies_by_salary,
    get_top_vacancies,
    filter_vacancies_by_keyword,
    parse_salary_range
)


def test_sort_vacancies_by_salary(sample_vacancies: List[Vacancy]) -> None:
    """Тест: сортировка по зарплате — от высокой к низкой, с неуказанной в конце."""
    sorted_vacancies = sort_vacancies_by_salary(sample_vacancies)
    salaries = [v.get_salary_value() for v in sorted_vacancies]
    assert salaries == [
        150000.0,  # B: 150000
        150000.0,  # G: (100000 + 200000) / 2
        120000.0,  # F: от 120000
        100000.0,  # A: 100000
        80000.0,   # E: до 80000
        50000.0,   # C: 50000
        0.0        # D: не указана
    ]

def test_get_top_vacancies_valid_n(sample_vacancies: List[Vacancy]) -> None:
    """Тест: получение топ-N вакансий по зарплате."""
    top = get_top_vacancies(sample_vacancies, 3)
    assert len(top) == 3
    assert top[0].title == "B"  # 150000
    assert top[1].title in ["G", "F"]  # G: 150000 (среднее), F: 120000
    assert top[2].title in ["G", "F", "A"]  # A: 100000


def test_get_top_vacancies_n_greater_than_list(sample_vacancies: List[Vacancy]) -> None:
    """Тест: N больше, чем вакансий — возвращаются все."""
    top = get_top_vacancies(sample_vacancies, 10)
    assert len(top) == len(sample_vacancies)


def test_get_top_vacancies_n_equals_zero() -> None:
    """Тест: n=0 вызывает ValueError."""
    with pytest.raises(ValueError, match="n должно быть положительным числом"):
        get_top_vacancies([], 0)


def test_get_top_vacancies_raises_value_error_for_negative_n() -> None:
    """Тест: N < 0 вызывает ValueError."""
    with pytest.raises(ValueError, match="n должно быть положительным числом"):
        get_top_vacancies([], -1)


def test_get_top_vacancies_raises_value_error_for_zero_n() -> None:
    """Тест: N = 0 вызывает ValueError (по новой логике)."""
    with pytest.raises(ValueError, match="n должно быть положительным числом"):
        get_top_vacancies([], 0)


def test_filter_vacancies_by_keyword_in_title(sample_vacancies: List[Vacancy]) -> None:
    """Тест: фильтрация по ключевому слову в названии."""
    filtered = filter_vacancies_by_keyword(sample_vacancies, "a")
    assert len(filtered) == 1
    assert filtered[0].title == "A"


def test_filter_vacancies_by_keyword_in_description(sample_vacancies: List[Vacancy]) -> None:
    """Тест: фильтрация по ключевому слову в описании."""
    # Добавим описание на лету
    sample_vacancies[1]._description = "Работа с Python"
    filtered = filter_vacancies_by_keyword(sample_vacancies, "python")
    assert len(filtered) == 1
    assert filtered[0].title == "B"


def test_filter_vacancies_by_keyword_case_insensitive(sample_vacancies: List[Vacancy]) -> None:
    """Тест: фильтрация не зависит от регистра."""
    filtered = filter_vacancies_by_keyword(sample_vacancies, "b")
    assert len(filtered) == 1
    assert filtered[0].title == "B"


def test_filter_vacancies_by_keyword_no_match(sample_vacancies: List[Vacancy]) -> None:
    """Тест: нет совпадений — возвращается пустой список."""
    filtered = filter_vacancies_by_keyword(sample_vacancies, "xyz")
    assert filtered == []


def test_filter_vacancies_by_keyword_empty_string_returns_all(sample_vacancies: List[Vacancy]) -> None:
    """Тест: пустое ключевое слово — возвращаются все вакансии."""
    filtered = filter_vacancies_by_keyword(sample_vacancies, "")
    assert len(filtered) == len(sample_vacancies)


def test_filter_vacancies_by_keyword_whitespace_returns_all(sample_vacancies: List[Vacancy]) -> None:
    """Тест: пробельное ключевое слово — возвращаются все."""
    filtered = filter_vacancies_by_keyword(sample_vacancies, "   ")
    assert len(filtered) == len(sample_vacancies)


def test_parse_salary_range_from_single_number() -> None:
    """Тест: разбор одиночного числа."""
    assert parse_salary_range("100000") == (100000.0, 100000.0)


def test_parse_salary_range_from_single_number_with_spaces() -> None:
    """Тест: разбор числа с пробелами."""
    assert parse_salary_range("100 000") == (100000.0, 100000.0)


def test_parse_salary_range_from_single_number_with_comma() -> None:
    """Тест: разбор числа с запятой."""
    assert parse_salary_range("100,000") == (100000.0, 100000.0)


def test_parse_salary_range_from_range_with_dash() -> None:
    """Тест: разбор диапазона с дефисом."""
    assert parse_salary_range("100000 - 200000") == (100000.0, 200000.0)


def test_parse_salary_range_from_range_with_commas() -> None:
    """Тест: разбор диапазона с запятыми."""
    assert parse_salary_range("100,000 - 200,000") == (100000.0, 200000.0)


def test_parse_salary_range_from_range_with_mixed_format() -> None:
    """Тест: разбор смешанного формата."""
    assert parse_salary_range("90 000 - 110,000") == (90000.0, 110000.0)


def test_parse_salary_range_with_from_keyword() -> None:
    """Тест: разбор 'от X'."""
    assert parse_salary_range("от 120000") == (120000.0, 120000.0)


def test_parse_salary_range_with_to_keyword() -> None:
    """Тест: разбор 'до X'."""
    assert parse_salary_range("до 80000") == (80000.0, 80000.0)


def test_parse_salary_range_handles_russian_whitespace() -> None:
    """Тест: разбор с неразрывным пробелом (например, из HTML)."""
    assert parse_salary_range("100\u00A0000") == (100000.0, 100000.0)  # Неразрывный пробел


def test_parse_salary_range_returns_zero_for_empty_string() -> None:
    """Тест: пустая строка — возвращает (0.0, 0.0)."""
    assert parse_salary_range("") == (0.0, 0.0)


def test_parse_salary_range_returns_zero_for_none() -> None:
    """Тест: None — возвращает (0.0, 0.0)."""
    assert parse_salary_range(None) == (0.0, 0.0)  # type: ignore


def test_parse_salary_range_returns_zero_for_invalid_text() -> None:
    """Тест: не содержит чисел — возвращает (0.0, 0.0)."""
    assert parse_salary_range("договорная") == (0.0, 0.0)


def test_parse_salary_range_returns_zero_for_not_specified() -> None:
    """Тест: 'не указана' — возвращает (0.0, 0.0)."""
    assert parse_salary_range("Зарплата не указана") == (0.0, 0.0)