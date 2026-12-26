# Car Dealership Management System

A C++ console coursework project demonstrating classes, constructors, encapsulation, vectors, operator overloading, and friend functions through a vehicle inventory simulation.

## Features

- Browse a three-vehicle sample inventory and inspect vehicle details.
- Add and delete vehicles through a demonstration administrator menu.
- Calculate purchase totals with a fixed 6% sales tax and optional warranty.
- Display a customer review entered during the session.
- Demonstrate average-price calculation with `operator+`, a price/year comparison with `operator<`, and an annual fuel-cost estimate through a friend function.

## Build and run

Use a C++17 compiler. From this directory on Linux or macOS:

```sh
g++ -std=c++17 -Wall -Wextra -pedantic CarDealership.cpp -o dealership
./dealership
```

With MinGW on Windows:

```powershell
g++ -std=c++17 -Wall -Wextra -pedantic CarDealership.cpp -o dealership.exe
.\dealership.exe
```

The program prints friend-function demonstrations, then asks for **1: Admin** or **2: Customer**. The classroom administrator login is `admin` / `password123`. The unused `ADMIN_PASSWORD` constant is not the value checked by `AdminLogin()`.

## Example purchase

Choose customer `2`, purchase `2`, decline extra vehicle details with `n`, enter car ID `1`, choose no warranty `4`, and decline a review with `n`.

| Item | Amount |
| --- | ---: |
| Hyundai Elantra | $25,460.43 |
| Sales tax at 6% | $1,527.63 |
| Warranty | $0.00 |
| Total | $26,988.06 |

See [an actual captured session](examples/purchase-session.txt) for console output.

## Design and limitations

`car` owns vehicle attributes; member functions calculate totals, and friend functions access private data for the demonstrations. A `vector<car>` stores inventory during the current process.

This is a classroom simulation. Fixed demonstration credentials are visible in source and provide no production security. Inventory and reviews are not saved to disk; purchases display totals without removing vehicles or recording sales. IDs are explicitly supplied, not randomly generated. Reviews are displayed rather than stored. Fuel estimates cover fuel only, and the price/year comparison is a simplified exercise rather than a valuation model. Input validation and recursive menus remain areas for improvement.

## Verification

Compiled with GCC using C++17 and `-Wall -Wextra -pedantic`. Exercised customer browsing, a purchase with a checked total, and administrator add/display/delete flows. The original source has one compiler warning for an unused variable in `CalculatePurchase()`.

Original coursework code is preserved. This portfolio preparation adds documentation and a captured example. Future improvements could include persistence, validated input, iterative menus, and unique-ID checks.

