from tools import get_publisher_metrics
from detect_anomalies import detect_anomaly
from prioritize_alerts import prioritize_alert


def percentage_change(current, previous):

    if previous == 0:
        return None

    return ((current - previous) / previous) * 100


def investigate_root_cause(publisher):

    records = get_publisher_metrics(publisher)

    if len(records) < 2:
        return {"error": "Insufficient data"}

    current = records[0]
    previous = records[1]

    changes = {}

    metrics = [
        "ad_requests",
        "bid_rate",
        "fill_rate",
        "cpm",
        "floor_price",
        "revenue"
    ]

    for metric in metrics:
        changes[metric] = percentage_change(
            current[metric],
            previous[metric]
        )

    timeout_change = (
        current["timeout_rate"]
        - previous["timeout_rate"]
    ) * 100

    causes = []
    symptoms = []

    # Investigate pricing
    if changes["floor_price"] is not None and changes["floor_price"] >= 20:
        causes.append({
            "cause": "Possible floor price issue",
            "evidence": f"Floor price increased by {changes['floor_price']:.1f}%",
            "action": "Review recent floor price configuration changes"
        })

    # Investigate DSP performance
    if timeout_change >= 10:
        causes.append({
            "cause": "Possible DSP latency issue",
            "evidence": f"Timeout rate increased by {timeout_change:.1f} percentage points",
            "action": "Investigate DSP latency and timeout logs"
        })

    # Investigate traffic
    if changes["ad_requests"] is not None and changes["ad_requests"] <= -15:
        causes.append({
            "cause": "Possible traffic decline",
            "evidence": f"Ad requests changed by {changes['ad_requests']:.1f}%",
            "action": "Review publisher traffic and integration health"
        })

    # Identify supporting symptoms
    for metric in ["bid_rate", "fill_rate", "cpm"]:

        threshold = -15 if metric == "cpm" else -20

        if changes[metric] is not None and changes[metric] <= threshold:
            symptoms.append(
                f"{metric} changed by {changes[metric]:.1f}%"
            )

    return {
        "publisher": publisher,
        "date": current["date"],
        "potential_causes": causes,
        "symptoms": symptoms,
        "metric_changes": changes
    }


# Test the investigation engine
if __name__ == "__main__":

    publishers = ["Publisher A", "Publisher B", "Publisher C"]

    for publisher in publishers:

        print("\n--------------------------")
        print("Publisher:", publisher)

        anomaly = detect_anomaly(publisher)
        priority = prioritize_alert(anomaly)

        print("Priority:", priority)

        if "error" in anomaly:
            print("Data unavailable:", anomaly["error"])
            continue

        if not anomaly["is_anomaly"]:
            print("No anomaly. Investigation skipped.")
            continue

        print("Revenue loss: $", anomaly["revenue_loss"])

        result = investigate_root_cause(publisher)

        if "error" in result:
            print(result["error"])
            continue

        if not result["potential_causes"]:
            print("Root cause unknown. Manual investigation needed.")

        for cause in result["potential_causes"]:
            print("\nPotential cause:", cause["cause"])
            print("Evidence:", cause["evidence"])
            print("Recommendation:", cause["action"])

        for symptom in result["symptoms"]:
            print("Supporting symptom:", symptom)