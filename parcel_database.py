"""SQLite parcel CRUD operations and logging for SwiftShip Logistics."""

import logging
import os
import sqlite3

# 2.1.2 Configure Logging
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "Question2")
LOG_FILE = os.path.join(DATA_DIR, "swiftship.log")
os.makedirs(DATA_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("swiftship")

# 2.1.1 Database connection
DB_PATH = os.path.join(DATA_DIR, "swiftship.db")


def initialize_database() -> None:
    """Create the parcels table and initial records when new."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parcels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tracking_id TEXT,
                customer_name TEXT,
                destination TEXT,
                weight REAL,
                status TEXT
            )
            """)
        conn.commit()
    finally:
        conn.close()


def get_db_connection() -> sqlite3.Connection | None:
    """Establish a connection to the SQLite database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        logging.info("Connected to database at %s", DB_PATH)
        return conn
    except sqlite3.Error as e:
        logging.error("Database connection failed: %s", e)
        return None


# 2.2.1 fetches parcels from parcels table
def fetch_all_parcels() -> None:
    """Select and display every record in the parcels table."""
    conn = get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM parcels")
        rows = cursor.fetchall()

        col_w = [12, 20, 18, 8, 12]
        header = (
            f"{'tracking_id':<{col_w[0]}} "
            f"{'customer_name':<{col_w[1]}} "
            f"{'destination':<{col_w[2]}} "
            f"{'weight':>{col_w[3]}} "
            f"{'status':<{col_w[4]}}"
        )
        divider = "-" * len(header)

        print(f"\n{'-' * 60}")
        print("  PARCELS TABLE")
        print(f"{'-' * 60}")
        print(header)
        print(divider)

        for row in rows:
            print(
                f"{row['tracking_id']:<{col_w[0]}} "
                f"{row['customer_name']:<{col_w[1]}} "
                f"{row['destination']:<{col_w[2]}} "
                f"{row['weight']:>{col_w[3]}.1f} "
                f"{row['status']:<{col_w[4]}}"
            )

        print(divider)
        print(f"{len(rows)} record(s) returned")

        logger.info(
            "Select successful - %s record(s) returned from parcels table",
            len(rows),
        )
    except sqlite3.Error as e:
        logger.error("Database query failed: %s", e)

    finally:
        conn.close()
        logger.info("Database connection closed")


# 2.2.2 Create - adds multiple parcels (executemany)
def insert_parcels() -> None:
    """Insert multiple records into the parcels table."""
    new_parcels = [
        ("TRK011", "Brian King", "Midrand", 2.5, "Pending"),
        ("TRK012", "Zanele Dube", "Soweto", 4.0, "Pending"),
    ]

    conn = get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT INTO parcels "
            "(tracking_id, customer_name, destination, weight, status) "
            "VALUES (?, ?, ?, ?, ?)",
            new_parcels,
        )
        conn.commit()

        tracking_ids = ", ".join(parcel[0] for parcel in new_parcels)
        logger.info(
            "INSERT successful - %s row(s) inserted (%s)",
            cursor.rowcount,
            tracking_ids,
        )
        print(f"Inserted: {[parcel[0] for parcel in new_parcels]}")

    except sqlite3.Error as e:
        logger.error("Insert failed: %s", e)

    finally:
        conn.close()
        logger.info("Connection closed")


# 2.2.3 Update (sets TRK003 status to delivered)
def update_parcel_status(tracking_id: str, new_status: str) -> None:
    """Update the status for a given ID."""
    conn = get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE parcels SET status = ? WHERE tracking_id = ?",
            (new_status, tracking_id),
        )
        conn.commit()

        if cursor.rowcount == 0:
            logger.error(
                "Update failed: No record found with ID '%s'",
                tracking_id,
            )
        else:
            logger.info(
                "Update successful: '%s' status to '%s' (%s row(s) affected)",
                tracking_id,
                new_status,
                cursor.rowcount,
            )
            print(f"Updated {tracking_id}: status = '{new_status}'")

    except sqlite3.Error as e:
        logger.error("Update failed: %s", e)

    finally:
        conn.close()
        logger.info("Connection closed")


# 2.2.4 delete record
def delete_parcel(tracking_id: str) -> None:
    """Delete the parcel matching the tracking ID."""
    conn = get_db_connection()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM parcels WHERE tracking_id = ?",
            (tracking_id,),
        )
        conn.commit()

        if cursor.rowcount == 0:
            logger.error(
                "DELETE failed - no record found with tracking_id='%s'",
                tracking_id,
            )
        else:
            logger.info(
                "DELETE successful - %s removed (%s row(s) affected)",
                tracking_id,
                cursor.rowcount,
            )
            print(f"  Deleted {tracking_id}")

    except sqlite3.Error as e:
        logger.error("DELETE failed: %s", e)

    finally:
        conn.close()
        logger.info("Connection closed after DELETE")


# main execution
def main() -> None:
    initialize_database()
    print("=== SwiftShip Logistics Database Operations Demo ===")

    print("\n>>> Fetch all parcels (initial state):")
    fetch_all_parcels()

    print("\n>>> Insert TRK011 and TRK012:")
    insert_parcels()

    print("\n>>> Update TRK003's status to 'Delivered':")
    update_parcel_status("TRK003", "Delivered")

    print("\n>>> Delete TRK004:")
    delete_parcel("TRK004")

    print("\n>>> Fetch all parcels (after CRUD operations):")
    fetch_all_parcels()

    print(f"\n>>> Log file written to: {os.path.abspath(LOG_FILE)}")


if __name__ == "__main__":
    main()
