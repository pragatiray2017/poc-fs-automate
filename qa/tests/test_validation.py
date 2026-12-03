"""Tests for US-3: input validation."""

from decimal import Decimal

import pytest

from minifs.statements import balance_sheet, income_statement


def test_tc_fs_013_unbalanced_entry_rejected(ledger_factory):
    """TC-FS-013 (US-3 AC1): debit 100 / credit 90 raises ValueError from both statements."""
    rows = [
        ('2026-01-01', 'E1', '1000', '100', ''),
        ('2026-01-01', 'E1', '4000', '', '90'),
    ]
    accounts, lines = ledger_factory(rows)

    with pytest.raises(ValueError):
        income_statement(accounts, lines, '2026-01-01', '2026-01-31')
    with pytest.raises(ValueError):
        balance_sheet(accounts, lines, '2026-01-31')


def test_tc_fs_014_unknown_account_rejected(ledger_factory):
    """TC-FS-014 (US-3 AC2): a line with an unknown account raises ValueError from both statements."""
    rows = [
        ('2026-01-01', 'E1', '1000', '100', ''),
        ('2026-01-01', 'E1', '9999', '', '100'),
    ]
    accounts, lines = ledger_factory(rows)

    with pytest.raises(ValueError):
        income_statement(accounts, lines, '2026-01-01', '2026-01-31')
    with pytest.raises(ValueError):
        balance_sheet(accounts, lines, '2026-01-31')


def test_tc_fs_015_multi_line_entry_accepted(ledger_factory, dec):
    """TC-FS-015 (US-3 R3.1): an entry split over several lines is accepted when it balances."""
    rows = [
        ('2026-01-10', 'E1', '1000', '300', ''),
        ('2026-01-10', 'E1', '1100', '300', ''),
        ('2026-01-10', 'E1', '3000', '', '600'),
    ]
    accounts, lines = ledger_factory(rows)

    income = income_statement(accounts, lines, '2026-01-01', '2026-01-31')
    balance = balance_sheet(accounts, lines, '2026-01-31')

    assert dec(income['revenue']) == Decimal('0')
    assert dec(balance['assets']) == Decimal('600')
    assert dec(balance['equity']) == Decimal('600')
    assert balance['balanced'] is True


def test_tc_fs_016_small_imbalance_rejected(ledger_factory):
    """TC-FS-016 (US-3 AC1): a 0.01 imbalance is still rejected."""
    rows = [
        ('2026-01-01', 'E1', '1000', '100.00', ''),
        ('2026-01-01', 'E1', '4000', '', '99.99'),
    ]
    accounts, lines = ledger_factory(rows)

    with pytest.raises(ValueError):
        income_statement(accounts, lines, '2026-01-01', '2026-01-31')
    with pytest.raises(ValueError):
        balance_sheet(accounts, lines, '2026-01-31')


def test_tc_fs_017_unknown_account_outside_period_rejected(ledger_factory):
    """TC-FS-017 (US-3 AC2, assumed AS-4): validation covers the whole ledger, not only the period."""
    rows = [
        ('2025-12-31', 'E0', '9999', '100', ''),
        ('2025-12-31', 'E0', '1000', '', '100'),
        ('2026-01-05', 'E1', '1000', '200', ''),
        ('2026-01-05', 'E1', '4000', '', '200'),
    ]
    accounts, lines = ledger_factory(rows)

    with pytest.raises(ValueError):
        income_statement(accounts, lines, '2026-01-01', '2026-01-31')
    with pytest.raises(ValueError):
        balance_sheet(accounts, lines, '2026-01-31')
