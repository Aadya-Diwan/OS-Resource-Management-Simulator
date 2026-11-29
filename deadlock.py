
def validate_deadlock_input(available, allocation, maximum):
    """Validate resource vectors and process matrices."""
    if not isinstance(available, list) or not available:
        raise ValueError("Available resources must be a non-empty list.")

    if not isinstance(allocation, list) or not allocation:
        raise ValueError("Allocation matrix must not be empty.")

    if not isinstance(maximum, list) or len(maximum) != len(allocation):
        raise ValueError("Maximum matrix must match allocation matrix.")

    resource_count = len(available)

    for value in available:
        if type(value) is not int or value < 0:
            raise ValueError("Available resources must be non-negative integers.")

    for matrix in (allocation, maximum):
        for row in matrix:
            if not isinstance(row, list) or len(row) != resource_count:
                raise ValueError("All matrix rows must have the same resource count.")
            for value in row:
                if type(value) is not int or value < 0:
                    raise ValueError("Resource values must be non-negative integers.")

    for i in range(len(allocation)):
        for j in range(resource_count):
            if allocation[i][j] > maximum[i][j]:
                raise ValueError("Allocation cannot exceed maximum demand.")


def calculate_need(allocation, maximum):
    """Calculate remaining resource needs of each process."""
    return [
        [maximum[i][j] - allocation[i][j]
         for j in range(len(allocation[i]))]
        for i in range(len(allocation))
    ]


def bankers_algorithm(available, allocation, maximum):
    """Check whether the system is in a safe state."""
    validate_deadlock_input(available, allocation, maximum)

    need = calculate_need(allocation, maximum)
    work = available.copy()
    finished = [False] * len(allocation)
    safe_sequence = []

    while len(safe_sequence) < len(allocation):
        found = False

        for i in range(len(allocation)):
            if not finished[i] and all(
                need[i][j] <= work[j] for j in range(len(work))
            ):
                for j in range(len(work)):
                    work[j] += allocation[i][j]

                finished[i] = True
                safe_sequence.append(f"P{i}")
                found = True

        if not found:
            break

    return {
        "safe": all(finished),
        "safe_sequence": safe_sequence if all(finished) else [],
        "need": need,
        "status": "Safe State" if all(finished) else "Unsafe State"
    }


def request_resources(available, allocation, maximum, process_index, request):
    """Grant a resource request only if the resulting state remains safe."""
    validate_deadlock_input(available, allocation, maximum)

    process_count = len(allocation)
    resource_count = len(available)

    if type(process_index) is not int or not 0 <= process_index < process_count:
        raise ValueError("Invalid process index.")

    if not isinstance(request, list) or len(request) != resource_count:
        raise ValueError("Request must match the resource count.")

    if any(type(value) is not int or value < 0 for value in request):
        raise ValueError("Request values must be non-negative integers.")

    need = calculate_need(allocation, maximum)

    if any(request[j] > need[process_index][j] for j in range(resource_count)):
        return {"granted": False, "reason": "Request exceeds declared maximum need."}

    if any(request[j] > available[j] for j in range(resource_count)):
        return {"granted": False, "reason": "Resources are currently unavailable."}

    new_available = available.copy()
    new_allocation = [row.copy() for row in allocation]

    for j in range(resource_count):
        new_available[j] -= request[j]
        new_allocation[process_index][j] += request[j]

    safety = bankers_algorithm(new_available, new_allocation, maximum)

    if safety["safe"]:
        return {
            "granted": True,
            "reason": "Request granted. System remains safe.",
            "new_available": new_available,
            "new_allocation": new_allocation,
            "safe_sequence": safety["safe_sequence"]
        }

    return {
        "granted": False,
        "reason": "Request denied because it would make the system unsafe."
    }


def detect_deadlock(available, allocation, request):
    """Detect processes that cannot finish with the currently available resources."""
    if not isinstance(available, list) or not available:
        raise ValueError("Available resources must be a non-empty list.")

    if not isinstance(allocation, list) or not allocation:
        raise ValueError("Allocation matrix must not be empty.")

    if not isinstance(request, list) or len(request) != len(allocation):
        raise ValueError("Request matrix must match allocation matrix.")

    resource_count = len(available)

    for value in available:
        if type(value) is not int or value < 0:
            raise ValueError("Available resources must be non-negative integers.")

    for matrix in (allocation, request):
        for row in matrix:
            if not isinstance(row, list) or len(row) != resource_count:
                raise ValueError("Invalid resource matrix dimensions.")
            if any(type(value) is not int or value < 0 for value in row):
                raise ValueError("Resource values must be non-negative integers.")

    work = available.copy()
    finished = [all(value == 0 for value in row) for row in allocation]

    while True:
        found = False

        for i in range(len(allocation)):
            if not finished[i] and all(
                request[i][j] <= work[j] for j in range(resource_count)
            ):
                for j in range(resource_count):
                    work[j] += allocation[i][j]

                finished[i] = True
                found = True

        if not found:
            break

    deadlocked = [
        f"P{i}" for i in range(len(allocation)) if not finished[i]
    ]

    return {
        "deadlock_detected": len(deadlocked) > 0,
        "deadlocked_processes": deadlocked,
        "status": "Deadlock Detected" if deadlocked else "No Deadlock"
    }
