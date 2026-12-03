from decimal import Decimal

from minifs.statements import income_statement


def test_tc_fs_001_income_statement_full_january(golden):
    """TC-FS-001: US-1 AC1 - golden data for 2026-01-01..2026-01-31."""
    accounts, lines = golden
    result = income_statement(accounts, lines, '2026-01-01', '2026-01-31')
    assert result['revenue'] == Decimal('3500')
    assert result['expenses'] == Decimal('1200')
    assert result['net_income'] == Decimal('2300')


def test_tc_fs_002_income_statement_first_half_of_january(golden):
    """TC-FS-002: US-1 AC2 - golden data for 2026-01-01..2026-01-15."""
    accounts, lines = golden
    result = income_statement(accounts, lines, '2026-01-01', '2026-01-15')
    assert result['revenue'] == Decimal('3000')
    assert result['expenses'] == Decimal('0')
    assert result['net_income'] == Decimal('3000')


def test_tc_fs_003_income_statement_empty_period(golden):
    """TC-FS-003: US-1 AC3 - a period with no transactions returns zeros."""
    accounts, lines = golden
    result = income_statement(accounts, lines, '2025-12-01', '2025-12-31')
    assert result == {
        'revenue': Decimal('0'),
        'expenses': Decimal('0'),
        'net_income': Decimal('0'),
    }


def test_tc_fs_004_income_statement_single_day(golden):
    """TC-FS-004: end-date boundary - only 2026-01-31 postings are in scope."""
    accounts, lines = golden
    result = income_statement(accounts, lines, '2026-01-31', '2026-01-31')
    assert result['revenue'] == Decimal('500')
    assert result['expenses'] == Decimal('1200')
    assert result['net_income'] == Decimal('-700')


def test_tc_fs_005_income_statement_start_date_inclusive(golden):
    """TC-FS-005: start-date boundary - the 2026-01-15 sale is included."""
    accounts, lines = golden
    result = income_statement(accounts, lines, '2026-01-15', '2026-01-15')
    assert result['revenue'] == Decimal('3000')
    assert result['expenses'] == Decimal('0')
    assert result['net_income'] == Decimal('3000')


def test_tc_fs_006_revenue_is_credits_minus_debits(make_ledger):
    """TC-FS-006: a debit on a revenue account reduces revenue."""
    accounts, lines = make_ledger(
        [('1000', 'Cash', 'asset'), ('4000', 'Sales Revenue', 'revenue')],
        [
            ('2026-02-01', 'E1', '1000', '1000', ''),
            ('2026-02-01', 'E1', '4000', '', '1000'),
            ('2026-02-02', 'E2', '4000', '200', ''),
            ('2026-02-02', 'E2', '1000', '', '200'),
        ],
    )
    result = income_statement(accounts, lines, '2026-02-01', '2026-02-28')
    assert result['revenue'] == Decimal('800')
    assert result['expenses'] == Decimal('0')
    assert result['net_income'] == Decimal('800')


def test_tc_fs_007_expenses_are_debits_minus_credits(make_ledger):
    """TC-FS-007: a credit on an expense account reduces expenses."""
    accounts, lines = make_ledger(
        [('1000', 'Cash', 'asset'), ('5000', 'Rent Expense', 'expense')],
        [
            ('2026-02-01', 'E1', '5000', '1000', ''),
            ('2026-02-01', 'E1', '1000', '', '1000'),
            ('2026-02-02', 'E2', '1000', '300', ''),
            ('2026-02-02', 'E2', '5000', '', '300'),
        ],
    )
    result = income_statement(accounts, lines, '2026-02-01', '2026-02-28')
    assert result['revenue'] == Decimal('0')
    assert result['expenses'] == Decimal('700')
    assert result['net_income'] == Decimal('-700')


def test_tc_fs_008_income_statement_start_after_end(golden):
    """TC-FS-008: assumed A2 - start after end behaves as an empty period."""
    accounts, lines = golden
    result = income_statement(accounts, lines, '2026-02-01', '2026-01-01')
    assert result == {
        'revenue': Decimal('0'),
        'expenses': Decimal('0'),
        'net_income': Decimal('0'),
    }


def test_tc_fs_009_income_statement_values_are_decimal(golden):
    """TC-FS-009: interface - statement values are Decimal."""
    accounts, lines = golden
    result = income_statement(accounts, lines, '2026-01-01', '2026-01-31')
    assert all(isinstance(value, Decimal) for value in result.values())


def test_tc_fs_010_income_statement_aggregates_accounts(make_ledger):
    """TC-FS-010: revenue and expenses aggregate across accounts of the same type."""
    accounts, lines = make_ledger(
        [
            ('1000', 'Cash', 'asset'),
            ('4000', 'Sales Revenue', 'revenue'),
            ('4100', 'Service Revenue', 'revenue'),
            ('5000', 'Rent Expense', 'expense'),
            ('5100', 'Utilities Expense', 'expense'),
        ],
        [
            ('2026-03-01', 'E1', '1000', '1000', ''),
            ('2026-03-01', 'E1', '4000', '', '1000'),
            ('2026-03-02', 'E2', '1000', '500', ''),
            ('2026-03-02', 'E2', '4100', '', '500'),
            ('2026-03-03', 'E3', '5000', '200', ''),
            ('2026-03-03', 'E3', '1000', '', '200'),
            ('2026-03-04', 'E4', '5100', '300', ''),
            ('2026-03-04', 'E4', '1000', '', '300'),
        ],
    )
    result = income_statement(accounts, lines, '2026-03-01', '2026-03-31')
    assert result['revenue'] == Decimal('1500')
    assert result['expenses'] == Decimal('500')
    assert result['net_income'] == Decimal('1000')
