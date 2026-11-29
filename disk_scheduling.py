
# ==================================================
# DISK SCHEDULING MODULE
# ==================================================


# --------------------------------------------------
# INPUT VALIDATION
# --------------------------------------------------

def validate_disk_input(requests, head, disk_size, direction="right"):
    """Validate disk scheduling inputs."""

    if not isinstance(requests, list):
        raise ValueError("Requests must be provided as a list.")

    if not requests:
        raise ValueError("At least one disk request is required.")

    if type(disk_size) is not int or disk_size <= 0:
        raise ValueError("Disk size must be a positive integer.")

    if type(head) is not int or not 0 <= head < disk_size:
        raise ValueError(
            "Initial head position is outside the disk range."
        )

    for request in requests:
        if type(request) is not int or not 0 <= request < disk_size:
            raise ValueError(
                "Every request must be within the disk range."
            )

    if not isinstance(direction, str):
        raise ValueError("Direction must be 'left' or 'right'.")

    if direction.lower() not in ("left", "right"):
        raise ValueError(
            "Direction must be 'left' or 'right'."
        )


# --------------------------------------------------
# HEAD MOVEMENT CALCULATION
# --------------------------------------------------

def calculate_movement(path):
    """Calculate total head movement from a sequence of positions."""

    return sum(
        abs(path[i] - path[i - 1])
        for i in range(1, len(path))
    )


# --------------------------------------------------
# STANDARD RESULT GENERATION
# --------------------------------------------------

def build_disk_result(algorithm, head, seek_sequence, head_path):
    """Prepare a standard result for every disk scheduling algorithm."""

    return {
        "algorithm": algorithm,
        "initial_head": head,
        "seek_sequence": seek_sequence,
        "head_path": head_path,
        "total_head_movement": calculate_movement(head_path),
        "seek_operations": len(seek_sequence),
    }


# --------------------------------------------------
# 1. FIRST COME FIRST SERVE (FCFS)
# --------------------------------------------------

def fcfs(requests, head, disk_size):
    """First Come First Serve disk scheduling."""

    validate_disk_input(requests, head, disk_size)

    seek_sequence = requests.copy()

    head_path = [head] + seek_sequence

    return build_disk_result(
        "FCFS",
        head,
        seek_sequence,
        head_path,
    )


# --------------------------------------------------
# 2. SHORTEST SEEK TIME FIRST (SSTF)
# --------------------------------------------------

def sstf(requests, head, disk_size):
    """Shortest Seek Time First disk scheduling."""

    validate_disk_input(requests, head, disk_size)

    pending = requests.copy()
    seek_sequence = []
    current = head

    while pending:

        next_request = min(
            pending,
            key=lambda request: abs(request - current),
        )

        seek_sequence.append(next_request)

        pending.remove(next_request)

        current = next_request

    head_path = [head] + seek_sequence

    return build_disk_result(
        "SSTF",
        head,
        seek_sequence,
        head_path,
    )


# --------------------------------------------------
# 3. SCAN (ELEVATOR ALGORITHM)
# --------------------------------------------------

def scan(requests, head, disk_size, direction="right"):
    """SCAN disk scheduling."""

    validate_disk_input(
        requests,
        head,
        disk_size,
        direction,
    )

    left = sorted(
        [request for request in requests if request < head]
    )

    right = sorted(
        [request for request in requests if request >= head]
    )

    seek_sequence = []
    head_path = [head]

    last_cylinder = disk_size - 1

    if direction.lower() == "right":

        # Service requests to the right.
        seek_sequence.extend(right)
        head_path.extend(right)

        # Move to the last cylinder.
        head_path.append(last_cylinder)

        # Reverse direction and service left requests.
        seek_sequence.extend(reversed(left))
        head_path.extend(reversed(left))

    else:

        # Service requests to the left.
        seek_sequence.extend(reversed(left))
        head_path.extend(reversed(left))

        # Move to the first cylinder.
        head_path.append(0)

        # Reverse direction and service right requests.
        seek_sequence.extend(right)
        head_path.extend(right)

    return build_disk_result(
        "SCAN",
        head,
        seek_sequence,
        head_path,
    )


# --------------------------------------------------
# 4. CIRCULAR SCAN (C-SCAN)
# --------------------------------------------------

def c_scan(requests, head, disk_size, direction="right"):
    """Circular SCAN disk scheduling."""

    validate_disk_input(
        requests,
        head,
        disk_size,
        direction,
    )

    left = sorted(
        [request for request in requests if request < head]
    )

    right = sorted(
        [request for request in requests if request >= head]
    )

    seek_sequence = []
    head_path = [head]

    last_cylinder = disk_size - 1

    if direction.lower() == "right":

        # Service requests moving right.
        seek_sequence.extend(right)
        head_path.extend(right)

        # Move to the last cylinder.
        head_path.append(last_cylinder)

        # Circular jump to cylinder zero.
        if left:
            head_path.append(0)

            # Service remaining requests moving right.
            seek_sequence.extend(left)
            head_path.extend(left)

    else:

        # Service requests moving left.
        seek_sequence.extend(reversed(left))
        head_path.extend(reversed(left))

        # Move to the first cylinder.
        head_path.append(0)

        # Circular jump to the last cylinder.
        if right:
            head_path.append(last_cylinder)

            # Service remaining requests moving left.
            seek_sequence.extend(reversed(right))
            head_path.extend(reversed(right))

    return build_disk_result(
        "C-SCAN",
        head,
        seek_sequence,
        head_path,
    )


# --------------------------------------------------
# 5. LOOK
# --------------------------------------------------

def look(requests, head, disk_size, direction="right"):
    """LOOK disk scheduling."""

    validate_disk_input(
        requests,
        head,
        disk_size,
        direction,
    )

    left = sorted(
        [request for request in requests if request < head]
    )

    right = sorted(
        [request for request in requests if request >= head]
    )

    if direction.lower() == "right":

        seek_sequence = right + list(reversed(left))

    else:

        seek_sequence = list(reversed(left)) + right

    head_path = [head] + seek_sequence

    return build_disk_result(
        "LOOK",
        head,
        seek_sequence,
        head_path,
    )


# --------------------------------------------------
# 6. CIRCULAR LOOK (C-LOOK)
# --------------------------------------------------

def c_look(requests, head, disk_size, direction="right"):
    """Circular LOOK disk scheduling."""

    validate_disk_input(
        requests,
        head,
        disk_size,
        direction,
    )

    left = sorted(
        [request for request in requests if request < head]
    )

    right = sorted(
        [request for request in requests if request >= head]
    )

    if direction.lower() == "right":

        # Service right requests, then circularly jump to
        # the lowest pending request.
        seek_sequence = right + left

    else:

        # Service left requests, then circularly jump to
        # the highest pending request.
        seek_sequence = (
            list(reversed(left))
            + list(reversed(right))
        )

    head_path = [head] + seek_sequence

    return build_disk_result(
        "C-LOOK",
        head,
        seek_sequence,
        head_path,
    )
