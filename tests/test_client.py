from unittest.mock import MagicMock, patch
import pandas as pd
import pytest
from src.client import TimeSeriesClient

def test_build_params():
    client = TimeSeriesClient()
    
    # Test single ID
    params = client._build_params(ids="168.1_T_CAMBIOR_D_0_0_26")
    assert params["ids"] == "168.1_T_CAMBIOR_D_0_0_26"
    assert params["format"] == "json"
    assert params["metadata"] == "simple"
    assert "collapse" not in params

    # Test multiple IDs list
    params = client._build_params(
        ids=["series1", "series2"],
        format="csv",
        metadata="full",
        collapse="month",
        start_date="2020-01-01",
        end_date="2020-12-31",
        limit=10
    )
    assert params["ids"] == "series1,series2"
    assert params["format"] == "csv"
    assert params["metadata"] == "full"
    assert params["collapse"] == "month"
    assert params["start_date"] == "2020-01-01"
    assert params["end_date"] == "2020-12-31"
    assert params["limit"] == 10


@patch("httpx.Client.get")
def test_get_data_json(mock_get):
    # Mocking successful API response in JSON format
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "meta": [
            {"field": {"id": "indice_tiempo"}},
            {"field": {"id": "168.1_T_CAMBIOR_D_0_0_26"}}
        ],
        "data": [
            ["2023-01-01", 180.5],
            ["2023-01-02", 181.2]
        ]
    }
    mock_get.return_value = mock_response

    with TimeSeriesClient() as client:
        df = client.get_data(ids="168.1_T_CAMBIOR_D_0_0_26")

        # Verify DataFrame parsing
        assert isinstance(df, pd.DataFrame)
        assert df.index.name == "indice_tiempo"
        assert list(df.columns) == ["168.1_T_CAMBIOR_D_0_0_26"]
        assert len(df) == 2
        assert df.iloc[0]["168.1_T_CAMBIOR_D_0_0_26"] == 180.5
        assert df.index[0] == pd.Timestamp("2023-01-01")


@patch("httpx.Client.get")
def test_get_data_csv(mock_get):
    # Mocking successful API response in CSV format
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.text = (
        "indice_tiempo,168.1_T_CAMBIOR_D_0_0_26\n"
        "2023-01-01,180.5\n"
        "2023-01-02,181.2\n"
    )
    mock_get.return_value = mock_response

    with TimeSeriesClient() as client:
        df = client.get_data(ids="168.1_T_CAMBIOR_D_0_0_26", format="csv")

        # Verify DataFrame parsing
        assert isinstance(df, pd.DataFrame)
        assert df.index.name == "indice_tiempo"
        assert list(df.columns) == ["168.1_T_CAMBIOR_D_0_0_26"]
        assert len(df) == 2
        assert df.iloc[0]["168.1_T_CAMBIOR_D_0_0_26"] == 180.5
        assert df.index[0] == pd.Timestamp("2023-01-01")


@patch("httpx.Client.get")
def test_get_data_api_error(mock_get):
    # Mocking API error response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "error": "The series 999.9_NOT_EXISTS was not found."
    }
    mock_get.return_value = mock_response

    with TimeSeriesClient() as client:
        with pytest.raises(ValueError, match="API Error: The series 999.9_NOT_EXISTS was not found"):
            client.get_data(ids="999.9_NOT_EXISTS")
