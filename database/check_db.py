
from db import get_connection

def verify_database():

    with get_connection() as connection:

        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
            """
        ).fetchall()

        print("\nDATABASE TABLES")
        print("-" * 40)

        for table in tables:
            print(table["name"])

        print("\nPREVIOUSLY FUNDED INVOICES")
        print("-" * 40)

        invoices = connection.execute(
            "SELECT * FROM funded_invoices"
        ).fetchall()

        for invoice in invoices:
            print(dict(invoice))

        print("\nMOCK GST RECORDS")
        print("-" * 40)

        records = connection.execute(
            "SELECT * FROM gst_records"
        ).fetchall()

        for record in records:
            print(dict(record))

        print("\nDatabase verification completed!")
        print("\nREPAYMENT HISTORY TABLE STRUCTURE")
        print("----------------------------------------")

        columns = connection.execute(
            "PRAGMA table_info(repayment_history)"
        ).fetchall()

        for column in columns:
            print(dict(column))


if __name__ == "__main__":
    verify_database()
