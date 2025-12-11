from typing import Any, Dict, List
import pytest
from src.models import Vacancy


def test_vacancy_init_valid_data() -> None:
    """Тест инициализации с корректными данными."""
    vacancy = Vacancy(
        name="Разработчик",
        url="https://hh.ru/vacancy/1",
        salary={"from": 100000, "to": 150000, "currency": "RUR"},
        description="Работа с Python"
    )
    assert vacancy.name == "Разработчик"
    assert vacancy.url == "https://hh.ru/vacancy/1"
    assert vacancy.salary == '100000 - 150000 RUR'
    assert vacancy.description == "Работа с Python"


def test_vacancy_init_empty_title_raises_value_error() -> None:
    """Тест: пустое название вызывает ValueError."""
    with pytest.raises(ValueError, match="Название вакансии не может быть пустым"):
        Vacancy(name="", url="https://hh.ru/vacancy/1")


def test_vacancy_init_whitespace_title_raises_value_error() -> None:
    """Тест: название из пробелов вызывает ValueError."""
    with pytest.raises(ValueError, match="Название вакансии не может быть пустым"):
        Vacancy(name="   ", url="https://hh.ru/vacancy/1")


def test_vacancy_init_empty_url_raises_value_error() -> None:
    """Тест: пустой URL вызывает ValueError."""
    with pytest.raises(ValueError, match="URL вакансии не может быть пустым"):
        Vacancy(name="Разработчик", url="")


def test_vacancy_init_valid_http_url() -> None:
    """Тест: URL с http:// должен быть принят."""
    vacancy = Vacancy(name="Разработчик", url="http://example.com")
    assert vacancy.url == "http://example.com"


def test_vacancy_init_salary_none() -> None:
    """Тест: salary=None устанавливает 'Зарплата не указана'."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary=None)
    assert vacancy.salary == "Зарплата не указана"


def test_vacancy_init_salary_empty_string() -> None:
    """Тест: salary='' устанавливает 'Зарплата не указана'."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary="")
    assert vacancy.salary == "Зарплата не указана"


def test_vacancy_init_salary_whitespace_string() -> None:
    """Тест: устанавливает 'Зарплата не указана'."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary="   ")
    assert vacancy.salary == "Зарплата не указана"


def test_vacancy_init_description_none() -> None:
    """Тест: description=None устанавливает пустую строку."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", description=None)
    assert vacancy.description == ""


def test_vacancy_get_salary_value_no_salary() -> None:
    """Тест: get_salary_value() возвращает 0.0, если зарплата не указана."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary=None)
    assert vacancy.get_salary_value() == 0.0


def test_vacancy_get_salary_value_single_number() -> None:
    """Тест: извлечение числа из строки '100000'."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary={"from": 100000, "currency": "RUR"})
    assert vacancy.get_salary_value() == 100000.0


def test_vacancy_get_salary_value_with_spaces() -> None:
    """Тест: извлечение числа из строки '100 000'."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    assert vacancy.get_salary_value() == 125000.0


def test_vacancy_get_salary_value_up_to() -> None:
    """Тест: извлечение числа из строки 'до 80000'."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary={"to": 80000, "currency": "RUR"})
    assert vacancy.get_salary_value() == 80000.0


def test_vacancy_get_salary_value_no_digits() -> None:
    """Тест: если в зарплате нет цифр, возвращает 0.0."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary="договорная")
    assert vacancy.get_salary_value() == 0.0


def test_vacancy_eq_same_salary() -> None:
    """Тест: две вакансии с одинаковой зарплатой равны."""
    v1 = Vacancy(name="A", url="url1", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    v2 = Vacancy(name="B", url="url2", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    assert v1 == v2


def test_vacancy_eq_different_salary() -> None:
    """Тест: вакансии с разной зарплатой не равны."""
    v1 = Vacancy(name="A", url="url1", salary={"from": 100000, "to": 110000, "currency": "RUR"})
    v2 = Vacancy(name="B", url="url2", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    assert v1 != v2


def test_vacancy_eq_with_non_vacancy_returns_not_implemented() -> None:
    """Тест: сравнение с не-Vacancy возвращает NotImplemented."""
    vacancy = Vacancy(name="A", url="url1")
    assert vacancy.__eq__("not a vacancy") is NotImplemented


def test_vacancy_lt_less_than() -> None:
    """Тест: операция < работает корректно."""
    v1 = Vacancy(name="A", url="url1", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    v2 = Vacancy(name="B", url="url2", salary={"from": 100000, "to": 170000, "currency": "RUR"})
    assert v1 < v2


def test_vacancy_lt_greater_than() -> None:
    """Тест: операция < возвращает False при большей зарплате."""
    v1 = Vacancy(name="A", url="url1", salary={"from": 100000, "to": 170000, "currency": "RUR"})
    v2 = Vacancy(name="B", url="url2", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    assert not (v1 < v2)


def test_vacancy_lt_with_non_vacancy_returns_not_implemented() -> None:
    """Тест: < с не-Vacancy возвращает NotImplemented."""
    vacancy = Vacancy(name="A", url="url1")
    assert vacancy.__lt__(123) is NotImplemented


def test_vacancy_le_less_than() -> None:
    """Тест: операция <= при строгом неравенстве."""
    v1 = Vacancy(name="A", url="url1", salary={"from": 90000, "to": 150000, "currency": "RUR"})
    v2 = Vacancy(name="B", url="url2", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    assert v1 <= v2


def test_vacancy_le_equal() -> None:
    """Тест: операция <= при равных зарплатах."""
    v1 = Vacancy(name="A", url="url1", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    v2 = Vacancy(name="B", url="url2", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    assert v1 <= v2


def test_vacancy_le_greater_than() -> None:
    """Тест: операция <= при большей зарплате."""
    v1 = Vacancy(name="A", url="url1", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    v2 = Vacancy(name="B", url="url2", salary={"from": 90000, "to": 150000, "currency": "RUR"})
    assert not (v1 <= v2)


def test_vacancy_le_with_non_vacancy_returns_not_implemented() -> None:
    """Тест: <= с не-Vacancy возвращает NotImplemented."""
    vacancy = Vacancy(name="A", url="url1")
    assert vacancy.__le__([]) is NotImplemented


def test_vacancy_str_representation() -> None:
    """Тест строкового представления."""
    vacancy = Vacancy(name="Разработчик", url="https://hh.ru/vacancy/1", salary={"from": 100000, "to": 150000, "currency": "RUR"})
    assert str(vacancy) == '"Разработчик" - 100000 - 150000 RUR (https://hh.ru/vacancy/1)'


def test_vacancy_to_dict() -> None:
    """Тест преобразования в словарь."""
    vacancy = Vacancy(
        name="Разработчик",
        url="https://hh.ru/vacancy/1",
        salary={"from": 100000, "to": 150000, "currency": "RUR"},
        description="На удаленку"
    )
    expected: Dict[str, Any] = {
        "name": "Разработчик",
        "url": "https://hh.ru/vacancy/1",
        "salary": "100000 - 150000 RUR",
        "description": "На удаленку"
    }
    assert vacancy.to_dict() == expected


def test_vacancy_from_dict() -> None:
    """Тест создания объекта из словаря."""
    data: Dict[str, Any] = {
        "name": "Разработчик",
        "url": "https://hh.ru/vacancy/1",
        "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
        "description": "На удаленку"
    }
    vacancy = Vacancy.from_dict(data)
    assert vacancy.name == "Разработчик"
    assert vacancy.url == "https://hh.ru/vacancy/1"
    assert vacancy.salary == "100000 - 150000 RUR"
    assert vacancy.description == "На удаленку"


def test_vacancy_from_dict_optional_fields_missing() -> None:
    """Тест: from_dict работает, если salary и description отсутствуют."""
    data: Dict[str, Any] = {
        "name": "Разработчик",
        "url": "https://hh.ru/vacancy/1"
    }
    vacancy = Vacancy.from_dict(data)
    assert vacancy.salary == "Зарплата не указана"
    assert vacancy.description == ""


def test_vacancy_cast_to_object_list() -> None:
    """Тест преобразования списка словарей в список объектов Vacancy."""
    data: List[Dict[str, Any]] = [
        {"name": "A", "url": "url1", "salary": {"from": 100000, "to": 150000, "currency": "RUR"}},
        {"name": "B", "url": "url2", "salary": {"from": 80000, "to": 150000, "currency": "RUR"}}
    ]
    vacancies = Vacancy.cast_to_object_list(data)
    assert len(vacancies) == 2
    assert isinstance(vacancies[0], Vacancy)
    assert vacancies[0].name == "A"
    assert vacancies[1].salary == "80000 - 150000 RUR"


def test_vacancy_cast_to_object_list_empty_list() -> None:
    """Тест: cast_to_object_list с пустым списком."""
    vacancies = Vacancy.cast_to_object_list([])
    assert vacancies == []


def test_vacancy_cast_to_object_list_with_missing_fields() -> None:
    """Тест: cast_to_object_list обрабатывает словари с отсутствующими необязательными полями."""
    data: List[Dict[str, Any]] = [
        {"name": "A", "url": "url1"},
        {"name": "B", "url": "url2", "description": "Описание"}
    ]
    vacancies = Vacancy.cast_to_object_list(data)
    assert vacancies[0].salary == "Зарплата не указана"
    assert vacancies[1].description == "Описание"


def test_vacancy_slots_prevents_attribute_creation() -> None:
    """Тест: __slots__ предотвращает добавление произвольных атрибутов."""
    vacancy = Vacancy(name="A", url="url1")
    with pytest.raises(AttributeError):
        vacancy.extra_attr = "test"