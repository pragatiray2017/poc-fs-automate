# Stories for minifs

## Interface
- Python: `load_accounts(path)`, `load_lines(path)`, `income_statement(accounts, lines, start, end)`, `balance_sheet(accounts, lines, as_of)`
- CLI: `python -m minifs.cli --accounts A.csv --lines L.csv --start YYYY-MM-DD --end YYYY-MM-DD` (run with `PYTHONPATH=src`)
- Accounts CSV columns: `code,name,type` (types: `asset`, `liability`, `equity`, `revenue`, `expense`)
- Ledger CSV columns: `date,entry_id,account,debit,credit` (ISO dates, blank means zero)
- Amounts are returned as `Decimal` (strings in CLI JSON output)

## US-1 Income statement for a period
Rules: start and end dates are both INCLUSIVE. Revenue = credits minus debits on revenue accounts. Expenses = debits minus credits on expense accounts. Net income = revenue minus expenses.
- AC1: Given qa/golden data, period 2026-01-01 to 2026-01-31, revenue is 3500, expenses 1200, net income 2300.
- AC2: Given qa/golden data, period 2026-01-01 to 2026-01-15, revenue is 3000, expenses 0, net income 3000.
- AC3: A period with no transactions returns zeros for all values.

## US-2 Balance sheet as of a date
Rules: includes all transactions up to and INCLUDING the as-of date. Assets = debit balance of asset accounts. Liabilities = credit balance of liability accounts. Equity = credit balance of equity accounts PLUS cumulative net income to date (current earnings). The output field `balanced` is true when assets = liabilities + equity.
- AC1: Given qa/golden data, as of 2026-01-31: assets 12300, liabilities 0, equity 12300, balanced true.
- AC2: Given qa/golden data, as of 2026-01-01: assets 10000, liabilities 0, equity 10000, balanced true.
- AC3: For any valid ledger and any date, balanced is true.

## US-3 Input validation
Rules: each entry (all lines sharing an `entry_id`) must have total debits equal to total credits, otherwise raise `ValueError`. A line referencing an unknown account raises `ValueError`.
- AC1: A ledger containing an entry with debit 100 and credit 90 raises `ValueError` from both statements.
- AC2: A line with an account code not in the accounts file raises `ValueError`.
