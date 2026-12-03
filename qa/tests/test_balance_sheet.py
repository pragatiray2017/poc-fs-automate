from decimal import Decimal

from minifs.statements import balance_sheet


def test_tc_fs_012_balance_sheet_as_of_january_31(golden):
    """TC-FS-012: US-2 AC1 - golden data as of 2026-01-31."""
    accounts, lines = golden
    result = balance_sheet(accounts, lines, '2026-01-31')
    assert result['assets'] == Decimal('12300')
    assert result['liabilities'] == Decimal('0')
    assert result['equity'] == Decimal('12300')
    assert result['balanced'] is True


def test_tc_fs_013_balance_sheet_as_of_january_1(golden):
    """TC-FS-013: US-2 AC2 - golden data as of 2026-01-01."""
    accounts, lines = golden
    result = balance_sheet(accounts, lines, '2026-01-01')
    assert result['assets'] == Decimal('10000')
    assert result['liabilities'] == Decimal('0')
    assert result['equity'] == Decimal('10000')
    assert result['balanced'] is True


def test_tc_fs_014_balance_sheet_as_of_date_inclusive(golden):
    """TC-FS-014: R2.1 - the 2026-01-15 posting is included as of 2026-01-15."""
    accounts, lines = golden
    result = balance_sheet(accounts, lines, '2026-01-15')
    assert result['assets'] == Decimal('13000')
    assert result['liabilities'] == Decimal('0')
    assert result['equity'] == Decimal('13000')
    assert result['balanced'] is True


def test_tc_fs_015_balance_sheet_before_any_transaction(golden):
    """TC-FS-015: as-of before the first posting gives zeros and stays balanced."""
    accounts, lines = golden
    result = balance_sheet(accounts, lines, '2025-12-31')
    assert result == {
        'assets': Decimal('0'),
        'liabilities': Decimal('0'),
        'equity': Decimal('0'),
        'balanced': True,
    }


def test_tc_fs_016_liabilities_are_credit_balances(make_ledger):
    """TC-FS-016: R2.3 - a liability credit balance is reported as a liability."""
    accounts, lines = make_ledger(
        [
            ('1000', 'Cash', 'asset'),
            ('2000', 'Accounts Payable', 'liability'),
            ('3000', 'Owner Equity', 'equity'),
        ],
        [
            ('2026-03-01', 'E1', '1000', '500', ''),
            ('2026-03-01', 'E1', '2000', '', '500'),
        ],
    )
    result = balance_sheet(accounts, lines, '2026-03-01')
    assert result['assets'] == Decimal('500')
    assert result['liabilities'] == Decimal('500')
    assert result['equity'] == Decimal('0')
    assert result['balanced'] is True


def test_tc_fs_017_equity_includes_current_earnings(make_ledger):
    """TC-FS-017: R2.4 - equity postings plus cumulative net income to date."""
    accounts, lines = make_ledger(
        [
            ('1000', 'Cash', 'asset'),
            ('3000', 'Owner Equity', 'equity'),
            ('4000', 'Sales Revenue', 'revenue'),
            ('5000', 'Rent Expense', 'expense'),
        ],
        [
            ('2026-04-01', 'E1', '1000', '1000', ''),
            ('2026-04-01', 'E1', '3000', '', '1000'),
            ('2026-04-02', 'E2', '1000', '800', ''),
            ('2026-04-02', 'E2', '4000', '', '800'),
            ('2026-04-03', 'E3', '5000', '300', ''),
            ('2026-04-03', 'E3', '1000', '', '300'),
        ],
    )
    result = balance_sheet(accounts, lines, '2026-04-03')
    assert result['assets'] == Decimal('1500')
    assert result['liabilities'] == Decimal('0')
    assert result['equity'] == Decimal('1500')
    assert result['balanced'] is True


def test_tc_fs_018_balance_sheet_stays_balanced_on_every_date(golden):
    """TC-FS-018: US-2 AC3 - balanced is true for every date around the ledger."""
    accounts, lines = golden
    dates = {line['date'] for line in lines}
    dates |= {'2025-12-31', '2026-02-01'}
    for as_of in sorted(dates):
        result = balance_sheet(accounts, lines, as_of)
        assert result['balanced'] is True, f'not balanced as of {as_of}'
        assert result['assets'] == result['liabilities'] + result['equity']


def test_tc_fs_019_balance_sheet_return_types(golden):
    """TC-FS-019: interface - Decimal amounts and a bool flag."""
    accounts, lines = golden
    result = balance_sheet(accounts, lines, '2026-01-31')
    assert isinstance(result['assets'], Decimal)
    assert isinstance(result['liabilities'], Decimal)
    assert isinstance(result['equity'], Decimal)
    assert isinstance(result['balanced'], bool)


def test_tc_fs_020_multi_line_entry_is_balanced(make_ledger):
    """TC-FS-020: R3.1 - an entry with three lines is validated as one entry."""
    accounts, lines = make_ledger(
        [('1000', 'Cash', 'asset'), ('1100', 'Receivable', 'asset'), ('4000', 'Sales', 'revenue')],
        [
            ('2026-05-01', 'E1', '1000', '600', ''),
            ('2026-05-01', 'E1', '1100', '400', ''),
            ('2026-05-01', 'E1', '4000', '', '1000'),
        ],
    )
    result = balance_sheet(accounts, lines, '2026-05-01')
    assert result['assets'] == Decimal('1000')
    assert result['balanced'] is True
