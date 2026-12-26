# Adam Hansen — Project Portfolio

Computer Science student at Florida Atlantic University, interested in cybersecurity, cloud platforms, and software engineering. Expected graduation: May 2028.

## Projects

| Project | Technologies | What to explore |
| --- | --- | --- |
| [Security Log Analyzer](security-log-analyzer/README.md) | Python, SQL, MySQL | Rolling-window failed-login detection, validated CSV input, CSV/JSON reports, and optional event storage |
| [Starbucks Store Management System](starbucks-store-management/README.md) | Python, MySQL, Tkinter | Relational modeling, parameterized queries, stored routines, transactions, and desktop interfaces |
| [Car Dealership Management System](car-dealership-management/README.md) | C++ | Classes, encapsulation, operator overloading, friend functions, and inventory/purchase simulation |

Each project README includes setup instructions, examples, verification details, and known limitations. Starbucks coursework credits both Adam Hansen and Elijah Smith.

## Start here

- **No database needed:** run the Security Log Analyzer against its fictional sample CSV.
- **C++ example:** compile the dealership app and follow the captured purchase session.
- **Database example:** import the Starbucks sample into a disposable local MySQL database and run the console or GUI.

## Verification

- Security Log Analyzer: 20 local tests passed; all 22 tests, including two live MySQL tests, passed in [GitHub Actions](https://github.com/aadamhansen/projects/actions/runs/52024404307).
- Car Dealership: compiled with C++17; customer browsing, purchase total, and administrator inventory flows checked.
- Starbucks: database import, stored routines, and the complete console flow passed against disposable MySQL 8.4 in [Coursework checks](https://github.com/aadamhansen/projects/actions/runs/52027857420). Both Python interfaces compile; GUI interaction remains unverified.

View [GitHub Actions](https://github.com/aadamhansen/projects/actions) for current CI results. The classroom apps have documented limitations; this portfolio does not claim production deployment.
