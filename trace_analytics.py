import json
import math
import statistics

from pathlib import Path
from collections import defaultdict


LOG_FILE = Path(__file__).with_name(
    "agent_traces.jsonl"
)


# 1. Load telemetry
def load_events():

    events = []

    with open(LOG_FILE, "r") as file:

        for line in file:

            if line.strip():
                events.append(json.loads(line))

    return events


# 2. Group events by investigation
def group_traces(events):

    traces = defaultdict(list)

    for event in events:
        traces[event["trace_id"]].append(event)

    return traces


# 3. Calculate percentile
def percentile(values, p):

    if not values:
        return 0

    values = sorted(values)

    index = math.ceil(
        (p / 100) * len(values)
    ) - 1

    return values[max(0, index)]


# 4. Calculate observability metrics
def calculate_metrics(traces):

    total_runs = 0
    successful_runs = 0

    durations = []
    tokens = []
    llm_latencies = []
    tool_latencies = []

    total_tools = 0
    failed_tools = 0

    for trace_id, events in traces.items():

        # Exclude simulated tracer tests
        if not any(
            e["event"] == "llm_started"
            for e in events
        ):
            continue

        total_runs += 1

        for event in events:

            event_type = event["event"]

            if event_type == "trace_completed":

                durations.append(
                    event["duration_seconds"]
                )

                if event["status"] == "success":
                    successful_runs += 1

            elif event_type == "token_summary":

                tokens.append(
                    event["total_tokens"]
                )

            elif event_type == "llm_completed":

                llm_latencies.append(
                    event["duration_seconds"]
                )

            elif event_type == "tool_completed":

                total_tools += 1

                tool_latencies.append(
                    event["duration_seconds"]
                )

                if event["status"] == "error":
                    failed_tools += 1

    return {

        "total_investigations": total_runs,

        "completion_rate_pct": round(
            successful_runs / max(total_runs, 1)
            * 100, 2
        ),

        "p50_latency_seconds": percentile(
            durations, 50
        ),

        "p95_latency_seconds": percentile(
            durations, 95
        ),

        "average_tokens": round(
            statistics.mean(tokens), 2
        ) if tokens else 0,

        "total_tool_calls": total_tools,

        "tool_failure_rate_pct": round(
            failed_tools / max(total_tools, 1)
            * 100, 2
        ),

        "average_llm_latency_seconds": round(
            statistics.mean(llm_latencies), 4
        ) if llm_latencies else 0,

        "average_tool_latency_seconds": round(
            statistics.mean(tool_latencies), 4
        ) if tool_latencies else 0
    }


# 5. Run analytics
if __name__ == "__main__":

    events = load_events()

    traces = group_traces(events)

    metrics = calculate_metrics(traces)

    print("\n--- AdPulse AI Observability ---\n")

    print(json.dumps(metrics, indent=2))