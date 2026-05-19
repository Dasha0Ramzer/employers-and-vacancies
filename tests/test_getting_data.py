import json
from typing import Any
from unittest.mock import patch

from src.getting_data import get_data_from_api_hh, get_data_from_json


def test_get_data_from_json(tmp_path: Any) -> None:
    test_data = {"key": "value"}

    file_name = "test.json"
    file_path = tmp_path / file_name
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(test_data, f)

    result = get_data_from_json(str(file_path))
    assert result == test_data


mock_success_response = {"items": [{"id": "123", "name": "Vacancy 1"}, {"id": "456", "name": "Vacancy 2"}]}


@patch("requests.get")
def test_get_data_from_api_hh(mock_get: Any) -> None:
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = mock_success_response

    result = get_data_from_api_hh()

    assert len(result) == 10
    for data in result:
        assert data == mock_success_response

    assert mock_get.call_count == 10
