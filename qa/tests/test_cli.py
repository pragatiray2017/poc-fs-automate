"""Tests for the CLI interface."""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'src'
GOLDEN = ROOT / 'qa' / 'golden'


def run_cli(accounts, lines, start, end):
    env = dict(os.environ)
    env['PYTHONPATH'] = str(SRC)
    return subprocess.run(
        [
            sys.executable,
            '-m',
            'minifs.cli',
            '--accounts',
            str(accounts),
            '--lines',
            str(lines),
            '--start',
            start,
            '--end',
            end,
        ],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
    )


def test_tc_fs_018_cli_json_values_and_types():
    """TC-FS-018 (Interface): CLI emits amounts as strings and balanced as a JSON boolean."""
    completed = run_cli(
        GOLDEN / 'accounts.csv', GOLDEN / 'ledger.csv', '2026-01-01', '2026-01-31'
    )

    assert completed.returncode == 0, completed.stderr
    payload = json.loads(completed.stdout)

    income = payload['income_statement']
    balance = payload['balance_sheet']

    assert income['revenue'] == '3500'
    assert income['expenses'] == '1200'
    assert income['net_income'] == '2300'
    assert balance['assets'] == '12300'
    assert balance['liabilities'] == '0'
    assert balance['equity'] == '12300'
    assert balance['balanced'] is True
    for value in ('revenue', 'expenses', 'net_income'):
        assert isinstance(income[value], str)
    for value in ('assets', 'liabilities', 'equity'):
        assert isinstance(balance[value], str)


def test_tc_fs_019_cli_rejects_unbalanced_ledger(tmp_path):
    """TC-FS-019 (US-3 AC1, assumed AS-12): CLI exits non-zero and prints no statement."""
    ledger = tmp_path / 'ledger.csv'
    ledger.write_text(
        'date,entry_id,account,debit,credit\n'
        '2026-01-01,E1,1000,100,\n'
        '2026-01-01,E1,4000,,90\n',
        encoding='utf-8',
    )

    completed = run_cli(GOLDEN / 'accounts.csv', ledger, '2026-01-01', '2026-01-31')

    assert completed.returncode != 0
    assert 'income_statement' not in completed.stdout
