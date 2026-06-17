import os
import glob
import pandas as pd
from typing import List
from .client import TimeSeriesClient

class SeriesDownloader:
    """
    Manages downloading, storing, and updating time series datasets locally.
    """
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.downloads_dir = os.path.join(data_dir, "downloads")
        os.makedirs(self.downloads_dir, exist_ok=True)

    def download_series(self, serie_id: str) -> str:
        """
        Downloads a series by ID and saves it to a local CSV file.
        Overwrites if it already exists.
        """
        dest_path = os.path.join(self.downloads_dir, f"{serie_id}.csv")
        print(f"Descargando serie '{serie_id}'...")

        with TimeSeriesClient() as client:
            df = client.get_data(ids=serie_id, format="json", metadata="simple")
            
            # Save to CSV (preserving the time index)
            df.to_csv(dest_path)
            
        print(f"Serie '{serie_id}' guardada con éxito en: {dest_path}")
        return dest_path

    def list_downloaded_series(self) -> List[str]:
        """Returns a list of series IDs that have been downloaded locally."""
        csv_files = glob.glob(os.path.join(self.downloads_dir, "*.csv"))
        series_ids = [os.path.splitext(os.path.basename(f))[0] for f in csv_files]
        return series_ids

    def update_all(self) -> None:
        """Re-downloads all locally saved series to ensure they are up to date."""
        downloaded = self.list_downloaded_series()
        if not downloaded:
            print("No hay ninguna serie descargada localmente para actualizar.")
            return

        print(f"Actualizando {len(downloaded)} series locales...")
        for serie_id in downloaded:
            try:
                self.download_series(serie_id)
            except Exception as e:
                print(f"Error al actualizar la serie '{serie_id}': {e}")
        print("Actualización de series completada.")
