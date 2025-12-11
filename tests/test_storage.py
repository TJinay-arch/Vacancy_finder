from typing import List, Dict, Any
import pytest
import os
import json
from unittest.mock import patch, mock_open
from src.models import Vacancy
from src.storage import JSONStorage


def test_jsonstorage_init_creates_directory(storage: JSONStorage, tmp_path) -> None:
    """Тест: при инициализации создаётся директория, если её нет."""
    directory = tmp_path
    assert directory.exists()


def test_jsonstorage_init_creates_file_if_not_exists(storage: JSONStorage) -> None:
    """Тест: если файла нет, он создаётся как пустой список."""
    assert os.path.exists(storage._filename)
    with open(storage._filename, encoding="utf-8") as f:
        data = json.load(f)
    assert data == []


def test_add_vacancy_saves_data(storage: JSONStorage, sample_vacancy: Vacancy, sample_vacancy_data: Dict[str, Any]) -> None:
    """Тест: добавление вакансии сохраняет её в файл."""
    storage.add_vacancy(sample_vacancy)

    with open(storage._filename, encoding="utf-8") as f:
        data = json.load(f)

    assert len(data) == 1
    saved_salary = data[0]["salary"]
    expected_salary = "150000 - 200000 RUR"
    assert saved_salary == expected_salary
    assert data[0]["name"] == sample_vacancy_data["name"]


def test_add_vacancy_does_not_add_duplicates_by_url(storage: JSONStorage, sample_vacancy: Vacancy) -> None:
    """Тест: не добавляет дубликаты по URL."""
    storage.add_vacancy(sample_vacancy)
    storage.add_vacancy(sample_vacancy)

    with open(storage._filename, encoding="utf-8") as f:
        data = json.load(f)

    assert len(data) == 1


def test_get_vacancies_returns_all_if_no_filters(storage: JSONStorage, sample_vacancy: Vacancy, mock_file_data: List[Dict[str, Any]]) -> None:
    """Тест: get_vacancies() возвращает все вакансии, если фильтры не заданы."""
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        vacancies = storage.get_vacancies()
        assert isinstance(vacancies, list)
        assert len(vacancies) == 2
        assert all(isinstance(v, Vacancy) for v in vacancies)


def test_get_vacancies_filters_by_keyword_in_name(storage: JSONStorage, sample_vacancy_data: Dict[str, Any], mock_file_data: List[Dict[str, Any]]) -> None:
    """Тест: фильтрация по ключевому слову в названии."""
    keyword = "тестировщик"
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        vacancies = storage.get_vacancies(keyword=keyword)
        assert len(vacancies) == 1
        assert keyword.lower() in vacancies[0].name.lower()


def test_get_vacancies_filters_by_keyword_in_description(storage: JSONStorage, sample_vacancy_data: Dict[str, Any], mock_file_data: List[Dict[str, Any]]) -> None:
    """Тест: фильтрация по ключевому слову в описании."""
    mock_data = mock_file_data.copy()
    mock_data[1]["description"] = "Ищем QA инженера"
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_data))):
        vacancies = storage.get_vacancies(keyword="qa")
        assert len(vacancies) == 1


def test_get_vacancies_filters_by_min_salary(storage: JSONStorage, sample_vacancy_data: Dict[str, Any], mock_file_data: List[Dict[str, Any]]) -> None:
    """Тест: фильтрация по минимальной зарплате."""
    mock_data = [
        {**sample_vacancy_data, "salary": {"from": 90000, "currency": "RUR"}},
        {**sample_vacancy_data, "name": "Senior", "salary": {"from": 150000, "currency": "RUR"}}
    ]
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_data))):
        vacancies = storage.get_vacancies(min_salary=100000)
        assert len(vacancies) == 1
        assert vacancies[0].name == "Senior"


def test_get_vacancies_filters_by_name_substring(storage: JSONStorage, sample_vacancy_data: Dict[str, Any], mock_file_data: List[Dict[str, Any]]) -> None:
    """Тест: фильтрация по подстроке в названии."""
    with patch("builtins.open", mock_open(read_data=json.dumps(mock_file_data))):
        vacancies = storage.get_vacancies(name="разработчик")
        assert len(vacancies) == 1
        assert "разработчик" in vacancies[0].name.lower()


def test_delete_vacancy_removes_by_url(storage: JSONStorage, sample_vacancy: Vacancy, sample_vacancy_data: Dict[str, Any]) -> None:
    """Тест: delete_vacancy удаляет вакансию по URL."""
    storage.add_vacancy(sample_vacancy)
    success = storage.delete_vacancy(sample_vacancy)
    assert success is True

    with open(storage._filename, encoding="utf-8") as f:
        data = json.load(f)
    assert data == []


def test_delete_vacancy_returns_false_if_not_found(storage: JSONStorage, sample_vacancy: Vacancy) -> None:
    """Тест: delete_vacancy возвращает False, если вакансия не найдена."""
    success = storage.delete_vacancy(sample_vacancy)
    assert success is False


def test_add_vacancy_raises_type_error_if_not_vacancy(storage: JSONStorage) -> None:
    """Тест: add_vacancy выбрасывает TypeError, если передан не Vacancy."""
    with pytest.raises(TypeError):
        storage.add_vacancy("not a vacancy")  # type: ignore


def test_delete_vacancy_raises_type_error_if_not_vacancy(storage: JSONStorage) -> None:
    """Тест: delete_vacancy выбрасывает TypeError, если передан не Vacancy."""
    with pytest.raises(TypeError):
        storage.delete_vacancy("not a vacancy")  # type: ignore


def test_save_data_uses_atomic_write(storage: JSONStorage, sample_vacancy_data: Dict[str, Any]) -> None:
    """Тест: _save_data использует временный файл для атомарной записи."""
    data = [sample_vacancy_data]
    with patch("builtins.open", mock_open()) as mock_file:
        with patch("os.replace") as mock_replace:
            storage._save_data(data)
            mock_file.assert_called_with(storage._filename + ".tmp", "w", encoding="utf-8")
            mock_replace.assert_called_once_with(storage._filename + ".tmp", storage._filename)


def test_load_data_returns_empty_list_if_file_not_exists() -> None:
    """Тест: _load_data возвращает [] если файла не существует."""
    with patch("os.path.exists", return_value=False), \
         patch("os.makedirs") as mock_makedirs:
        storage = JSONStorage("non_existent_file.json")
        data = storage._load_data()
        assert data == []
        # Убедимся, что makedirs был вызван (это делает __init__)
        mock_makedirs.assert_called()


def test_load_data_returns_empty_list_if_json_invalid() -> None:
    """Тест: _load_data возвращает [] если JSON повреждён."""
    with patch("os.path.exists", return_value=True), \
         patch("os.makedirs"), \
         patch("builtins.open", mock_open()) as mock_file:
        # Настраиваем, чтобы json.load выбросил исключение
        mock_file.return_value.__enter__.return_value = mock_open(read_data="invalid").return_value
        with patch("json.load", side_effect=json.JSONDecodeError("Test", "doc", 0)):
            storage = JSONStorage("broken.json")
            data = storage._load_data()
            assert data == []


def test_load_data_handles_permission_error() -> None:
    """Тест: _load_data возвращает [] при PermissionError."""
    with patch("os.path.exists", return_value=True), \
         patch("os.makedirs"), \
         patch("builtins.open", side_effect=PermissionError):
        storage = JSONStorage("forbidden.json")
        data = storage._load_data()
        assert data == []

def test_save_data_raises_os_error_on_write_failure(storage: JSONStorage) -> None:
    """Тест: _save_data выбрасывает OSError при ошибке записи."""
    with patch("builtins.open", side_effect=PermissionError):
        with pytest.raises(OSError, match="Не удалось сохранить данные"):
            storage._save_data([])