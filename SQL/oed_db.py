"""Connection settings shared by load_sql.py, export_sql.py and the tests.

Environment variables:
    OED_DB_PASSWORD  sa password (required)
    OED_DB_HOST      server host (default: localhost)
    OED_DB_PORT      server port (default: 1433)
"""
import os

from sqlalchemy.engine import URL


def connection_url(database='OED'):
    password = os.environ.get('OED_DB_PASSWORD')
    if not password:
        raise RuntimeError('Set the OED_DB_PASSWORD environment variable before running')
    host = os.environ.get('OED_DB_HOST', 'localhost')
    port = os.environ.get('OED_DB_PORT', '1433')
    # URL.create escapes the password, so characters like @ or / are safe.
    return URL.create(
        'mssql+pyodbc',
        username='sa',
        password=password,
        host=host,
        port=int(port),
        database=database,
        query={'driver': 'ODBC Driver 18 for SQL Server', 'TrustServerCertificate': 'yes'},
    )
