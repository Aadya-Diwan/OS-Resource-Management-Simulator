
def validate_processes(processes):
    """Validate process input."""
    if not processes:
        raise ValueError("At least one process is required.")

    required = {"pid", "arrival", "burst"}
    pids = set()

    for process in processes:
        if not required.issubset(process):
            raise ValueError("Each process needs pid, arrival and burst.")

        if not isinstance(process["pid"], str) or not process["pid"].strip():
            raise ValueError("Process ID must be a non-empty string.")

        if process["pid"] in pids:
            raise ValueError("Process IDs must be unique.")

        pids.add(process["pid"])

        if type(process["arrival"]) is not int or process["arrival"] < 0:
            raise ValueError("Arrival time must be a non-negative integer.")

        if type(process["burst"]) is not int or process["burst"] <= 0:
            raise ValueError("Burst time must be a positive integer.")


def calculate_metrics(results):
    """Calculate CPU scheduling performance metrics."""
    count = len(results)
    total_time = max(p["completion"] for p in results)

    return {
        "average_waiting_time": round(
            sum(p["waiting"] for p in results) / count, 2
        ),
        "average_turnaround_time": round(
            sum(p["turnaround"] for p in results) / count, 2
        ),
        "average_response_time": round(
            sum(p["response"] for p in results) / count, 2
        ),
        "throughput": round(count / total_time, 2) if total_time else 0,
        "total_execution_time": total_time
    }


def build_result(algorithm, results, gantt):
    """Build a consistent result structure."""
    results.sort(key=lambda p: p["pid"])

    return {
        "algorithm": algorithm,
        "processes": results,
        "gantt": gantt,
        "averages": calculate_metrics(results)
    }


def run_non_preemptive(processes, algorithm):
    """Common simulation for FCFS and non-preemptive SJF."""
    validate_processes(processes)

    remaining = [
        {**p, "original_order": i}
        for i, p in enumerate(processes)
    ]

    current_time = 0
    results = []
    gantt = []

    while remaining:
        ready = [
            p for p in remaining
            if p["arrival"] <= current_time
        ]

        if not ready:
            next_arrival = min(p["arrival"] for p in remaining)
            gantt.append({
                "pid": "IDLE",
                "start": current_time,
                "end": next_arrival
            })
            current_time = next_arrival
            continue

        if algorithm == "FCFS":
            selected = min(
                ready,
                key=lambda p: (p["arrival"], p["original_order"])
            )

        elif algorithm == "SJF":
            selected = min(
                ready,
                key=lambda p: (
                    p["burst"], p["arrival"], p["original_order"]
                )
            )
        else:
            raise ValueError("Unsupported scheduling algorithm.")

        start = current_time
        completion = start + selected["burst"]

        turnaround = completion - selected["arrival"]
        waiting = turnaround - selected["burst"]

        results.append({
            "pid": selected["pid"],
            "arrival": selected["arrival"],
            "burst": selected["burst"],
            "start": start,
            "completion": completion,
            "turnaround": turnaround,
            "waiting": waiting,
            "response": start - selected["arrival"]
        })

        gantt.append({
            "pid": selected["pid"],
            "start": start,
            "end": completion
        })

        current_time = completion
        remaining.remove(selected)

    return build_result(algorithm, results, gantt)


def fcfs(processes):
    """First Come First Serve scheduling."""
    return run_non_preemptive(processes, "FCFS")


def sjf_non_preemptive(processes):
    """Shortest Job First non-preemptive scheduling."""
    return run_non_preemptive(processes, "SJF")


def srtf(processes):
    """Shortest Remaining Time First preemptive scheduling."""
    validate_processes(processes)

    remaining = [
        {
            **p,
            "remaining": p["burst"],
            "original_order": i,
            "first_start": None
        }
        for i, p in enumerate(processes)
    ]

    current_time = 0
    completed = 0
    results = []
    gantt = []

    while completed < len(remaining):
        ready = [
            p for p in remaining
            if p["arrival"] <= current_time and p["remaining"] > 0
        ]

        if not ready:
            if gantt and gantt[-1]["pid"] == "IDLE":
                gantt[-1]["end"] += 1
            else:
                gantt.append({
                    "pid": "IDLE",
                    "start": current_time,
                    "end": current_time + 1
                })

            current_time += 1
            continue

        selected = min(
            ready,
            key=lambda p: (
                p["remaining"],
                p["arrival"],
                p["original_order"]
            )
        )

        if selected["first_start"] is None:
            selected["first_start"] = current_time

        if gantt and gantt[-1]["pid"] == selected["pid"]:
            gantt[-1]["end"] += 1
        else:
            gantt.append({
                "pid": selected["pid"],
                "start": current_time,
                "end": current_time + 1
            })

        selected["remaining"] -= 1
        current_time += 1

        if selected["remaining"] == 0:
            completion = current_time
            turnaround = completion - selected["arrival"]

            results.append({
                "pid": selected["pid"],
                "arrival": selected["arrival"],
                "burst": selected["burst"],
                "start": selected["first_start"],
                "completion": completion,
                "turnaround": turnaround,
                "waiting": turnaround - selected["burst"],
                "response": selected["first_start"] - selected["arrival"]
            })

            completed += 1

    return build_result("SRTF", results, gantt)


def round_robin(processes, quantum):
    """Round Robin preemptive scheduling."""
    validate_processes(processes)

    if type(quantum) is not int or quantum <= 0:
        raise ValueError("Time quantum must be a positive integer.")

    from collections import deque

    ordered = sorted(
        enumerate(processes),
        key=lambda item: (item[1]["arrival"], item[0])
    )

    remaining = {p["pid"]: p["burst"] for p in processes}
    first_start = {}
    completion = {}

    ready_queue = deque()
    gantt = []
    current_time = 0
    index = 0

    while len(completion) < len(processes):

        while index < len(ordered) and ordered[index][1]["arrival"] <= current_time:
            ready_queue.append(ordered[index][1])
            index += 1

        if not ready_queue:
            if index < len(ordered):
                next_time = ordered[index][1]["arrival"]
                gantt.append({
                    "pid": "IDLE",
                    "start": current_time,
                    "end": next_time
                })
                current_time = next_time
                continue

        selected = ready_queue.popleft()
        pid = selected["pid"]

        if pid not in first_start:
            first_start[pid] = current_time

        execution = min(quantum, remaining[pid])

        gantt.append({
            "pid": pid,
            "start": current_time,
            "end": current_time + execution
        })

        current_time += execution
        remaining[pid] -= execution

        while index < len(ordered) and ordered[index][1]["arrival"] <= current_time:
            ready_queue.append(ordered[index][1])
            index += 1

        if remaining[pid] > 0:
            ready_queue.append(selected)
        else:
            completion[pid] = current_time

    results = []

    for p in processes:
        turnaround = completion[p["pid"]] - p["arrival"]

        results.append({
            **p,
            "start": first_start[p["pid"]],
            "completion": completion[p["pid"]],
            "turnaround": turnaround,
            "waiting": turnaround - p["burst"],
            "response": first_start[p["pid"]] - p["arrival"]
        })

    return build_result("Round Robin", results, gantt)


def priority_scheduling(processes, preemptive=False):
    """
    Priority scheduling.
    Lower priority number means higher priority.
    """
    validate_processes(processes)

    for p in processes:
        if "priority" not in p:
            raise ValueError("Every process must have a priority.")

        if type(p["priority"]) is not int:
            raise ValueError("Priority must be an integer.")

    if not preemptive:
        remaining = [
            {**p, "original_order": i}
            for i, p in enumerate(processes)
        ]

        current_time = 0
        results = []
        gantt = []

        while remaining:
            ready = [
                p for p in remaining
                if p["arrival"] <= current_time
            ]

            if not ready:
                next_time = min(p["arrival"] for p in remaining)
                gantt.append({
                    "pid": "IDLE",
                    "start": current_time,
                    "end": next_time
                })
                current_time = next_time
                continue

            selected = min(
                ready,
                key=lambda p: (
                    p["priority"],
                    p["arrival"],
                    p["original_order"]
                )
            )

            start = current_time
            completion = start + selected["burst"]
            turnaround = completion - selected["arrival"]

            results.append({
                **{
                    k: selected[k]
                    for k in ("pid", "arrival", "burst", "priority")
                },
                "start": start,
                "completion": completion,
                "turnaround": turnaround,
                "waiting": turnaround - selected["burst"],
                "response": start - selected["arrival"]
            })

            gantt.append({
                "pid": selected["pid"],
                "start": start,
                "end": completion
            })

            current_time = completion
            remaining.remove(selected)

        return build_result("Priority Non-Preemptive", results, gantt)

    remaining = [
        {
            **p,
            "remaining": p["burst"],
            "original_order": i,
            "first_start": None
        }
        for i, p in enumerate(processes)
    ]

    current_time = 0
    completed = 0
    results = []
    gantt = []

    while completed < len(remaining):
        ready = [
            p for p in remaining
            if p["arrival"] <= current_time and p["remaining"] > 0
        ]

        if not ready:
            if gantt and gantt[-1]["pid"] == "IDLE":
                gantt[-1]["end"] += 1
            else:
                gantt.append({
                    "pid": "IDLE",
                    "start": current_time,
                    "end": current_time + 1
                })

            current_time += 1
            continue

        selected = min(
            ready,
            key=lambda p: (
                p["priority"],
                p["arrival"],
                p["original_order"]
            )
        )

        if selected["first_start"] is None:
            selected["first_start"] = current_time

        if gantt and gantt[-1]["pid"] == selected["pid"]:
            gantt[-1]["end"] += 1
        else:
            gantt.append({
                "pid": selected["pid"],
                "start": current_time,
                "end": current_time + 1
            })

        selected["remaining"] -= 1
        current_time += 1

        if selected["remaining"] == 0:
            turnaround = current_time - selected["arrival"]

            results.append({
                **{
                    k: selected[k]
                    for k in ("pid", "arrival", "burst", "priority")
                },
                "start": selected["first_start"],
                "completion": current_time,
                "turnaround": turnaround,
                "waiting": turnaround - selected["burst"],
                "response": selected["first_start"] - selected["arrival"]
            })

            completed += 1

    return build_result("Priority Preemptive", results, gantt)
