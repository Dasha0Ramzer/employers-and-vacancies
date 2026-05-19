import os
from typing import Any, Optional

import psycopg2
from dotenv import load_dotenv

load_dotenv()

my_user = os.getenv("USER")
my_password = os.getenv("PASSWORD")


class DBManager:
    """
    Класс для работы с БД
    """

    conn: Optional[psycopg2.extensions.connection] = None

    def __init__(self, user: str, password: str) -> None:
        """
        Инициализация для подключения к БД
        :param user: имя пользователя
        :param password: пароль
        """

        self.user = user
        self.password = password
        self.conn = None

    def connect(self) -> None:
        """
        Метод для подключения к БД
        """

        try:
            self.conn = psycopg2.connect(
                host="localhost",
                database="employers_and_vacancies",
                user=self.user,
                password=self.password,
                port="5432",
            )
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")

    def disconnect(self) -> None:
        """
        Метод для отключения от БД
        """

        if self.conn:
            self.conn.close()

    def get_companies_and_vacancies_count(self) -> list[tuple[Any, ...]]:
        """
        Метод для получения списка компаний и количества вакансий у каждой
        """

        try:
            self.connect()

            if self.conn:
                cur = self.conn.cursor()
                cur.execute("""
                SELECT employer_name, COUNT(vacancy_id) AS vacancy_count
                FROM employers
                JOIN vacancies using(employer_id)
                GROUP BY employer_name
                ORDER BY vacancy_count DESC;
                """)
                result = cur.fetchall()
                cur.close()
                return result
            else:
                print("Не удалось установить соединение с базой данных.")
                return []
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            return []
        finally:
            self.disconnect()

    def get_all_vacancies(self) -> list[tuple[Any, ...]]:
        """
        Метод для получения списка всех вакансий
        """

        try:
            self.connect()

            if self.conn:
                cur = self.conn.cursor()
                cur.execute("""
                SELECT employer_name, vacancy_name, salary_from, salary_to, vacancy_alternate_url
                FROM vacancies
                JOIN employers USING(employer_id);
                """)
                result = cur.fetchall()
                cur.close()
                return result
            else:
                print("Не удалось установить соединение с базой данных.")
                return []
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            return []
        finally:
            self.disconnect()

    def get_avg_salary(self) -> list[tuple[Any, ...]]:
        """
        Метод для получения средней зарплаты по вакансиям
        """

        try:
            self.connect()
            if self.conn:
                cur = self.conn.cursor()
                cur.execute("""
                SELECT AVG((salary_from + salary_to) / 2) AS avg_salary
                FROM vacancies;
                """)
                result = cur.fetchall()
                cur.close()
                return result
            else:
                print("Не удалось установить соединение с базой данных.")
                return []
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            return []
        finally:
            self.disconnect()

    def get_vacancies_with_higher_salary(self) -> list[tuple[Any, ...]]:
        """
        Метод для получения списка вакансий, у которых зарплата выше средней
        """

        try:
            self.connect()
            if self.conn:
                cur = self.conn.cursor()
                cur.execute("""
                SELECT employer_name, vacancy_name, salary_from, salary_to, vacancy_alternate_url
                FROM vacancies
                JOIN employers USING(employer_id)
                WHERE (salary_from + salary_to) / 2 > (
                    SELECT AVG((salary_from + salary_to) / 2)
                    FROM vacancies);
                """)
                result = cur.fetchall()
                cur.close()
                return result
            else:
                print("Не удалось установить соединение с базой данных.")
                return []
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            return []
        finally:
            self.disconnect()

    def get_vacancies_with_keyword(self, word: str) -> list[tuple[Any, ...]]:
        """
        Метод для получения списка вакансий, у которых есть искомое слово
        :param word: слово для поиска
        """

        try:
            self.connect()
            if self.conn:
                cur = self.conn.cursor()
                cur.execute(
                    """
                    SELECT employer_name, vacancy_name, salary_from, salary_to, vacancy_alternate_url
                    FROM vacancies
                    JOIN employers USING(employer_id)
                    WHERE vacancy_name ILIKE %s;
                    """,
                    (f"%{word}%",),
                )
                result = cur.fetchall()
                cur.close()
                return result
            else:
                print("Не удалось установить соединение с базой данных.")
                return []
        except psycopg2.Error as e:
            print(f"Ошибка подключения к базе данных: {e}")
            return []
        finally:
            self.disconnect()
