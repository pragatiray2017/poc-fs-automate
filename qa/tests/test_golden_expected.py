"""TC-FS-020: verify every scenario in the read-only golden oracle."""

import json
from decimal import Decimal
from pathlib import Path

import pytest

from minifs.statements import balance_sheet, income_statement

ROOT = Path(__file__).resolve().parents[2]
EXPECTED = json.loads((ROOT / 'qa' / 'golden' / 'expected.json').read_text(encoding='utf-8'))


@pytest.mark.parametrize(
    'case',
    EXPECTED['income_statement'],
    ids=lambda case: f"{case['start']}..{case['end']}",
)
def test_tc_fs_020_income_statement_matches_expected(golden_accounts, golden_lines, case):
    """TC-FS-020 (US-1): income statement values match qa/golden/expected.json."""
    result = income_statement(golden_accounts, golden_lines, case['start'], case['end'])

    assert result['revenue'] == Decimal(case['revenue'])
    assert result['expenses'] == Decimal(case['expenses'])
    assert result['net_income'] == Decimal(case['net_income'])


@pytest.mark.parametrize(
    'case',
    EXPECTED['balance_sheet'],
    ids=lambda case: case['as_of'],
)
def test_tc_fs_020_balance_sheet_matches_expected(golden_accounts, golden_lines, case):
    """TC-FS-020 (US-2): balance sheet values match qa/golden/expected.json."""
    result = balance_sheet(golden_accounts, golden_lines, case['as_of'])

    assert result['assets'] == Decimal(case['assets'])
    assert result['liabilities'] == Decimal(case['liabilities'])
    assert result['equity'] == Decimal(case['equity'])
    assert result['balanced'] is case['balanced']
