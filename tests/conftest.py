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
            {"id": "1", "name": "Разработчик", "salary": "100000", "url": "https://hh.ru/vacancy/1"},
            {"id": "2", "name": "Тестировщик", "salary": "80000", "url": "https://hh.ru/vacancy/2"},
        ],
        "found": 2,
        "pages": 1
    }


#Фикстуры для тестирования методов класса Storage

@pytest.fixture
def sample_vacancy_data() -> Dict[str, Any]:
    """Фикстура: пример данных вакансии."""
    return {
        "title": "Разработчик Python",
        "url": "https://hh.ru/vacancy/1",
        "salary": "100 000",
        "description": "Разработка на Python"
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
        {**sample_vacancy_data, "title": "Тестировщик", "url": "https://hh.ru/vacancy/2"}
    ]

#Фикстура для тестов в utils.py
@pytest.fixture
def sample_vacancies() -> List[Vacancy]:
    """Фикстура: список вакансий для тестов."""
    return [
        Vacancy(title="A", url="url1", salary="100000"),
        Vacancy(title="B", url="url2", salary="150000"),
        Vacancy(title="C", url="url3", salary="50000"),
        Vacancy(title="D", url="url4", salary="Зарплата не указана"),
        Vacancy(title="E", url="url5", salary="до 80000"),
        Vacancy(title="F", url="url6", salary="от 120000"),
        Vacancy(title="G", url="url7", salary="100000 - 200000"),
    ]