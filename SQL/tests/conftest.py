import os
import pytest
from pathlib import Path
from sqlalchemy import create_engine, text

from oed_db import connection_url

# OasisLMF validation cases: point OED_VALIDATION_DIR at <OasisLMF checkout>/validation.
VALIDATION_DIR = Path(os.environ.get(
    'OED_VALIDATION_DIR',
    Path(__file__).resolve().parents[3] / 'OasisLMF' / 'validation',
))

# Top-level test cases: each must have location.csv + account.csv.
# RI cases additionally have ri_info.csv + ri_scope.csv.
TEST_CASES = [
    'insurance',
    'insurance_account',
    'insurance_bi',
    'insurance_conditions',
    'insurance_and_step',
    'insurance_policy_coverage',
    'insurance_step',
    'issue_1816',
    'issue_1953_layerparticipation',
    'issues',
    'perilscovered',
    'reinsurance1',
    'reinsurance2',
    'reinsurance3',
    'reinsurance4',
]


@pytest.fixture(scope='session')
def engine():
    if not os.environ.get('OED_DB_PASSWORD'):
        pytest.skip('Set OED_DB_PASSWORD to run DB tests')
    return create_engine(connection_url(), fast_executemany=True)


@pytest.fixture(scope='session')
def validation_dir():
    if not VALIDATION_DIR.is_dir():
        pytest.skip(f'OasisLMF validation cases not found at {VALIDATION_DIR}; set OED_VALIDATION_DIR')
    return VALIDATION_DIR
