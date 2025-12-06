from typing import Any, Dict, List
import pytest
from src.models import Vacancy


def test_vacancy_init_valid_data() -> None:
    """Тест инициализации с корректными данными."""
    vacancy = Vacancy(
        title="Разработчик",
        url="https://hh.ru/vacancy/1",
        salary="100 000",
        description="Работа с Python"
    )
    assert vacancy.title == "Разработчик"
    assert vacancy.url == "https://hh.ru/vacancy/1"
    assert vacancy.salary == "100 000"
    assert vacancy.description == "Работа с Python"


def test_vacancy_init_empty_title_raises_value_error() -> None:
    """Тест: пустое название вызывает ValueError."""
    with pytest.raises(ValueError, match="Название вакансии не может быть пустым"):
        Vacancy(title="", url="https://hh.ru/vacancy/1")


def test_vacancy_init_whitespace_title_raises_value_error() -> None:
    """Тест: название из пробелов вызывает ValueError."""
    with pytest.raises(ValueError, match="Название вакансии не может быть пустым"):
        Vacancy(title="   ", url="https://hh.ru/vacancy/1")


def test_vacancy_init_empty_url_raises_value_error() -> None:
    """Тест: пустой URL вызывает ValueError."""
    with pytest.raises(ValueError, match="URL вакансии не может быть пустым"):
        Vacancy(title="Разработчик", url="")


def test_vacancy_init_valid_http_url() -> None:
    """Тест: URL с http:// должен быть принят."""
    vacancy = Vacancy(title="Разработчик", url="http://example.com")
    assert vacancy.url == "http://example.com"


def test_vacancy_init_salary_none() -> None:
    """Тест: salary=None устанавливает 'Зарплата не указана'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary=None)
    assert vacancy.salary == "Зарплата не указана"


def test_vacancy_init_salary_empty_string() -> None:
    """Тест: salary='' устанавливает 'Зарплата не указана'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="")
    assert vacancy.salary == "Зарплата не указана"


def test_vacancy_init_salary_whitespace_string() -> None:
    """Тест: устанавливает 'Зарплата не указана'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="   ")
    assert vacancy.salary == "Зарплата не указана"


def test_vacancy_init_description_none() -> None:
    """Тест: description=None устанавливает пустую строку."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", description=None)
    assert vacancy.description == ""


def test_vacancy_get_salary_value_no_salary() -> None:
    """Тест: get_salary_value() возвращает 0.0, если зарплата не указана."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary=None)
    assert vacancy.get_salary_value() == 0.0


def test_vacancy_get_salary_value_single_number() -> None:
    """Тест: извлечение числа из строки '100000'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="100000")
    assert vacancy.get_salary_value() == 100000.0


def test_vacancy_get_salary_value_with_spaces() -> None:
    """Тест: извлечение числа из строки '100 000'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="100 000")
    assert vacancy.get_salary_value() == 100000.0


def test_vacancy_get_salary_value_with_words() -> None:
    """Тест: извлечение числа из строки 'от 50000'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="от 50000")
    assert vacancy.get_salary_value() == 50000.0


def test_vacancy_get_salary_value_up_to() -> None:
    """Тест: извлечение числа из строки 'до 80000'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="до 80000")
    assert vacancy.get_salary_value() == 80000.0


def test_vacancy_get_salary_value_range() -> None:
    """Тест: извлечение среднего из диапазона '100000 - 200000'."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="100000 - 200000")
    assert vacancy.get_salary_value() == 150000.0


def test_vacancy_get_salary_value_comma_in_number() -> None:
    """Тест: обработка чисел с запятыми (например, '100,000') — не влияет на цифры."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="100,000")
    assert vacancy.get_salary_value() == 100000.0


def test_vacancy_get_salary_value_no_digits() -> None:
    """Тест: если в зарплате нет цифр, возвращает 0.0."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="договорная")
    assert vacancy.get_salary_value() == 0.0


def test_vacancy_get_salary_value_only_letters() -> None:
    """Тест: только буквы — возвращает 0.0."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="не указано")
    assert vacancy.get_salary_value() == 0.0


def test_vacancy_eq_same_salary() -> None:
    """Тест: две вакансии с одинаковой зарплатой равны."""
    v1 = Vacancy(title="A", url="url1", salary="100000")
    v2 = Vacancy(title="B", url="url2", salary="100000")
    assert v1 == v2


def test_vacancy_eq_different_salary() -> None:
    """Тест: вакансии с разной зарплатой не равны."""
    v1 = Vacancy(title="A", url="url1", salary="90000")
    v2 = Vacancy(title="B", url="url2", salary="100000")
    assert v1 != v2


def test_vacancy_eq_with_non_vacancy_returns_not_implemented() -> None:
    """Тест: сравнение с не-Vacancy возвращает NotImplemented."""
    vacancy = Vacancy(title="A", url="url1")
    assert vacancy.__eq__("not a vacancy") is NotImplemented


def test_vacancy_lt_less_than() -> None:
    """Тест: операция < работает корректно."""
    v1 = Vacancy(title="A", url="url1", salary="90000")
    v2 = Vacancy(title="B", url="url2", salary="100000")
    assert v1 < v2


def test_vacancy_lt_greater_than() -> None:
    """Тест: операция < возвращает False при большей зарплате."""
    v1 = Vacancy(title="A", url="url1", salary="110000")
    v2 = Vacancy(title="B", url="url2", salary="100000")
    assert not (v1 < v2)


def test_vacancy_lt_with_non_vacancy_returns_not_implemented() -> None:
    """Тест: < с не-Vacancy возвращает NotImplemented."""
    vacancy = Vacancy(title="A", url="url1")
    assert vacancy.__lt__(123) is NotImplemented


def test_vacancy_le_less_than() -> None:
    """Тест: операция <= при строгом неравенстве."""
    v1 = Vacancy(title="A", url="url1", salary="90000")
    v2 = Vacancy(title="B", url="url2", salary="100000")
    assert v1 <= v2


def test_vacancy_le_equal() -> None:
    """Тест: операция <= при равных зарплатах."""
    v1 = Vacancy(title="A", url="url1", salary="100000")
    v2 = Vacancy(title="B", url="url2", salary="100000")
    assert v1 <= v2


def test_vacancy_le_greater_than() -> None:
    """Тест: операция <= при большей зарплате."""
    v1 = Vacancy(title="A", url="url1", salary="110000")
    v2 = Vacancy(title="B", url="url2", salary="100000")
    assert not (v1 <= v2)


def test_vacancy_le_with_non_vacancy_returns_not_implemented() -> None:
    """Тест: <= с не-Vacancy возвращает NotImplemented."""
    vacancy = Vacancy(title="A", url="url1")
    assert vacancy.__le__([]) is NotImplemented


def test_vacancy_str_representation() -> None:
    """Тест строкового представления."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="100000")
    assert str(vacancy) == '"Разработчик" - 100000 (https://hh.ru/vacancy/1)'


def test_vacancy_repr_representation() -> None:
    """Тест представления для отладки."""
    vacancy = Vacancy(title="Разработчик", url="https://hh.ru/vacancy/1", salary="100000")
    expected = "Vacancy(title='Разработчик', url='https://hh.ru/vacancy/1', salary='100000')"
    assert repr(vacancy) == expected


def test_vacancy_to_dict() -> None:
    """Тест преобразования в словарь."""
    vacancy = Vacancy(
        title="Разработчик",
        url="https://hh.ru/vacancy/1",
        salary="100000",
        description="На удаленку"
    )
    expected: Dict[str, Any] = {
        "title": "Разработчик",
        "url": "https://hh.ru/vacancy/1",
        "salary": "100000",
        "description": "На удаленку"
    }
    assert vacancy.to_dict() == expected


def test_vacancy_from_dict() -> None:
    """Тест создания объекта из словаря."""
    data: Dict[str, Any] = {
        "title": "Разработчик",
        "url": "https://hh.ru/vacancy/1",
        "salary": "100000",
        "description": "На удаленку"
    }
    vacancy = Vacancy.from_dict(data)
    assert vacancy.title == "Разработчик"
    assert vacancy.url == "https://hh.ru/vacancy/1"
    assert vacancy.salary == "100000"
    assert vacancy.description == "На удаленку"


def test_vacancy_from_dict_optional_fields_missing() -> None:
    """Тест: from_dict работает, если salary и description отсутствуют."""
    data: Dict[str, Any] = {
        "title": "Разработчик",
        "url": "https://hh.ru/vacancy/1"
    }
    vacancy = Vacancy.from_dict(data)
    assert vacancy.salary == "Зарплата не указана"
    assert vacancy.description == ""


def test_vacancy_cast_to_object_list() -> None:
    """Тест преобразования списка словарей в список объектов Vacancy."""
    data: List[Dict[str, Any]] = [
        {"title": "A", "url": "url1", "salary": "100000"},
        {"title": "B", "url": "url2", "salary": "80000"}
    ]
    vacancies = Vacancy.cast_to_object_list(data)
    assert len(vacancies) == 2
    assert isinstance(vacancies[0], Vacancy)
    assert vacancies[0].title == "A"
    assert vacancies[1].salary == "80000"


def test_vacancy_cast_to_object_list_empty_list() -> None:
    """Тест: cast_to_object_list с пустым списком."""
    vacancies = Vacancy.cast_to_object_list([])
    assert vacancies == []


def test_vacancy_cast_to_object_list_with_missing_fields() -> None:
    """Тест: cast_to_object_list обрабатывает словари с отсутствующими необязательными полями."""
    data: List[Dict[str, Any]] = [
        {"title": "A", "url": "url1"},
        {"title": "B", "url": "url2", "description": "Описание"}
    ]
    vacancies = Vacancy.cast_to_object_list(data)
    assert vacancies[0].salary == "Зарплата не указана"
    assert vacancies[1].description == "Описание"


def test_vacancy_slots_prevents_attribute_creation() -> None:
    """Тест: __slots__ предотвращает добавление произвольных атрибутов."""
    vacancy = Vacancy(title="A", url="url1")
    with pytest.raises(AttributeError):
        vacancy.extra_attr = "test"