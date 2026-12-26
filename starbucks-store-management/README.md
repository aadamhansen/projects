# Starbucks Store Management System

A Python and MySQL database course project by **Adam Hansen and Elijah Smith**. It models a coffee store's customers, employees, products, orders, order items, and payments, with a console program and a Tkinter desktop interface.

## Features

- Six reporting queries: customer orders, order items, products by category, orders by status, order totals, and order counts.
- A stored function for order totals and a stored procedure for customer payments with an OUT parameter.
- Customer creation, itemized receipts, daily payment reports, product price updates, and orders without recorded payments.
- Parameterized SQL, input validation, transaction commit/rollback, and connection cleanup.
- GUI tabs for creating customers and displaying receipts.

## Files

| File | Purpose |
| --- | --- |
| `console.py` | Original Report 3 console application |
| `gui.py` | Original extra-credit Tkinter application |
| `sql/starbucks.sql` | MySQL schema, sample data, view, function, and procedure |
| `requirements.txt` | Python database connector dependency |

## Setup

Use Python 3 and MySQL 8.0.16 or later. Tkinter must be installed for the GUI; some Linux installations provide it separately as `python3-tk`. The original applications connect to MySQL on `localhost` as `root` and ask for the password at runtime. No password is stored in the files. Edit the connection settings in both applications if using a different local database account.

From this project's directory:

```sh
python -m venv .venv
# Activate .venv using your operating system's activation command.
python -m pip install -r requirements.txt
mysql -u root -p < sql/starbucks.sql
python console.py
# Or:
python gui.py
```

For MySQL Workbench, open and execute `sql/starbucks.sql` instead of using shell redirection. The import creates the `starbucks` database and replaces its project tables, view, and routines; use a disposable local project database. The importing account needs permission to create these objects. MySQL servers with binary logging may require an administrator to permit stored-function creation.

## Trying the sample data

- Customer ID `1` has orders `1` and `6`.
- Order `1` has an item total of `13.00` and a recorded payment of `10.00`.
- The daily payments report for `2026-02-12` returns two payments totaling `15.00`.
- Order `6` has no recorded payment.
- Customer IDs `1` through `6` already exist. Use `7` and a unique email when creating a customer. Some original console prompts suggest `4`, which is already occupied in this export.

The console walks through report sections sequentially and pauses between them. It changes the local database when you create a customer or update a price. Receipts distinguish item totals from recorded payments; the example data intentionally contains different amounts.

## Source and preparation

Recovered from the saved Report 3 Python files and database export dated November 2, 2026. The Python source is preserved. Customer sample records were replaced with fictional demo records, and machine-specific SQL DEFINER clauses were removed for portability. The README, dependency file, and ignore file were added for GitHub use. The unrelated Sakila exercises from Report 2 are excluded.

This is an academic project, with no affiliation with Starbucks. Both original project authors are credited above.

## Validation

Both Python files pass syntax compilation. The repository's **Coursework checks** GitHub Actions workflow imports the SQL export into a disposable MySQL 8.4 server and exercises the stored routines and the original console. See the latest Actions run for the actual result. The GUI is syntax-checked; its visual behavior has not been manually verified.

The opt-in integration check uses a freshly imported, disposable database: it creates customer `7` and updates a product through the console. Do not point it at personal data. After importing the SQL into a fresh test database, set `RUN_STARBUCKS_TESTS=1` and `TEST_MYSQL_PASSWORD` in your terminal, then run:

```sh
python -m unittest discover -s tests -p '*test.py' -v
```

## Database relationships

| Table | Role and relationships |
| --- | --- |
| `customer` | Customer profiles with unique email addresses |
| `employee` | Staff referenced by orders |
| `customerorder` | Each order references one customer and one employee |
| `orderdetail` | Order/product links with quantity and historical item price; composite order/line primary key |
| `product` | Current catalog prices with a nonnegative-price constraint |
| `payment` | Recorded payments; the unique order ID permits at most one payment per order |

`ordertotals` summarizes historical line amounts. The stored function returns an order total; the stored procedure returns recorded payments for a customer. Current product prices do not change historical line prices.

## Scope

This coursework version supports reporting, customer creation, receipts, and price updates. It does not implement a full checkout, stock tracking, payroll, deployment, or multiple payments per order. The console is sequential rather than a free-navigation menu. The GUI implements customer creation and receipts only.

