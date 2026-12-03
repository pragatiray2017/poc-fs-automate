import pytest

from minifs.statements import balance_sheet, income_statement, load_lines

ACCOUNTS = [
    ('1000', 'Cash', 'asset'),
    ('4000', 'Sales Revenue', 'revenue'),
]

UNBALANCED_LEDGER = [
    ('2026-06-01', 'E1', '1000', '100', ''),
    ('2026-06-01', 'E1', '4000', '', '90'),
]

UNKNOWN_ACCOUNT_LEDGER = [
    ('2026-06-01', 'E1', '1000', '100', ''),
    ('2026-06-01', 'E1', '9999', '', '100'),
]


def test_tc_fs_021_unbalanced_entry_raises_from_income_statement(make_ledger):
    """TC-FS-021: US-3 AC1 - unbalanced entry raises ValueError."""
    accounts, lines = make_ledger(ACCOUNTS, UNBALANCED_LEDGER)
    with pytest.raises(ValueError):
        income_statement(accounts, lines, '2026-06-01', '2026-06-30')


def test_tc_fs_022_unbalanced_entry_raises_from_balance_sheet(make_ledger):
    """TC-FS-022: US-3 AC1 - unbalanced entry raises ValueError."""
    accounts, lines = make_ledger(ACCOUNTS, UNBALANCED_LEDGER)
    with pytest.raises(ValueError):
        balance_sheet(accounts, lines, '2026-06-30')


@pytest.mark.parametrize('statement', ['income', 'balance'])
def test_tc_fs_023_unknown_account_raises(make_ledger, statement):
    """TC-FS-023: US-3 AC2 - a line on an unknown account raises ValueError."""
    accounts, lines = make_ledger(ACCOUNTS, UNKNOWN_ACCOUNT_LEDGER)
    with pytest.raises(ValueError):
        if statement == 'income':
            income_statement(accounts, lines, '2026-06-01', '2026-06-30')
        else:
            balance_sheet(accounts, lines, '2026-06-30')


def test_tc_fs_024_unbalanced_multi_line_entry_raises(make_ledger):
    """TC-FS-024: R3.1 - totals are summed across all lines of an entry."""
    accounts, lines = make_ledger(
        ACCOUNTS,
        [
            ('2026-06-01', 'E1', '1000', '100', ''),
            ('2026-06-01', 'E1', '1000', '50', ''),
            ('2026-06-01', 'E1', '4000', '', '100'),
        ],
    )
    with pytest.raises(ValueError):
        income_statement(accounts, lines, '2026-06-01', '2026-06-30')


def test_tc_fs_025_unknown_account_outside_period_raises(make_ledger):
    """TC-FS-025: assumed A5 - validation covers the whole ledger, not just the period."""
    accounts, lines = make_ledger(
        ACCOUNTS,
        [
            ('2025-01-01', 'E0', '1000', '10', ''),
            ('2025-01-01', 'E0', '9999', '', '10'),
        ],
    )
    with pytest.raises(ValueError):
        income_statement(accounts, lines, '2026-06-01', '2026-06-30')


def test_tc_fs_026_validation_message_names_the_problem(make_ledger):
    """TC-FS-026: R3.1/R3.2 - the error identifies the entry or the account."""
    accounts, lines = make_ledger(ACCOUNTS, UNBALANCED_LEDGER)
    with pytest.raises(ValueError, match='E1'):
        income_statement(accounts, lines, '2026-06-01', '2026-06-30')

    accounts, lines = make_ledger(ACCOUNTS, UNKNOWN_ACCOUNT_LEDGER)
    with pytest.raises(ValueError, match='9999'):
        balance_sheet(accounts, lines, '2026-06-30')


def test_tc_fs_011_blank_amounts_load_as_zero(tmp_path):
    """TC-FS-011: interface - blank debit/credit cells are zero."""
    ledger = tmp_path / 'ledger.csv'
    ledger.write_text(
        'date,entry_id,account,debit,credit\n'
        '2026-01-01,E1,1000,10000,\n'
        '2026-01-01,E1,4000,,10000\n',
        encoding='utf-8',
    )
    lines = load_lines(ledger)
    assert [line['debit'] for line in lines] == [10000, 0]
    assert [line['credit'] for line in lines] == [0, 10000]
