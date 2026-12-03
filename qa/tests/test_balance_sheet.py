"""Tests for US-2: balance sheet as of a date."""

from decimal import Decimal

import pytest

from minifs.statements import balance_sheet


def test_tc_fs_007_balance_sheet_as_of_january_31(golden_accounts, golden_lines, dec):
    """TC-FS-007 (US-2 AC1): golden data as of 2026-01-31."""
    result = balance_sheet(golden_accounts, golden_lines, '2026-01-31')
    assert dec(result['assets']) == Decimal('12300')
    assert dec(result['liabilities']) == Decimal('0')
    assert dec(result['equity']) == Decimal('12300')
    assert result['balanced'] is True


def test_tc_fs_008_balance_sheet_as_of_january_01(golden_accounts, golden_lines, dec):
    """TC-FS-008 (US-2 AC2): golden data as of 2026-01-01."""
    result = balance_sheet(golden_accounts, golden_lines, '2026-01-01')
    assert dec(result['assets']) == Decimal('10000')
    assert dec(result['liabilities']) == Decimal('0')
    assert dec(result['equity']) == Decimal('10000')
    assert result['balanced'] is True


@pytest.mark.parametrize(
    'as_of',
    ['2025-12-31', '2026-01-01', '2026-01-15', '2026-01-31', '2026-02-28'],
)
def test_tc_fs_009_balanced_invariant_holds(golden_accounts, golden_lines, as_of, dec):
    """TC-FS-009 (US-2 AC3): any valid ledger, any date, is balanced."""
    result = balance_sheet(golden_accounts, golden_lines, as_of)
    assert result['balanced'] is True
    assert dec(result['assets']) == dec(result['liabilities']) + dec(result['equity'])


def test_tc_fs_010_as_of_date_is_inclusive(ledger_factory, dec):
    """TC-FS-010 (US-2 R2.1): transactions after the as-of date are excluded."""
    rows = [
        ('2026-01-01', 'E1', '1000', '1000', ''),
        ('2026-01-01', 'E1', '3000', '', '1000'),
        ('2026-01-31', 'E2', '1000', '500', ''),
        ('2026-01-31', 'E2', '4000', '', '500'),
        ('2026-02-01', 'E3', '1000', '700', ''),
        ('2026-02-01', 'E3', '4000', '', '700'),
    ]
    accounts, lines = ledger_factory(rows)

    before = balance_sheet(accounts, lines, '2026-01-30')
    on_last = balance_sheet(accounts, lines, '2026-01-31')
    after = balance_sheet(accounts, lines, '2026-02-01')

    assert dec(before['assets']) == Decimal('1000')
    assert dec(before['equity']) == Decimal('1000')
    assert dec(on_last['assets']) == Decimal('1500')
    assert dec(on_last['equity']) == Decimal('1500')
    assert dec(after['assets']) == Decimal('2200')
    assert dec(after['equity']) == Decimal('2200')
    assert before['balanced'] and on_last['balanced'] and after['balanced']


def test_tc_fs_011_liabilities_and_equity_accounts(ledger_factory, dec):
    """TC-FS-011 (US-2 R2.2/R2.3/R2.4): liability and equity balances are reported."""
    rows = [
        ('2026-01-01', 'E1', '1000', '5000', ''),
        ('2026-01-01', 'E1', '2000', '', '2000'),
        ('2026-01-01', 'E1', '3000', '', '3000'),
        ('2026-01-10', 'E2', '1000', '1000', ''),
        ('2026-01-10', 'E2', '4000', '', '1000'),
        ('2026-01-20', 'E3', '5000', '300', ''),
        ('2026-01-20', 'E3', '1000', '', '300'),
    ]
    accounts, lines = ledger_factory(rows)

    result = balance_sheet(accounts, lines, '2026-01-31')

    assert dec(result['assets']) == Decimal('5700')
    assert dec(result['liabilities']) == Decimal('2000')
    assert dec(result['equity']) == Decimal('3700')
    assert result['balanced'] is True


def test_tc_fs_012_equity_includes_current_earnings(ledger_factory, dec):
    """TC-FS-012 (US-2 R2.4): equity contains cumulative net income when no equity account exists."""
    rows = [
        ('2026-01-05', 'E1', '1000', '1000', ''),
        ('2026-01-05', 'E1', '4000', '', '1000'),
        ('2026-01-06', 'E2', '5000', '400', ''),
        ('2026-01-06', 'E2', '1000', '', '400'),
    ]
    accounts, lines = ledger_factory(rows)

    result = balance_sheet(accounts, lines, '2026-01-31')

    assert dec(result['assets']) == Decimal('600')
    assert dec(result['liabilities']) == Decimal('0')
    assert dec(result['equity']) == Decimal('600')
    assert result['balanced'] is True
