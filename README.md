# SwiftShip Logistics Toolkit

A Python project demonstrating object-oriented design, SQLite operations, CSV validation and REST API integration for a fictional logistics company.

## The four parts

| Part | File | What it covers |
| --- | --- | --- |
| 1 | `delivery_management.py` | Delivery classes, encapsulation, inheritance, polymorphism and custom exceptions |
| 2 | `parcel_database.py` | SQLite parcel CRUD operations with file and console logging |
| 3 | `customer_reviews.py` | Customer review CSV reads, updates and validation exceptions |
| 4 | `meal_api.py` | MealDB API requests and simulated category CRUD operations |

## Run it

```
pip install -r requirements.txt     # requests
python main.py
```

Part 4 needs an internet connection. The database, log and JSON store files are created when the programs run.

## What I learned

Abstract classes and encapsulation, parameterised database access, validating real-world data, writing logs, and handling API failures without crashing.

## Next steps

- Add unit tests for the delivery cost calculation and review validation.

Built by Chloe.
