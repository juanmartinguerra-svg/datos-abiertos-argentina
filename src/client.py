import io
from typing import Any, Dict, List, Optional, Union
import httpx
import pandas as pd

class TimeSeriesClient:
    """
    Client to consume the Argentine Government Open Data Time Series API.
    API Reference: https://apis.datos.gob.ar/series/api/
    """
    BASE_URL = "https://apis.datos.gob.ar/series/api/series/"

    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout
        self.client = httpx.Client(timeout=timeout, follow_redirects=True)


    def _build_params(
        self,
        ids: Union[str, List[str]],
        format: str = "json",
        metadata: str = "simple",
        collapse: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Helper to construct query parameters."""
        if isinstance(ids, list):
            ids_str = ",".join(ids)
        else:
            ids_str = ids

        params: Dict[str, Any] = {
            "ids": ids_str,
            "format": format,
            "metadata": metadata,
        }

        if collapse:
            params["collapse"] = collapse
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        if limit is not None:
            params["limit"] = limit

        return params

    def get_data(
        self,
        ids: Union[str, List[str]],
        format: str = "json",
        metadata: str = "simple",
        collapse: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> pd.DataFrame:
        """
        Queries the Time Series API and returns the results as a pandas DataFrame.
        
        Args:
            ids: A single series ID or a list of series IDs.
            format: 'json' or 'csv'.
            metadata: Detail level of metadata ('none', 'only', 'simple', 'full').
            collapse: Aggregation level ('day', 'month', 'quarter', 'year').
            start_date: Filter start date (YYYY-MM-DD).
            end_date: Filter end date (YYYY-MM-DD).
            limit: Max rows to retrieve.
            
        Returns:
            pd.DataFrame: A DataFrame indexed by date with the requested series.
        """
        params = self._build_params(
            ids=ids,
            format=format,
            metadata=metadata,
            collapse=collapse,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
        )

        response = self.client.get(self.BASE_URL, params=params)
        response.raise_for_status()

        if format == "csv":
            df = pd.read_csv(io.StringIO(response.text))
            if "indice_tiempo" in df.columns:
                df["indice_tiempo"] = pd.to_datetime(df["indice_tiempo"])
                df.set_index("indice_tiempo", inplace=True)
            return df

        # Otherwise, parse JSON response
        json_data = response.json()
        
        # Check if API returned an error
        if "error" in json_data:
            raise ValueError(f"API Error: {json_data.get('error')}")
            
        data_rows = json_data.get("data", [])
        meta_fields = json_data.get("meta", [])

        # Extract column names from metadata fields.
        # The first element in 'meta' represents general query/time dimensions.
        # Subsequent elements contain field descriptions for the requested series.
        columns = ["indice_tiempo"]
        if len(meta_fields) > 1:
            for field in meta_fields[1:]:
                field_meta = field.get("field", {})
                col_id = field_meta.get("id", "unknown")
                columns.append(col_id)


        if not columns and data_rows:
            # Fallback if no metadata is returned (e.g. metadata=none)
            columns = ["indice_tiempo"] + [f"series_{i}" for i in range(len(data_rows[0]) - 1)]

        df = pd.DataFrame(data_rows, columns=columns)
        
        if "indice_tiempo" in df.columns:
            df["indice_tiempo"] = pd.to_datetime(df["indice_tiempo"])
            df.set_index("indice_tiempo", inplace=True)
        elif columns:
            time_col = columns[0]
            df[time_col] = pd.to_datetime(df[time_col])
            df.set_index(time_col, inplace=True)

        return df

    def close(self):
        """Close the underlying HTTPX client session."""
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
