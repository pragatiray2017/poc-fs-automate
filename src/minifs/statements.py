import csv
from collections import defaultdict
from decimal import Decimal


def load_accounts(path):
    with open(path, newline='', encoding='utf-8') as f:
        return {
            row['code']: {'name': row['name'], 'type': row['type']}
            for row in csv.DictReader(f)
        }


def load_lines(path):
    with open(path, newline='', encoding='utf-8') as f:
        return [
            {
                'date': row['date'],
                'entry_id': row['entry_id'],
                'account': row['account'],
                'debit': Decimal(row['debit'] or '0'),
                'credit': Decimal(row['credit'] or '0'),
            }
            for row in csv.DictReader(f)
        ]


def validate(lines, accounts):
    entries = defaultdict(lambda: [Decimal('0'), Decimal('0')])
    for line in lines:
        if line['account'] not in accounts:
            raise ValueError('Unknown account ' + line['account'])
        entries[line['entry_id']][0] += line['debit']
        entries[line['entry_id']][1] += line['credit']

    for entry_id, (debits, credits) in entries.items():
        if debits != credits:
            raise ValueError('Unbalanced entry ' + entry_id)


def balances(lines, start, end):
    totals = defaultdict(Decimal)
    for line in lines:
        if start and line['date'] < start:
            continue
        if end and line['date'] > end:
            continue
        totals[line['account']] += line['debit'] - line['credit']
    return totals


def total(account_balances, accounts, kind):
    return sum(
        (value for code, value in account_balances.items() if accounts[code]['type'] == kind),
        Decimal('0'),
    )


def income_statement(accounts, lines, start, end):
    validate(lines, accounts)
    account_balances = balances(lines, start, end)
    revenue = Decimal('0') - total(account_balances, accounts, 'revenue')
    expenses = total(account_balances, accounts, 'expense')
    return {
        'revenue': revenue,
        'expenses': expenses,
        'net_income': revenue - expenses,
    }


def balance_sheet(accounts, lines, as_of):
    validate(lines, accounts)
    account_balances = balances(lines, None, as_of)
    assets = total(account_balances, accounts, 'asset')
    liabilities = Decimal('0') - total(account_balances, accounts, 'liability')
    equity = Decimal('0') - total(account_balances, accounts, 'equity')
    current_earnings = (
        Decimal('0') - total(account_balances, accounts, 'revenue')
        - total(account_balances, accounts, 'expense')
    )
    equity += current_earnings
    return {
        'assets': assets,
        'liabilities': liabilities,
        'equity': equity,
        'balanced': assets == liabilities + equity,
    }
