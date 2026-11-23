"""Customer review CSV validation and update demonstrations."""

import csv
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "Question3", "customer_reviews.csv")
LEGACY_CSV_FILE = os.path.join(BASE_DIR, "customer_reviews.csv")
if not os.path.exists(CSV_FILE) and os.path.exists(LEGACY_CSV_FILE):
    CSV_FILE = LEGACY_CSV_FILE
FIELDNAMES = ["review_id", "customer_name", "rating", "comment"]


# 3.3.2 Custom Exception
class ReviewException(Exception):
    """Raised when a customer review record fails validation."""

    pass


# 3.3.4 Exception Reporting helper
def report_exception(e: Exception) -> None:
    """Display the exception type and message in a readable format."""
    print(f"\nException Type: {type(e).__name__}")
    print(f"Exception Message : {e}")


# 3.1.2 Data Validation
def validate_review(row: dict) -> None:
    """Validate a single review record."""
    # Check for missing / empty fields
    for field in FIELDNAMES:
        if not str(row.get(field, "")).strip():
            raise ReviewException(
                f"Validation failed: field '{field}' is missing or empty "
                f"(review_id={row.get('review_id', 'UNKNOWN')!r})."
            )

    # Check rating range
    try:
        rating = int(row["rating"])
    except ValueError as e:
        # 3.3.3 Chained exception
        raise ReviewException(
            f"Invalid rating value {row['rating']!r} for review_id="
            f"{row['review_id']!r} : must be a whole number."
        ) from e

    if not (1 <= rating <= 5):
        raise ReviewException(
            f"Rating {rating} is out of range for "
            f"review_id={row['review_id']!r} - must be between 1 and 5."
        )


# 3.1.1  Read CSV File
def read_reviews(filepath: str = CSV_FILE) -> list[dict]:
    """
    Read and display all customer reviews from *filepath*.
    Returns a list of validated review dictionaries.
    """
    print("SwiftShip Logistics - Customer Reviews")

    reviews: list[dict] = []

    try:
        with open(filepath, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                try:
                    validate_review(row)
                except ReviewException as e:
                    report_exception(e)
                    raise

                reviews.append(dict(row))
                rating_stars = "*" * int(row["rating"])
                print(
                    f"ID: {row['review_id']:<4} | "
                    f"Customer: {row['customer_name']:<20} | "
                    f"Rating: {rating_stars:<5} ({row['rating']}/5) | "
                    f"Comment: {row['comment']}"
                )

    except FileNotFoundError as e:
        # 3.3.1 Basic exception handling
        print(f"\nFile not found: {filepath!r}")
        report_exception(e)
        raise

    print(f"\nTotal reviews loaded: {len(reviews)}\n")
    return reviews


# 3.2.1  Add New Reviews
def append_reviews(new_records: list[dict], filepath: str = CSV_FILE) -> None:
    """
    Append *new_records* to *filepath* without overwriting existing data.
    """
    print("  Appending new reviews ...")

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Cannot append: file not found: {filepath!r}")

    try:
        with open(filepath, "a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)

            for record in new_records:
                try:
                    validate_review(record)
                except ReviewException as e:
                    report_exception(e)
                    raise

                writer.writerow(record)
                print(
                    f"Added -> ID: {record['review_id']} | "
                    f"{record['customer_name']} | "
                    f"Rating: {record['rating']} | "
                    f"{record['comment']}"
                )

    except (FileNotFoundError, ReviewException):
        raise
    except Exception as e:
        message = "Unexpected error while appending reviews."
        raise ReviewException(message) from e

    print()


# 3.2.2  Update Existing Review
def update_review(
    review_id: str,
    new_rating: str,
    new_comment: str,
    filepath: str = CSV_FILE,
) -> None:
    """
    Update the rating and comment of the review matching *review_id*.
    """
    print(f"  Updating review ID {review_id!r} ...")

    try:
        with open(filepath, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            rows = [dict(row) for row in reader]
    except FileNotFoundError as e:
        print(f"\nFile not found: {filepath!r}")
        report_exception(e)
        raise

    updated = False

    for row in rows:
        if row["review_id"] == str(review_id):
            row["rating"] = new_rating
            row["comment"] = new_comment

            try:
                validate_review(row)
            except ReviewException as e:
                report_exception(e)
                raise

            updated = True
            print(
                f"Updated -> ID: {row['review_id']} | "
                f"{row['customer_name']} | "
                f"Rating: {row['rating']} | "
                f"{row['comment']}"
            )
            break

    if not updated:
        raise ReviewException(
            f"Review ID {review_id!r} not found: no update made."
        )

    try:
        with open(filepath, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
            writer.writerows(rows)
    except Exception as e:
        raise ReviewException(
            "Failed to rewrite the CSV file after update."
        ) from e

    print()


# 3.3  Demonstrate exception scenarios
def demo_exception_scenarios() -> None:
    """Show FileNotFoundError, ValueError chaining, and range errors."""
    print("Exception Handling Demonstrations")

    # 1 FileNotFoundError
    print("\n[Demo 1] FileNotFoundError")
    try:
        read_reviews("nonexistent_file.csv")
    except FileNotFoundError as e:
        print(f"Caught and handled: {type(e).__name__}")

    # 2 ValueError -> ReviewException (chained)
    print("\n[Demo 2] Invalid rating type (ValueError -> ReviewException)")
    bad_rating_row = {
        "review_id": "99",
        "customer_name": "Test User",
        "rating": "excellent",
        "comment": "Great!",
    }
    try:
        validate_review(bad_rating_row)
    except ReviewException as e:
        report_exception(e)
        if e.__cause__:
            print(f"Caused by: {type(e.__cause__).__name__}: {e.__cause__}")

    # 3 Rating out of range
    print("\n[Demo 3] Rating out of range (ReviewException)")
    out_of_range_row = {
        "review_id": "100",
        "customer_name": "Another User",
        "rating": "7",
        "comment": "Too high!",
    }
    try:
        validate_review(out_of_range_row)
    except ReviewException as e:
        report_exception(e)

    # 4 Empty field
    print("\n[Demo 4] Missing field (ReviewException)")
    empty_field_row = {
        "review_id": "101",
        "customer_name": "",
        "rating": "4",
        "comment": "Nice.",
    }
    try:
        validate_review(empty_field_row)
    except ReviewException as e:
        report_exception(e)

    print()


# Entry point
def main() -> None:
    # 3.1 Read & validate
    try:
        read_reviews(CSV_FILE)
    except (FileNotFoundError, ReviewException) as e:
        print(f"Aborting read phase: {e}\n")
        return

    # 3.2.1 Append new reviews
    new_reviews = [
        {
            "review_id": "6",
            "customer_name": "Ayanda Khumalo",
            "rating": "4",
            "comment": "Good service",
        },
        {
            "review_id": "7",
            "customer_name": "Zanele Mthembu",
            "rating": "5",
            "comment": "Excellent delivery",
        },
    ]

    try:
        append_reviews(new_reviews, CSV_FILE)
    except (FileNotFoundError, ReviewException) as e:
        print(f"Aborting append phase: {e}\n")
        return

    # 3.2.2 Update review ID 4
    try:
        update_review(
            review_id="4",
            new_rating="3",
            new_comment="Improved but still slow",
            filepath=CSV_FILE,
        )
    except (FileNotFoundError, ReviewException) as e:
        print(f"Aborting update phase: {e}\n")
        return

    # Final state
    print("Final CSV State")

    try:
        read_reviews(CSV_FILE)
    except (FileNotFoundError, ReviewException) as e:
        print(f"Could not display final state: {e}\n")

    # 3.3 Exception demos
    demo_exception_scenarios()


if __name__ == "__main__":
    main()
