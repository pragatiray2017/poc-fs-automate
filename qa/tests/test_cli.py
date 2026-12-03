import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLDEN = REPO_ROOT / 'qa' / 'golden'


def run_cli(*extra_args):
    env = dict(os.environ)
    env['PYTHONPATH'] = str(REPO_ROOT / 'src')
    command = [
        sys.executable,
        '-m',
        'minifs.cli',
        '--accounts',
        str(GOLDEN / 'accounts.csv'),
        '--lines',
        str(GOLDEN / 'ledger.csv'),
        *extra_args,
    ]
    return subprocess.run(
        command, cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=False
    )


def test_tc_fs_027_cli_prints_golden_values_as_strings():
    """TC-FS-027: CLI JSON matches expected.json and uses string amounts."""
    expected = json.loads((GOLDEN / 'expected.json').read_text(encoding='utf-8'))
    completed = run_cli('--start', '2026-01-01', '--end', '2026-01-31')
    assert completed.returncode == 0, completed.stderr

    output = json.loads(completed.stdout)
    assert output['income_statement'] == {
        key: value
        for key, value in expected['income_statement'][0].items()
        if key not in {'start', 'end'}
    }
    assert output['balance_sheet'] == {
        key: value
        for key, value in expected['balance_sheet'][0].items()
        if key != 'as_of'
    }
    assert all(isinstance(value, str) for value in output['income_statement'].values())


def test_tc_fs_028_cli_exits_successfully_on_valid_input():
    """TC-FS-028: a valid run exits 0 and prints parseable JSON."""
    completed = run_cli('--start', '2026-01-01', '--end', '2026-01-15')
    assert completed.returncode == 0, completed.stderr
    output = json.loads(completed.stdout)
    assert output['income_statement']['revenue'] == '3000'
    assert output['income_statement']['expenses'] == '0'
    assert output['income_statement']['net_income'] == '3000'
