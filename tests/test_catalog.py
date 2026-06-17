import os
from unittest.mock import MagicMock, patch
import pandas as pd
import pytest
from src.catalog import SeriesCatalog

@pytest.fixture
def temp_catalog_dir(tmp_path):
    return str(tmp_path)

@patch("httpx.Client.get")
def test_download_catalog(mock_get, temp_catalog_dir):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "dataset": [
            {
                "title": "Dataset Title",
                "description": "Dataset Description",
                "distribution": [
                    {
                        "downloadURL": "https://infra.datos.gob.ar/catalog/sspm/dataset/168/distribution/168.1/download/datos.csv",
                        "title": "Dist Title",
                        "field": [
                            {"specialType": "time_index", "specialTypeDetail": "R/P1D", "id": "time", "title": "indice_tiempo"},
                            {"specialType": "none", "id": "168.1_T_CAMBIOR", "title": "Exchange Rate", "description": "Desc"}
                        ]
                    }
                ]
            }
        ]
    }
    mock_get.return_value = mock_response

    catalog = SeriesCatalog(data_dir=temp_catalog_dir)
    catalog.download_catalog()

    assert os.path.exists(catalog.catalog_path)
    df = pd.read_csv(catalog.catalog_path)
    assert len(df) == 1
    assert df.iloc[0]["serie_id"] == "168.1_T_CAMBIOR"
    assert df.iloc[0]["indice_tiempo_frecuencia"] == "day"



def test_search_catalog(temp_catalog_dir):
    catalog = SeriesCatalog(data_dir=temp_catalog_dir)
    
    # Mock load_catalog to return a sample DataFrame
    sample_df = pd.DataFrame([
        {
            "serie_id": "168.1_T_CAMBIOR_D_0_0_26",
            "serie_titulo": "Tipo de Cambio BNA (Vendedor)",
            "serie_descripcion": "Tipo de cambio diario vendedor banco nacion",
            "dataset_titulo": "Tipo de Cambio $-USD - Futuro Dolar",
            "indice_tiempo_frecuencia": "day"
        },
        {
            "serie_id": "101.1_I_PIB_0_M_10",
            "serie_titulo": "PBI Precios Constantes",
            "serie_descripcion": "Producto Bruto Interno mensual",
            "dataset_titulo": "Cuentas Nacionales",
            "indice_tiempo_frecuencia": "month"
        }
    ])
    
    with patch.object(catalog, "load_catalog", return_value=sample_df):
        # Search for "cambio" (case-insensitive)
        results = catalog.search("cambio")
        assert len(results) == 1
        assert results[0]["id"] == "168.1_T_CAMBIOR_D_0_0_26"
        assert results[0]["frequency"] == "day"

        # Search for "pbi"
        results = catalog.search("pbi")
        assert len(results) == 1
        assert results[0]["id"] == "101.1_I_PIB_0_M_10"

        # Search for something that doesn't exist
        results = catalog.search("inflacion")
        assert len(results) == 0
