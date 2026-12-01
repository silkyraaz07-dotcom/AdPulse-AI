import sqlite3
import statistics

def detect_anomaly(publisher):

    connection = sqlite3.connect(
        "file:adpulse.db?mode=ro", uri=True
    )

    cursor = connection.cursor()

    cursor.execute("""
        SELECT date, revenue
        FROM advertising_metrics
        WHERE publisher = ?
        ORDER BY date ASC
    """, (publisher,))

    records = cursor.fetchall()
    connection.close()

    if len(records) < 8:
        return {"error": "Insufficient historical data"}

    # Separate historical and current revenue
    historical_revenue = [row[1] for row in records[:-1]]

    current_date = records[-1][0]
    current_revenue = records[-1][1]

    # Calculate historical baseline
    mean = statistics.mean(historical_revenue)
    std_dev = statistics.stdev(historical_revenue)

    if std_dev == 0 or mean <= 0:
        return {"error": "Invalid historical baseline"}

    # Calculate anomaly score
    z_score = (current_revenue - mean) / std_dev

    revenue_loss = max(0, mean - current_revenue)
    decline = (revenue_loss / mean) * 100

    # Generate alert
    is_anomaly = z_score <= -3

    return {
        "publisher": publisher,
        "date": current_date,
        "expected_revenue": round(mean, 2),
        "actual_revenue": round(current_revenue, 2),
        "revenue_loss": round(revenue_loss, 2),
        "decline_percentage": round(decline, 2),
        "z_score": round(z_score, 2),
        "is_anomaly": is_anomaly
    }


# Test all three publishers
if __name__ == "__main__":

    publishers = ["Publisher A", "Publisher B", "Publisher C"]

    for publisher in publishers:

        result = detect_anomaly(publisher)

        print("\n--------------------------")

        for key, value in result.items():
            print(key, ":", value)

        if result.get("is_anomaly"):
            print("ALERT: Revenue anomaly detected!")
        elif "error" not in result:
            print("No revenue decline alert.")