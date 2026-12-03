"""Tests for US-1: income statement for a period."""

from decimal import Decimal

import pytest

from minifs.statements import income_statement


def test_tc_fs_001_income_statement_full_january(golden_accounts, golden_lines, dec):
    """TC-FS-001 (US-1 AC1): golden data, 2026-01-01..2026-01-31."""
    result = income_statement(golden_accounts, golden_lines, '2026-01-01', '2026-01-31')
    assert dec(result['revenue']) == Decimal('3500')
    assert dec(result['expenses']) == Decimal('1200')
    assert dec(result['net_income']) == Decimal('2300')


def test_tc_fs_002_income_statement_first_half_january(golden_accounts, golden_lines, dec):
    """TC-FS-002 (US-1 AC2): golden data, 2026-01-01..2026-01-15."""
    result = income_statement(golden_accounts, golden_lines, '2026-01-01', '2026-01-15')
    assert dec(result['revenue']) == Decimal('3000')
    assert dec(result['expenses']) == Decimal('0')
    assert dec(result['net_income']) == Decimal('3000')


def test_tc_fs_003_income_statement_empty_period(golden_accounts, golden_lines, dec):
    """TC-FS-003 (US-1 AC3): period with no transactions returns zeros."""
    result = income_statement(golden_accounts, golden_lines, '2025-12-01', '2025-12-31')
    assert dec(result['revenue']) == Decimal('0')
    assert dec(result['expenses']) == Decimal('0')
    assert dec(result['net_income']) == Decimal('0')


def test_tc_fs_004_period_boundaries_are_inclusive(ledger_factory, dec):
    """TC-FS-004 (US-1 R1.1): start and end dates are included, adjacent days are not."""
    rows = [
        ('2025-12-31', 'E1', '1000', '100', ''),
        ('2025-12-31', 'E1', '4000', '', '100'),
        ('2026-01-01', 'E2', '1000', '200', ''),
        ('2026-01-01', 'E2', '4000', '', '200'),
        ('2026-01-15', 'E3', '1000', '300', ''),
        ('2026-01-15', 'E3', '4000', '', '300'),
        ('2026-01-16', 'E4', '1000', '400', ''),
        ('2026-01-16', 'E4', '4000', '', '400'),
    ]
    accounts, lines = ledger_factory(rows)

    result = income_statement(accounts, lines, '2026-01-01', '2026-01-15')

    assert dec(result['revenue']) == Decimal('500')
    assert dec(result['expenses']) == Decimal('0')
    assert dec(result['net_income']) == Decimal('500')


def test_tc_fs_005_contra_entries_are_netted(ledger_factory, dec):
    """TC-FS-005 (US-1 R1.2/R1.3): debits to revenue and credits to expense reduce totals."""
    rows = [
        ('2026-01-05', 'E1', '4000', '100', ''),
        ('2026-01-05', 'E1', '1000', '', '100'),
        ('2026-01-06', 'E2', '1000', '50', ''),
        ('2026-01-06', 'E2', '4000', '', '50'),
        ('2026-01-07', 'E3', '1000', '30', ''),
        ('2026-01-07', 'E3', '5000', '', '30'),
        ('2026-01-08', 'E4', '5000', '80', ''),
        ('2026-01-08', 'E4', '1000', '', '80'),
    ]
    accounts, lines = ledger_factory(rows)

    result = income_statement(accounts, lines, '2026-01-01', '2026-01-31')

    assert dec(result['revenue']) == Decimal('-50')
    assert dec(result['expenses']) == Decimal('50')
    assert dec(result['net_income']) == Decimal('-100')


def test_tc_fs_006_decimal_arithmetic_is_exact(ledger_factory):
    """TC-FS-006 (Interface): amounts are exact Decimals, not floats."""
    rows = [
        ('2026-01-01', 'E1', '1000', '0.1', ''),
        ('2026-01-01', 'E1', '4000', '', '0.1'),
        ('2026-01-02', 'E2', '1000', '0.2', ''),
        ('2026-01-02', 'E2', '4000', '', '0.2'),
    ]
    accounts, lines = ledger_factory(rows)

    result = income_statement(accounts, lines, '2026-01-01', '2026-01-31')

    assert isinstance(result['revenue'], Decimal)
    assert result['revenue'] == Decimal('0.3')
    assert result['revenue'] != 0.30000000000000004
