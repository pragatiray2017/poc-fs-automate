import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'src'
GOLDEN = ROOT / 'qa' / 'golden'

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

DEFAULT_ACCOUNTS = (
    'code,name,type\n'
    '1000,Cash,asset\n'
    '1100,Accounts Receivable,asset\n'
    '2000,Accounts Payable,liability\n'
    '3000,Owner Equity,equity\n'
    '4000,Sales Revenue,revenue\n'
    '5000,Rent Expense,expense\n'
)


@pytest.fixture(scope='session')
def golden_accounts():
    from minifs.statements import load_accounts

    return load_accounts(GOLDEN / 'accounts.csv')


@pytest.fixture(scope='session')
def golden_lines():
    from minifs.statements import load_lines

    return load_lines(GOLDEN / 'ledger.csv')


@pytest.fixture
def ledger_factory(tmp_path):
    """Build a ledger CSV from (date, entry_id, account, debit, credit) rows."""
    from minifs.statements import load_accounts, load_lines

    def _make(rows, accounts_csv=DEFAULT_ACCOUNTS):
        accounts_path = tmp_path / 'accounts.csv'
        accounts_path.write_text(accounts_csv, encoding='utf-8')
        ledger_path = tmp_path / 'ledger.csv'
        body = ''.join(','.join(row) + '\n' for row in rows)
        ledger_path.write_text('date,entry_id,account,debit,credit\n' + body, encoding='utf-8')
        return load_accounts(accounts_path), load_lines(ledger_path)

    return _make


@pytest.fixture
def dec():
    def _dec(value):
        return value if isinstance(value, Decimal) else Decimal(str(value))

    return _dec
