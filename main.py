import sys
from src.api import HeadHunterAPI
from src.models import Vacancy
from src.storage import JSONStorage
from src.utils import (
    get_top_vacancies,
    filter_vacancies_by_keyword,
)


def user_interaction():
    """Функция взаимодействия с пользователем через консоль."""
    hh_api = HeadHunterAPI()
    storage = JSONStorage()

    print("Добро пожаловать в систему поиска вакансий с hh.ru!")

    while True:
        print("\nВыберите действие:")
        print("1. Поиск вакансий")
        print("2. Топ-N вакансий по зарплате")
        print("3. Фильтрация по ключевому слову")
        print("4. Выход")

        choice = input("\nВведите номер действия (1-4): ").strip()

        if choice == "4":
            print("До свидания!")
            sys.exit(0)

        # Валидация выбора действия
        if choice not in {"1", "2", "3"}:
            print("Неверный ввод. Пожалуйста, введите число от 1 до 4.")
            continue

        try:
            if choice == "1":
                query = input("Введите поисковый запрос: ").strip()
                if not query:
                    print("Запрос не может быть пустым. Попробуйте снова.")
                    continue

                vacancies_data = hh_api.get_vacancies(query, per_page=10)
                vacancies = Vacancy.cast_to_object_list(vacancies_data)

                for vacancy in vacancies:
                    storage.add_vacancy(vacancy)

                print(f"\n✅ Найдено {len(vacancies)} вакансий. Все сохранены.")

                for i, vac in enumerate(vacancies, 1):
                    # Экранирование возможных None значений
                    salary = vac.salary or "Не указана"
                    desc_preview = (vac.description[:100] + "...") if vac.description else "Описание отсутствует"
                    print(f"\n{i}. {vac.title}")
                    print(f"   URL: {vac.url}")
                    print(f"   Зарплата: {salary}")
                    print(f"   Описание: {desc_preview}")

            elif choice == "2":
                try:
                    n = int(input("Сколько вакансий показать в топе? "))
                except ValueError:
                    print("Ошибка: введите корректное целое число.")
                    continue

                if n <= 0:
                    print("Число должно быть положительным.")
                    continue

                all_vacancies = storage.get_vacancies()
                if not all_vacancies:
                    print("Нет сохранённых вакансий. Сначала выполните поиск.")
                    continue

                top_vacancies = get_top_vacancies(all_vacancies, n)

                if not top_vacancies:
                    print("Подходящих вакансий не найдено.")
                    continue

                print(f"\n🔝 Топ-{n} вакансий по зарплате:")
                for i, vac in enumerate(top_vacancies, 1):
                    salary = vac.salary or "Не указана"
                    print(f"{i}. {vac.title}")
                    print(f"   Зарплата: {salary}")
                    print(f"   URL: {vac.url}")

            elif choice == "3":
                keyword = input("Введите ключевое слово для поиска: ").strip()
                if not keyword:
                    print("Ключевое слово не может быть пустым.")
                    continue

                filtered = filter_vacancies_by_keyword(storage.get_vacancies(), keyword)
                print(f"\n🔍 Найдено {len(filtered)} вакансий с ключевым словом '{keyword}':")

                if filtered:
                    for i, vac in enumerate(filtered, 1):
                        salary = vac.salary or "Не указана"
                        print(f"{i}. {vac.title}")
                        print(f"   Зарплата: {salary}")
                        print(f"   URL: {vac.url}")
                else:
                    print("Вакансий не найдено.")

        except KeyboardInterrupt:
            print("\n\nПрервано пользователем.")
            sys.exit(0)
        except Exception as e:
            print(f"⚠️ Неожиданная ошибка: {e}")

    # Логика завершается через break или sys.exit


if __name__ == "__main__":
    try:
        user_interaction()
    except KeyboardInterrupt:
        print("\n\nПрограмма завершена пользователем.")
        sys.exit(0)
