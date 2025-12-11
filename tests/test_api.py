import pytest
import requests
from typing import Any, Dict, List
from unittest.mock import Mock
from src.api import HeadHunterAPI


def test_connect_success(mock_session: Mock, hh_api: HeadHunterAPI) -> None:
    """Тест успешного подключения к API."""
    mock_session.head.return_value.status_code = 200
    assert hh_api.connect() is True
    mock_session.head.assert_called_once_with("https://api.hh.ru/vacancies", timeout=5)


def test_connect_failure(mock_session: Mock, hh_api: HeadHunterAPI) -> None:
    """Тест неудачного подключения (RequestException)."""
    mock_session.head.side_effect = requests.RequestException("Network error")
    assert hh_api.connect() is False


def test_connect_http_error(mock_session: Mock, hh_api: HeadHunterAPI) -> None:
    """Тест подключения при HTTP-ошибке (например, 500)."""
    mock_session.head.return_value.status_code = 500
    assert hh_api.connect() is False


def test_get_vacancies_valid_query(
    mock_session: Mock,
    hh_api: HeadHunterAPI,
    sample_response_data: Dict[str, Any]
) -> None:
    """Тест получения вакансий с корректным запросом."""
    mock_session.get.return_value.json.return_value = sample_response_data
    mock_session.get.return_value.raise_for_status.return_value = None
    mock_session.head.return_value.status_code = 200  # Для connect()

    vacancies: List[Dict[str, Any]] = hh_api.get_vacancies("python", per_page=10)

    assert isinstance(vacancies, list)
    assert len(vacancies) == 2
    assert vacancies[0]["id"] == "1"
    assert vacancies[1]["id"] == "2"

    mock_session.get.assert_called_once_with(
        "https://api.hh.ru/vacancies",
        params={"text": "python", "per_page": 10, "page": 0},
        timeout=10
    )


def test_get_vacancies_empty_query_raises_value_error(hh_api: HeadHunterAPI) -> None:
    """Тест: пустой запрос вызывает ValueError."""
    with pytest.raises(ValueError, match="Поисковый запрос не может быть пустым"):
        hh_api.get_vacancies("   ")


def test_get_vacancies_per_page_too_low_raises_value_error(hh_api: HeadHunterAPI) -> None:
    """Тест: per_page < 1 вызывает ValueError."""
    with pytest.raises(ValueError, match="per_page должен быть от 1 до 100"):
        hh_api.get_vacancies("python", per_page=0)


def test_get_vacancies_per_page_too_high_raises_value_error(hh_api: HeadHunterAPI) -> None:
    """Тест: per_page > 100 вызывает ValueError."""
    with pytest.raises(ValueError, match="per_page должен быть от 1 до 100"):
        hh_api.get_vacancies("python", per_page=101)


def test_get_vacancies_connect_fail_raises_connection_error(
    mock_session: Mock,
    hh_api: HeadHunterAPI
) -> None:
    """Тест: если connect() не проходит, выбрасывается ConnectionError."""
    mock_session.head.return_value.status_code = 503

    with pytest.raises(ConnectionError, match="Не удалось подключиться к API hh.ru"):
        hh_api.get_vacancies("python")


def test_get_vacancies_request_exception_raises_connection_error(
    mock_session: Mock,
    hh_api: HeadHunterAPI
) -> None:
    """Тест: ошибка запроса вызывает ConnectionError."""
    mock_session.head.return_value.status_code = 200
    mock_session.get.side_effect = requests.RequestException("Connection failed")

    with pytest.raises(ConnectionError, match="Ошибка при обращении к API: Connection failed"):
        hh_api.get_vacancies("python")


def test_get_vacancies_invalid_json_raises_connection_error(
    mock_session: Mock,
    hh_api: HeadHunterAPI
) -> None:
    """Тест: некорректный JSON вызывает ConnectionError."""
    mock_session.head.return_value.status_code = 200
    mock_session.get.return_value.json.side_effect = ValueError("Invalid JSON")

    with pytest.raises(ConnectionError, match="Ошибка при разборе JSON: Invalid JSON"):
        hh_api.get_vacancies("python")


def test_get_vacancies_api_error_raises_connection_error(
    mock_session: Mock,
    hh_api: HeadHunterAPI
) -> None:
    """Тест: API возвращает ошибку (4xx/5xx), выбрасывается исключение."""
    mock_session.head.return_value.status_code = 200
    mock_session.get.return_value.raise_for_status.side_effect = requests.HTTPError("404 Client Error")

    with pytest.raises(ConnectionError):
        hh_api.get_vacancies("python")


def test_get_vacancies_returns_empty_list_if_no_items(
    mock_session: Mock,
    hh_api: HeadHunterAPI
) -> None:
    """Тест: если в ответе нет 'items', возвращается пустой список."""
    mock_session.head.return_value.status_code = 200
    mock_session.get.return_value.json.return_value = {}
    mock_session.get.return_value.raise_for_status.return_value = None

    vacancies: List[Dict[str, Any]] = hh_api.get_vacancies("python")

    assert vacancies == []


def test_session_headers_set_correctly(hh_api: HeadHunterAPI) -> None:
    """Тест: заголовки установлены корректно в сессии."""
    assert hh_api._session.headers["User-Agent"] == "HH-Vacancies-App/1.0"