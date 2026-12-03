import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

GOLDEN = REPO_ROOT / 'qa' / 'golden'


@pytest.fixture(scope='session')
def golden():
    from minifs.statements import load_accounts, load_lines

    return load_accounts(GOLDEN / 'accounts.csv'), load_lines(GOLDEN / 'ledger.csv')


@pytest.fixture
def make_ledger(tmp_path):
    from minifs.statements import load_accounts, load_lines

    def _make(accounts_rows, ledger_rows):
        accounts_path = tmp_path / 'accounts.csv'
        accounts_path.write_text(
            'code,name,type\n'
            + ''.join(f'{code},{name},{kind}\n' for code, name, kind in accounts_rows),
            encoding='utf-8',
        )
        lines_path = tmp_path / 'ledger.csv'
        lines_path.write_text(
            'date,entry_id,account,debit,credit\n'
            + ''.join(','.join(str(cell) for cell in row) + '\n' for row in ledger_rows),
            encoding='utf-8',
        )
        return load_accounts(accounts_path), load_lines(lines_path)

    return _make
