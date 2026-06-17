import os
import httpx
import pandas as pd
from typing import List, Dict, Any

class SeriesCatalog:
    """
    Manages the local metadata catalog of Argentine Open Data Time Series.
    It downloads the global catalog index (data.json) from datos.gob.ar
    and parses it to build a local CSV index of all available series.
    """
    DATA_JSON_URL = "https://datos.gob.ar/data.json"
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.catalog_path = os.path.join(data_dir, "series-tiempo-metadatos.csv")
        os.makedirs(data_dir, exist_ok=True)

    def download_catalog(self, force: bool = False) -> None:
        """
        Downloads data.json from datos.gob.ar and parses it to reconstruct
        the time-series metadata catalog, bypassing broken S3 dump URLs.
        """
        if os.path.exists(self.catalog_path) and not force:
            print("El catálogo ya existe localmente. Usá force=True para volver a descargarlo.")
            return

        print(f"Descargando índice general del portal desde {self.DATA_JSON_URL}...")
        
        # Increased timeout to download the ~20MB data.json file
        with httpx.Client(timeout=60.0, follow_redirects=True) as client:
            response = client.get(self.DATA_JSON_URL)
            response.raise_for_status()
            portal_data = response.json()
            
        print("Procesando metadatos para compilar el catálogo de series de tiempo...")
        
        series_rows = []
        freq_map = {
            "R/P1D": "day",
            "R/P1W": "week",
            "R/P1M": "month",
            "R/P3M": "quarter",
            "R/P1Y": "year"
        }

        for dataset in portal_data.get("dataset", []):
            dataset_title = dataset.get("title", "")
            dataset_desc = dataset.get("description", "")
            
            for dist in dataset.get("distribution", []):
                fields = dist.get("field", [])
                
                # Check if the distribution has a time index (indicating time series)
                time_index_field = next((f for f in fields if f.get("specialType") == "time_index"), None)
                if not time_index_field:
                    continue
                
                raw_freq = time_index_field.get("specialTypeDetail", "unknown")
                freq = freq_map.get(raw_freq, raw_freq)
                
                for field in fields:
                    if field.get("specialType") == "time_index":
                        continue
                    
                    field_id = field.get("id")
                    if not field_id:
                        continue
                        
                    series_rows.append({
                        "serie_id": field_id,
                        "serie_titulo": field.get("title"),
                        "serie_descripcion": field.get("description", ""),
                        "dataset_titulo": dataset_title,
                        "dataset_descripcion": dataset_desc,
                        "indice_tiempo_frecuencia": freq
                    })

        
        # Save parsed catalog as a CSV
        df = pd.DataFrame(series_rows)
        df.to_csv(self.catalog_path, index=False)
        print(f"Catálogo compilado con éxito! Se registraron {len(df)} series de tiempo.")
        print(f"Archivo de catálogo guardado en: {self.catalog_path}")

    def load_catalog(self) -> pd.DataFrame:
        """Loads the metadata catalog into a pandas DataFrame."""
        if not os.path.exists(self.catalog_path):
            self.download_catalog()
        
        return pd.read_csv(self.catalog_path, low_memory=False)

    def search(self, query: str, limit: int = 15) -> List[Dict[str, Any]]:
        """
        Searches the catalog for series matching the query in titles or descriptions.
        """
        df = self.load_catalog()
        
        query = query.lower()
        
        # Fill NaN values to avoid string matching errors
        search_cols = ["serie_id", "serie_titulo", "serie_descripcion", "dataset_titulo", "dataset_descripcion"]
        for col in search_cols:
            if col in df.columns:
                df[col] = df[col].fillna("")
        
        # Build filter mask
        mask = (
            df["serie_id"].str.lower().str.contains(query) |
            df["serie_titulo"].str.lower().str.contains(query) |
            df["serie_descripcion"].str.lower().str.contains(query) |
            df["dataset_titulo"].str.lower().str.contains(query)
        )
        
        results_df = df[mask].head(limit)
        
        results = []
        for _, row in results_df.iterrows():
            results.append({
                "id": row.get("serie_id"),
                "title": row.get("serie_titulo"),
                "description": row.get("serie_descripcion"),
                "dataset": row.get("dataset_titulo"),
                "frequency": row.get("indice_tiempo_frecuencia", "unknown")
            })
            
        return results
