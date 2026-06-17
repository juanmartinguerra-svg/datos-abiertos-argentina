import argparse
import sys
from src import SeriesCatalog, SeriesDownloader

def cmd_catalog_download(args):
    catalog = SeriesCatalog()
    catalog.download_catalog(force=True)

def cmd_search(args):
    catalog = SeriesCatalog()
    print(f"Buscando series que coincidan con '{args.query}'...\n")
    results = catalog.search(args.query, limit=args.limit)
    
    if not results:
        print("No se encontraron series que coincidan con la búsqueda.")
        return

    print(f"Se encontraron {len(results)} series (mostrando hasta {args.limit}):\n")
    for r in results:
        print(f"ID: {r['id']}")
        print(f"Título: {r['title']}")
        print(f"Frecuencia: {r['frequency']}")
        print(f"Dataset: {r['dataset']}")
        if r['description']:
            print(f"Descripción: {r['description'][:120]}...")
        print("-" * 60)

def cmd_download(args):
    downloader = SeriesDownloader()
    try:
        dest = downloader.download_series(args.serie_id)
        # Display the downloaded data summary
        import pandas as pd
        df = pd.read_csv(dest, index_col=0)
        print(f"\nResumen de los últimos registros descargados:")
        print(df.tail(5))
    except Exception as e:
        print(f"Error al descargar la serie '{args.serie_id}': {e}")

def cmd_list(args):
    downloader = SeriesDownloader()
    series = downloader.list_downloaded_series()
    if not series:
        print("No tenés ninguna serie descargada localmente todavía.")
        print("Usa 'python main.py download <serie_id>' para descargar una.")
        return
    
    print("Series descargadas localmente:")
    for s in series:
        print(f"- {s}")

def cmd_update(args):
    # First, update the metadata catalog
    catalog = SeriesCatalog()
    try:
        catalog.download_catalog(force=True)
    except Exception as e:
        print(f"No se pudo actualizar el catálogo de metadatos: {e}")
        
    # Then update downloaded series
    downloader = SeriesDownloader()
    downloader.update_all()

def main():
    parser = argparse.ArgumentParser(
        description="Cliente CLI para la API de Series de Tiempo de Datos Abiertos de Argentina"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Catalog command
    parser_catalog = subparsers.add_parser("init-catalog", help="Descarga o actualiza el catálogo de metadatos completo")
    parser_catalog.set_defaults(func=cmd_catalog_download)

    # Search command
    parser_search = subparsers.add_parser("search", help="Busca series de tiempo en el catálogo de metadatos")
    parser_search.add_argument("query", type=str, help="Término o palabra clave de búsqueda")
    parser_search.add_argument("--limit", type=int, default=10, help="Límite de resultados a mostrar")
    parser_search.set_defaults(func=cmd_search)

    # Download command
    parser_download = subparsers.add_parser("download", help="Descarga una serie de tiempo específica y la guarda como CSV")
    parser_download.add_argument("serie_id", type=str, help="ID único de la serie a descargar")
    parser_download.set_defaults(func=cmd_download)

    # List command
    parser_list = subparsers.add_parser("list", help="Lista las series de tiempo descargadas localmente")
    parser_list.set_defaults(func=cmd_list)

    # Update command
    parser_update = subparsers.add_parser("update", help="Actualiza el catálogo y todas las series descargadas localmente")
    parser_update.set_defaults(func=cmd_update)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
