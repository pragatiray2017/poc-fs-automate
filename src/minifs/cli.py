import argparse
import json

from minifs.statements import (
    balance_sheet,
    income_statement,
    load_accounts,
    load_lines,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--accounts', required=True)
    parser.add_argument('--lines', required=True)
    parser.add_argument('--start', required=True)
    parser.add_argument('--end', required=True)
    args = parser.parse_args()

    accounts = load_accounts(args.accounts)
    lines = load_lines(args.lines)
    output = {
        'income_statement': income_statement(accounts, lines, args.start, args.end),
        'balance_sheet': balance_sheet(accounts, lines, args.end),
    }
    print(json.dumps(output, default=str, indent=2))


if __name__ == '__main__':
    main()
