import sqlite3

def get_publisher_metrics(publisher):

    connection = sqlite3.connect(
        "file:adpulse.db?mode=ro", uri=True
    )
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM advertising_metrics
        WHERE publisher = ?
        ORDER BY date DESC
        LIMIT 2
    """, (publisher,))

    records = cursor.fetchall()

    connection.close()

    return [dict(row) for row in records]


# Test our diagnostic tool
if __name__ == "__main__":

    results = get_publisher_metrics("Publisher A")

    for record in results:

        print("\nDate:", record["date"])
        print("Publisher:", record["publisher"])
        print("Revenue: $", record["revenue"])
        print("Floor price: $", record["floor_price"])
        print("Fill rate:", record["fill_rate"] * 100, "%")
        print("CPM: $", record["cpm"])
        print("DSP timeout rate:", record["timeout_rate"] * 100, "%")