from unittest.mock import Mock, patch
import pytest
from src.api import HeadHunterAPI
from typing import List, Dict, Any
from src.models import Vacancy
from src.storage import JSONStorage


#Фикстуры для тестирования методов класса HeadHunterAPI

@pytest.fixture
def hh_api():
    """Фикстура для создания экземпляра HeadHunterAPI."""
    return HeadHunterAPI()


@pytest.fixture
def mock_session():
    """Фикстура для замены requests.Session."""
    with patch("src.api.requests.Session") as mock:
        session_instance = Mock()
        mock.return_value = session_instance
        yield session_instance


@pytest.fixture
def sample_response_data():
    """Фикстура с примером ответа от API."""
    return {
        "items": [
            {"id": "1", "name": "Разработчик", "salary": {"from": 100000, "to": 300000, "currency": "RUR"}, "url": "https://hh.ru/vacancy/1"},
            {"id": "2", "name": "Тестировщик", "salary": {"from": 80000, "to": 120000, "currency": "RUR"}, "url": "https://hh.ru/vacancy/2"},
        ],
        "found": 2,
        "pages": 1
    }


#Фикстуры для тестирования методов класса Storage

@pytest.fixture
def sample_vacancy_data() -> Dict[str, Any]:
    """Фикстура: пример данных вакансии."""
    return {
        "name": "Разработчик Python",
        "url": "https://hh.ru/vacancy/1",
        "salary": {"from": 150000, "to": 200000, "currency": "RUR"},
        "description": "Опыт от 3 лет"
    }


@pytest.fixture
def sample_vacancy(sample_vacancy_data: Dict[str, Any]) -> Vacancy:
    """Фикстура: объект Vacancy."""
    return Vacancy(**sample_vacancy_data)


@pytest.fixture
def storage(tmp_path) -> JSONStorage:
    """Фикстура: экземпляр JSONStorage с временным путём."""
    temp_file = tmp_path / "vacancies.json"
    return JSONStorage(filename=str(temp_file))


@pytest.fixture
def mock_file_data(sample_vacancy_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Фикстура: пример данных, сохранённых в файле."""
    return [
        sample_vacancy_data,
        {**sample_vacancy_data, "name": "Тестировщик", "url": "https://hh.ru/vacancy/2"}
    ]

#Фикстура для тестов в utils.py
@pytest.fixture
def sample_vacancies() -> List[Vacancy]:
    """Фикстура: список вакансий для тестов."""
    return [
        Vacancy(name="A", url="url1", salary={"from": 100000, "currency": "RUR"}),
        Vacancy(name="B", url="url2", salary={"from": 100000, "to": 200000, "currency": "RUR"}),
        Vacancy(name="C", url="url3", salary={"to": 50000, "currency": "RUR"}),
        Vacancy(name="D", url="url4", salary="Зарплата не указана"),
        Vacancy(name="E", url="url5", salary={"to": 80000, "currency": "RUR"}),
        Vacancy(name="F", url="url6", salary={"from": 120000, "currency": "RUR"}),
        Vacancy(name="G", url="url7", salary={"from": 70000, "currency": "RUR"}),
    ]