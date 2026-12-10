"""
End-to-end test of SQL/load_sql.py on the sample files in
SQL_Scripts/SourceFiles.

test_load.py pushes CSVs into staging itself; this module runs the actual
script, so regressions in load_sql.py (paths, date normalisation, bulk
insert settings) are caught too.

Run with:
    OED_DB_PASSWORD=<pw> pytest SQL/tests/test_load_script.py -v
"""

import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest
from sqlalchemy import text

SQL_DIR = Path(__file__).resolve().parents[1]
SOURCE_DIR = SQL_DIR / 'SQL_Scripts' / 'SourceFiles'
LOAD_SCRIPT = SQL_DIR / 'load_sql.py'


def _count(engine, table):
    with engine.connect() as conn:
        return conn.execute(text(f'SELECT COUNT(*) FROM [dbo].[{table}]')).scalar()


@pytest.fixture(scope='module')
def loaded(engine):
    # Run from a different directory to check the script doesn't rely on cwd.
    result = subprocess.run(
        [sys.executable, str(LOAD_SCRIPT)],
        cwd=SQL_DIR.parent, capture_output=True, text=True,
    )
    assert result.returncode == 0, f'load_sql.py failed:\n{result.stdout}\n{result.stderr}'
    assert "('Done',)" in result.stdout, f'usp_Database_Load did not report Done:\n{result.stdout}'
    return engine


@pytest.fixture(scope='module')
def acc():
    return pd.read_csv(SOURCE_DIR / 'account.csv')


@pytest.fixture(scope='module')
def loc():
    return pd.read_csv(SOURCE_DIR / 'location.csv')


@pytest.mark.parametrize('table, csv', [
    ('_staging_location', 'location.csv'),
    ('_staging_account', 'account.csv'),
    ('_staging_riinfo', 'ri_info.csv'),
    ('_staging_riscope', 'ri_scope.csv'),
    ('_import_location', 'location.csv'),
    ('_import_account', 'account.csv'),
    ('_import_riinfo', 'ri_info.csv'),
    ('_import_riscope', 'ri_scope.csv'),
])
def test_all_source_rows_loaded(loaded, table, csv):
    assert _count(loaded, table) == len(pd.read_csv(SOURCE_DIR / csv))


def test_account_count(loaded, acc):
    assert _count(loaded, 'Account') == len(acc[['PortNumber', 'AccNumber']].drop_duplicates())


def test_location_count(loaded, loc):
    expected = len(loc[['PortNumber', 'AccNumber', 'LocNumber']].drop_duplicates())
    assert expected > 1000  # the sample file is large; guards against a truncated load
    assert _count(loaded, 'Location') == expected


def test_every_location_has_detail(loaded):
    with loaded.connect() as conn:
        missing = conn.execute(text(
            'SELECT COUNT(*) FROM Location l '
            'LEFT JOIN LocationDetail d ON d.LocationId = l.LocationId '
            'WHERE d.LocationId IS NULL'
        )).scalar()
    assert missing == 0


def test_ri_loaded(loaded):
    assert _count(loaded, 'ReinsInfo') > 0
    assert _count(loaded, 'ReinsScope') > 0


def test_account_dates_iso(loaded, acc):
    """load_sql.py normalises policy dates; they must survive as real dates."""
    with loaded.connect() as conn:
        bad = conn.execute(text(
            "SELECT COUNT(*) FROM _import_account "
            "WHERE TRY_CONVERT(date, PolInceptionDate, 23) IS NULL "
            "   OR TRY_CONVERT(date, PolExpiryDate, 23) IS NULL"
        )).scalar()
    assert bad == 0
