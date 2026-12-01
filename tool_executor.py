from detect_anomalies import detect_anomaly
from tools import get_publisher_metrics
from root_cause import investigate_root_cause
from prioritize_alerts import prioritize_alert
import json


ALLOWED_PUBLISHERS = [
    "Publisher A",
    "Publisher B",
    "Publisher C"
]


TOOL_REGISTRY = {
    "detect_anomaly": detect_anomaly,
    "get_publisher_metrics": get_publisher_metrics,
    "investigate_root_cause": investigate_root_cause
}


def execute_tool(tool_name, tool_input):

    # Validate tool name
    if tool_name not in TOOL_REGISTRY:
        return {"error": "Unauthorized or unknown tool"}

    # Validate input structure
    if not isinstance(tool_input, dict):
        return {"error": "Invalid input format"}

    publisher = tool_input.get("publisher")

    # Validate publisher
    if publisher not in ALLOWED_PUBLISHERS:
        return {"error": "Invalid publisher"}

    # Select the approved function
    function = TOOL_REGISTRY[tool_name]

    try:
        result = function(publisher)

        # Add business priority to anomaly results
        if tool_name == "detect_anomaly":
            result["priority"] = prioritize_alert(result)

        return result

    except Exception:
        return {"error": "Tool execution failed"}


# Test the tool execution layer
if __name__ == "__main__":

    result = execute_tool(
        "investigate_root_cause",
        {"publisher": "Publisher A"}
    )

    print(json.dumps(result, indent=2))