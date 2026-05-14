import json
import os
from typing import Any

import requests


def get_data_from_json(file_name: str) -> Any:
    """
    Функция, считывающая json-файл
    :param file_name: имя файла
    :return: данные из файла
    """

    root_directory = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    file_in_root = os.path.join(root_directory, "data", file_name)
    with open(file_in_root, encoding="utf-8") as f:
        data = json.load(f)
    return data


def get_data_from_api_hh() -> Any:
    """
    Функция, обращающаяся к api для получения вакансий
    """

    list_employers = [5060211, 2748, 11478113, 10901464, 1073798, 1789341, 2703601, 12777680, 8550, 12380192]
    headers = {"HH-User-Agent": "employers-and-vacancies/1.0 (kda2000.123@yandex.ru)"}
    url = "https://api.hh.ru/vacancies"
    result = []
    for id_employer in list_employers:
        params = {"employer_id": id_employer}
        response = requests.get(url, headers=headers, params=params)
        status_code = response.status_code
        if status_code == 200:
            result.append(response.json())
        else:
            result.append(f"Произошла ошибка, статус код: {status_code}")
    return result
