import os
from typing import Any

import psycopg2
from dotenv import load_dotenv

from src.getting_data import get_data_from_api_hh, get_data_from_json
from src.working_with_database import DBManager

load_dotenv()

my_user = os.getenv("USER") or "postgres"
my_password = os.getenv("PASSWORD") or None


def getting_data() -> Any:
    """
    Функция, получающая данные из api или из файла
    """

    data = get_data_from_api_hh()
    if all(isinstance(item, dict) for item in data):
        print("Данные успешно получены из API")
    else:
        print("Не удалось получить данные из API, читаем из файла")
        data = get_data_from_json("hh_vacancies.json")
    return data


def create_database() -> None:
    """
    Функция, создающая БД
    """

    conn = psycopg2.connect(host="localhost", database="postgres", user=my_user, password=my_password, port="5432")
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("DROP DATABASE IF EXISTS employers_and_vacancies")
    cur.execute("CREATE DATABASE employers_and_vacancies")
    cur.close()
    conn.close()


def create_tables() -> None:
    """
    Функция, создающая таблицы в БД
    """

    conn = psycopg2.connect(host="localhost", database="employers_and_vacancies", user=my_user, password=my_password, port="5432")
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS cities")
    cur.execute("""CREATE TABLE cities
        (
        city_id int PRIMARY KEY,
        city varchar(50) NOT NULL
        )""")
    cur.execute("DROP TABLE IF EXISTS employers")
    cur.execute("""CREATE TABLE employers
        (
        employer_id int PRIMARY KEY,
        employer_name varchar(100) NOT NULL,
        employer_alternate_url varchar(100) NOT NULL
        )""")
    cur.execute("DROP TABLE IF EXISTS vacancies")
    cur.execute("""CREATE TABLE vacancies
        (
        vacancy_id int PRIMARY KEY,
        employer_id int REFERENCES employers(employer_id) NOT NULL,
        city_id int REFERENCES cities(city_id) NOT NULL,
        vacancy_name varchar(150) NOT NULL,
        salary_from int NOT NULL,
        salary_to int NOT NULL,
        salary_currency varchar(20) NOT NULL,
        requirement varchar,
        responsibility varchar,
        vacancy_alternate_url varchar(100) NOT NULL,
        work_experience varchar(50),
        employment varchar(50),
        schedule varchar(50)
        )""")
    conn.commit()
    cur.close()
    conn.close()


def fill_tables(data: Any) -> None:
    """
    Функция, заполняющая таблицы БД
    :param data: данные для заполнения
    """

    conn = psycopg2.connect(host="localhost", database="employers_and_vacancies", user=my_user, password=my_password, port="5432")
    cur = conn.cursor()
    for item in data["items"]:
        cur.execute(
            """
        INSERT INTO cities(city_id, city)
        SELECT %s, %s
        WHERE NOT EXISTS (SELECT 1 FROM cities WHERE city_id = %s);
        """,
            (item["area"]["id"], item["area"]["name"], item["area"]["id"]),
        )

    for item in data["items"]:
        cur.execute(
            """
        INSERT INTO employers(employer_id, employer_name, employer_alternate_url)
        SELECT %s, %s, %s
        WHERE NOT EXISTS (SELECT 1 FROM employers WHERE employer_id = %s);
        """,
            (item["employer"]["id"], item["employer"]["name"], item["employer"]["alternate_url"], item["employer"]["id"]),
        )

    for item in data["items"]:
        salary_from = item.get("salary", {}).get("from")
        salary_to = item.get("salary", {}).get("to")
        salary_currency = item.get("salary", {}).get("currency")

        cur.execute(
            """
            INSERT INTO vacancies(
            vacancy_id,
            employer_id,
            city_id,
            vacancy_name,
            salary_from,
            salary_to,
            salary_currency,
            requirement,
            responsibility,
            vacancy_alternate_url,
            work_experience,
            employment,
            schedule)
            SELECT %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            WHERE NOT EXISTS (SELECT 1 FROM vacancies WHERE vacancy_id = %s);
            """,
            (
                item["id"],
                item["employer"]["id"],
                item["area"]["id"],
                item["name"],
                salary_from,
                salary_to,
                salary_currency,
                item["snippet"]["requirement"],
                item["snippet"]["responsibility"],
                item["alternate_url"],
                item["experience"]["id"],
                item["employment"]["id"],
                item["schedule"]["id"],
                item["id"],
            ),
        )
    conn.commit()
    cur.close()
    conn.close()


def user_interaction() -> None:
    """
    Главная функция для взаимодействия с пользователем
    """

    create_database()
    create_tables()
    fill_tables(getting_data())

    db = DBManager(my_user, my_password)
    db.connect()
    while True:
        print("""Выберите действие:
        1. Список компаний и количество вакансий
        2. Список всех вакансий (компания, название, зарплата, ссылка)
        3. Средняя зарплата по всем вакансиям
        4. Вакансии с зарплатой выше средней
        5. Поиск вакансий по ключевому слову в названии""")
        user_input = input("Ваш выбор: ")
        if user_input in "12345":
            break
        else:
            print(f"Вариант {user_input} отсутствует, повторите попытку.")

    if user_input == "1":
        data_db = db.get_companies_and_vacancies_count()
        count = 1
        for item in data_db:
            print(f"{count}. Компания {item[0]} имеет {item[1]} вакансий")
            count += 1

    elif user_input == "2":
        data_db = db.get_all_vacancies()
        count = 1
        for item in data_db:
            print(f"""{count}. Компания {item[0]}, вакансия {item[1]}, зарплата от {item[2]} руб. до {item[3]} руб. Ссылка на вакансию: {item[4]}""")
            count += 1

    elif user_input == "3":
        data_db = db.get_avg_salary()
        print(f"Средняя зарплата по всем вакансиям: {round(data_db[0][0], 2)} руб.")

    elif user_input == "4":
        data_db = db.get_vacancies_with_higher_salary()
        count = 1
        for item in data_db:
            print(f"""{count}. Компания {item[0]}, вакансия {item[1]}, зарплата от {item[2]} руб. до {item[3]} руб. Ссылка на вакансию: {item[4]}""")
            count += 1

    elif user_input == "5":
        user_input = input("Введите слово для поиска: ")
        data_db = db.get_vacancies_with_keyword(user_input)
        count = 1
        if len(data_db) < 1:
            print("К сожалению подходящих вакансий нет")
        else:
            for item in data_db:
                print(
                    f"""{count}. Компания {item[0]}, вакансия {item[1]}, зарплата от {item[2]} руб. до {item[3]} руб. Ссылка на вакансию: {item[4]}"""
                )
                count += 1

    db.disconnect()


user_interaction()
