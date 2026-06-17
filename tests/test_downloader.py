import os
from unittest.mock import MagicMock, patch
import pandas as pd
import pytest
from src.downloader import SeriesDownloader

@pytest.fixture
def temp_downloader(tmp_path):
    return SeriesDownloader(data_dir=str(tmp_path))

def test_download_series(temp_downloader):
    # Mocking TimeSeriesClient.get_data inside downloader
    sample_df = pd.DataFrame(
        {"168.1_T_CAMBIOR_D_0_0_26": [8.49, 8.51]},
        index=pd.to_datetime(["2014-11-03", "2014-11-04"])
    )
    sample_df.index.name = "indice_tiempo"

    with patch("src.downloader.TimeSeriesClient") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.get_data.return_value = sample_df
        # __enter__ returns the mock instance
        mock_client_cls.return_value.__enter__.return_value = mock_client

        dest_path = temp_downloader.download_series("168.1_T_CAMBIOR_D_0_0_26")

        assert os.path.exists(dest_path)
        # Verify file contents are correct
        df_read = pd.read_csv(dest_path, index_col="indice_tiempo")
        assert len(df_read) == 2
        assert "168.1_T_CAMBIOR_D_0_0_26" in df_read.columns


def test_list_downloaded_series(temp_downloader):
    # Create empty dummy files
    open(os.path.join(temp_downloader.downloads_dir, "seriesA.csv"), "w").close()
    open(os.path.join(temp_downloader.downloads_dir, "seriesB.csv"), "w").close()

    series = temp_downloader.list_downloaded_series()
    assert set(series) == {"seriesA", "seriesB"}


def test_update_all(temp_downloader):
    # Create dummy files to represent downloaded series
    open(os.path.join(temp_downloader.downloads_dir, "series1.csv"), "w").close()
    
    with patch.object(temp_downloader, "download_series") as mock_download:
        temp_downloader.update_all()
        mock_download.assert_called_once_with("series1")
