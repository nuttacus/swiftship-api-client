"""Run all SwiftShip Logistics demonstrations from one entry point."""

import customer_reviews
import delivery_management
import meal_api
import parcel_database


def main() -> None:
    """Execute each project module in sequence."""
    modules = (
        ("Delivery management", delivery_management.main),
        ("Database operations", parcel_database.main),
        ("Customer reviews", customer_reviews.main),
        ("Meal API", meal_api.main),
    )

    for title, run_module in modules:
        print(f"\n{'=' * 60}")
        print(f"{title}")
        print("=" * 60)
        run_module()


if __name__ == "__main__":
    main()
