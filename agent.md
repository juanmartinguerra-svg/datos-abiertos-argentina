# Directrices del Agente del Proyecto: Integración de la API de Series de Tiempo de Datos Abiertos de Argentina

## Descripción General
Este proyecto, **Datos Abiertos**, tiene como objetivo proporcionar una integración e interfaz sólidas en Python para consumir, procesar y analizar datos de series de tiempo del portal oficial de Datos Abiertos de la República Argentina (https://github.com/datosgobar).

El proyecto consta de un cliente de API de consulta, un motor de búsqueda local basado en el catálogo de metadatos oficial, un gestor de descargas locales y una interfaz de línea de comandos (CLI).

## Recursos de API Clave
- **API de Series de Tiempo**: `https://apis.datos.gob.ar/series/api/series/` (Requiere barra diagonal al final y seguir redirecciones 301).
- **Catálogo de Metadatos (CSV)**: `https://apis.datos.gob.ar/series/api/dump/series-tiempo-metadatos.csv` (Contiene el listado maestro de todos los IDs y nombres de series disponibles).

## Arquitectura y Estructura del Proyecto
```text
datos-abiertos/
├── data/                               # Datos descargados
│   ├── series-tiempo-metadatos.csv    # Catálogo local de metadatos
│   └── downloads/                      # Archivos CSV de series individuales
├── src/
│   ├── __init__.py
│   ├── client.py                       # Cliente HTTPX que interactúa con la API
│   ├── catalog.py                      # Descarga y busca en el catálogo de metadatos
│   └── downloader.py                   # Administrador de descargas y actualizaciones
├── tests/
│   ├── __init__.py
│   ├── test_client.py
│   ├── test_catalog.py
│   └── test_downloader.py
├── main.py                             # Interfaz CLI de la aplicación
├── pyproject.toml                      # Declaración de dependencias (uv)
└── agent.md                            # Esta guía de directrices del agente
```

## Uso de la CLI
- **Inicializar o actualizar el catálogo de metadatos**:
  `uv run python main.py init-catalog`
- **Buscar series de tiempo por palabras clave**:
  `uv run python main.py search "<término>"` (ej. `uv run python main.py search "dolar"`)
- **Descargar una serie específica a CSV**:
  `uv run python main.py download <serie_id>` (ej. `uv run python main.py download 168.1_T_CAMBIOR_D_0_0_26`)
- **Listar las series descargadas localmente**:
  `uv run python main.py list`
- **Actualizar todo (catálogo y series locales)**:
  `uv run python main.py update`

## Stack Tecnológico
Se utiliza Python (3.12+) con:
- **uv**: Gestor de dependencias y entornos virtuales.
- **httpx**: Cliente HTTP con soporte para redirecciones automáticas.
- **pandas**: Motor de parsing y almacenamiento en DataFrames indexados por `indice_tiempo`.
- **pytest**: Herramienta de pruebas unitarias.

## Convenciones de Código y Reglas para Agentes
- **Commits Convencionales**: Usar commits de tipo angular (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`).
- **Código en Inglés**: Los nombres de variables, funciones, clases, tests y comentarios técnicos deben escribirse en inglés.
- **Sin Atribución de IA**: Está prohibido colocar marcas o firmas de autoría por IA en el código o en los commits.
- **TDD (Test-Driven Development)**: Escribir o actualizar las pruebas en `tests/` al modificar la lógica de negocio.
