from detect_anomalies import detect_anomaly


def prioritize_alert(result):

    # Check for data quality errors
    if "error" in result:
        return "Data unavailable"

    # Check if an anomaly exists
    if not result["is_anomaly"]:
        return "Normal"

    # Retrieve business impact
    revenue_loss = result["revenue_loss"]
    decline = result["decline_percentage"]

    # Assign priority
    if revenue_loss >= 10000:
        return "P0 - Critical"

    elif revenue_loss >= 5000 or decline >= 30:
        return "P1 - High"

    elif revenue_loss >= 1000:
        return "P2 - Medium"

    else:
        return "P3 - Low"


# Test all publishers
if __name__ == "__main__":

    publishers = ["Publisher A", "Publisher B", "Publisher C"]

    for publisher in publishers:

        result = detect_anomaly(publisher)

        priority = prioritize_alert(result)

        print("\n--------------------------")
        print("Publisher:", publisher)
        print("Priority:", priority)

        if "error" in result:
            print("Error:", result["error"])
            continue

        print("Revenue loss: $", result["revenue_loss"])
        print("Revenue decline:", result["decline_percentage"], "%")
        print("Z-score:", result["z_score"])