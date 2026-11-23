"""MealDB API access and local category CRUD simulations."""

import logging
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from datetime import datetime

# Logging Configuration

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "Question4")
LOG_FILE = os.path.join(DATA_DIR, "swiftship_meals.log")
LOCAL_STORE_FILE = os.path.join(DATA_DIR, "local_meal_store.json")
os.makedirs(DATA_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger("swiftship.meals")

# Constants
API_URL = "https://www.themealdb.com/api/json/v1/1/categories.php"

# Local in-memory store that mirrors what the API returns
local_store: list[dict] = []


# Safe text output (prevents Unicode crash)
def safe_text(text: str) -> str:
    return text.encode("ascii", "replace").decode()


# 4.1.1  Fetch Data from API
def fetch_categories() -> list[dict]:
    """
    Send a GET request to MealDB and return meal categories.
    """
    logger.info("Sending GET request to %s", API_URL)

    try:
        with urlopen(API_URL, timeout=10) as response:
            logger.debug("Response received | status_code=%d", response.status)
            if response.status != 200:
                logger.warning(
                    "Unexpected status code %d from %s",
                    response.status,
                    API_URL,
                )
                print(
                    f"\nWarning! Unexpected status code: "
                    f"{response.status}\n"
                )
                return []

            logger.info("Status 200 OK — parsing JSON payload")
            data = json.loads(response.read().decode("utf-8"))
            categories: list[dict] = data.get("categories", [])
            logger.info("Fetched %d categories from API", len(categories))
            return categories

    except HTTPError as e:
        if e.code == 404:
            logger.error("Status 404 — resource not found at %s", API_URL)
            print("\nError: 404 Not Found\n")
        elif e.code == 500:
            logger.error("Status 500 — internal server error from MealDB")
            print("\nError: 500 Server Error\n")
        else:
            logger.warning(
                "Unexpected status code %d from %s", e.code, API_URL
            )
            print(f"\nWarning! Unexpected status code: {e.code}\n")
        return []

    except (URLError, ConnectionError):
        logger.warning(
            "Network error — could not reach %s. Using mock data.", API_URL
        )
        print("\nWARNING! Connection Error\n")
        return []

    except TimeoutError:
        logger.error("Request timed out after 10 s — %s", API_URL)
        print("\nError! Timeout\n")
        return []

    except OSError as e:
        logger.exception("Unexpected request error")
        print(f"\nError! Request Error: {e}\n")
        return []


# 4.1.2  Simulated POST — Add a New Category
def display_categories(categories: list[dict], max_desc: int = 80) -> None:
    """Pretty-print category name + description."""
    print("\n" + "=" * 40)
    print(f"  MealDB Categories  ({len(categories[:3])} shown)")
    print("=" * 40)

    for cat in categories[:3]:
        name = cat.get("strCategory", "Unknown")
        desc = cat.get("strCategoryDescription", "No description")

        if len(desc) > max_desc:
            desc = desc[:max_desc].rstrip() + "..."

        desc = safe_text(desc)

        print(f"\n   {name}")
        print(f"    {desc}")
    print()


def add_category(name: str, description: str) -> None:
    """
    Simulate a POST request by adding a record to the local store.
    """
    logger.info("POST (simulated) → adding category '%s'", name)

    if any(c["strCategory"].lower() == name.lower() for c in local_store):
        msg = f"Category '{name}' already exists — skipping add."
        logger.warning(msg)
        print(msg)
        return

    new_entry = {
        "idCategory": str(len(local_store) + 1),
        "strCategory": name,
        "strCategoryDescription": description,
        "source": "local",
        "createdAt": datetime.now().isoformat(timespec="seconds"),
    }

    local_store.append(new_entry)
    logger.info("Category '%s' added", name)
    print(f"POST success — category '{name}' added.\n")


# 4.1.3  Simulated PUT — Update an Existing Category
def update_category(name: str, new_description: str) -> None:
    """
    Simulate a PUT request by modifying a record in the local store.
    """
    logger.info("PUT (simulated) → updating category '%s'", name)

    for entry in local_store:
        if entry["strCategory"].lower() == name.lower():
            entry["strCategoryDescription"] = new_description
            entry["updatedAt"] = datetime.now().isoformat(timespec="seconds")

            print(f"PUT success — '{name}' description updated.\n")
            return

    msg = f"Category '{name}' not found in local store — cannot update."
    logger.warning(msg)
    print(f"WARNING: {msg}\n")


# 4.1.4  Simulated DELETE — Remove a Category
def delete_category(name: str) -> None:
    """
    Simulate a DELETE request by removing a record from the local store.
    """
    logger.info("DELETE (simulated) → removing category '%s'", name)

    before = len(local_store)

    local_store[:] = [
        c for c in local_store if c["strCategory"].lower() != name.lower()
    ]

    if len(local_store) < before:
        logger.info("Category '%s' removed", name)
        print(f"DELETE success — '{name}' removed.\n")
    else:
        msg = f"Category '{name}' not found — nothing to delete."
        logger.warning(msg)
        print(f"{msg}\n")


# Display local store
def display_local_store(title: str = "Local Store") -> None:
    """Print all records currently in the local in-memory store."""
    print(f"\n{'-' * 40}")
    print(f"  {title}  ({len(local_store)} record(s))")
    print(f"{'-' * 40}")

    if not local_store:
        print("  (empty)\n")
        return

    limit = 5

    for entry in local_store[:limit]:
        desc = entry["strCategoryDescription"]

        if len(desc) > 60:
            desc = desc[:60] + "..."

        desc = safe_text(desc)

        print(
            f"\n  ID   : {entry['idCategory']}\n"
            f"  Name : {entry['strCategory']}\n"
            f"  Desc : {desc}"
        )

    if len(local_store) > limit:
        print(f"\n  ...and {len(local_store) - limit} more records")

    print()


# Save local store to JSON
def save_local_store(filepath: str = LOCAL_STORE_FILE) -> None:
    """Persist the local store to a JSON file."""
    try:
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(local_store, fh, indent=2, ensure_ascii=False)

        logger.info(
            "Local store saved -> %s (%d records)", filepath, len(local_store)
        )
        print(f"Local store saved to '{filepath}'\n")

    except OSError as e:
        logger.error("Failed to save local store: %s", e)
        print(f"Could not save store: {e}\n")


# Main
def main() -> None:
    logger.info("=" * 30)
    logger.info("SwiftShip Meals System — starting")
    logger.info("=" * 30)

    print("\nFetching meal categories from MealDB API …")
    api_categories = fetch_categories()

    if api_categories:
        display_categories(api_categories)

        local_store.extend(
            {
                "idCategory": c.get("idCategory", "?"),
                "strCategory": c.get("strCategory", ""),
                "strCategoryDescription": c.get("strCategoryDescription", ""),
                "source": "api",
                "createdAt": datetime.now().isoformat(timespec="seconds"),
            }
            for c in api_categories
        )

    print("\nSimulated POST — adding 'Driver Meals' category …")
    add_category(
        name="Driver Meals",
        description="Meals for drivers — high energy and easy to eat.",
    )

    print("\nSimulated PUT — updating 'Seafood' category …")
    update_category(
        name="Seafood",
        new_description="Fresh seafood dishes ideal for coastal delivery.",
    )

    print("\nSimulated DELETE — removing 'Common' and 'Miscellaneous' …")
    delete_category("Common")
    delete_category("Miscellaneous")

    display_local_store("After DELETE - local store")

    save_local_store()

    logger.info("SwiftShip Meals System — completed successfully")
    print(f"Log written to '{LOG_FILE}'\n")


if __name__ == "__main__":
    main()
