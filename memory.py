
def validate_memory_input(blocks, processes):
    """Validate memory blocks and process sizes."""
    if not blocks:
        raise ValueError("At least one memory block is required.")

    if not processes:
        raise ValueError("At least one process is required.")

    for size in blocks:
        if type(size) is not int or size <= 0:
            raise ValueError("Memory block sizes must be positive integers.")

    for size in processes:
        if type(size) is not int or size <= 0:
            raise ValueError("Process sizes must be positive integers.")


def fixed_partition_allocation(blocks, processes, algorithm="First Fit"):
    """
    Allocate processes to fixed memory partitions.
    Each partition can hold only one process.
    """

    validate_memory_input(blocks, processes)

    algorithm = algorithm.strip().lower()

    if algorithm not in ("first fit", "best fit", "worst fit"):
        raise ValueError("Invalid allocation algorithm.")

    available = [
        {"block_id": i + 1, "size": size, "allocated": False}
        for i, size in enumerate(blocks)
    ]

    allocations = []

    for i, process_size in enumerate(processes):
        candidates = [
            block for block in available
            if not block["allocated"] and block["size"] >= process_size
        ]

        if not candidates:
            allocations.append({
                "process_id": f"P{i + 1}",
                "process_size": process_size,
                "block_id": None,
                "block_size": None,
                "internal_fragmentation": 0,
                "status": "Not Allocated"
            })
            continue

        if algorithm == "first fit":
            selected = candidates[0]

        elif algorithm == "best fit":
            selected = min(candidates, key=lambda b: b["size"])

        else:
            selected = max(candidates, key=lambda b: b["size"])

        selected["allocated"] = True

        fragmentation = selected["size"] - process_size

        allocations.append({
            "process_id": f"P{i + 1}",
            "process_size": process_size,
            "block_id": selected["block_id"],
            "block_size": selected["size"],
            "internal_fragmentation": fragmentation,
            "status": "Allocated"
        })

    total_memory = sum(blocks)
    allocated_process_memory = sum(
        a["process_size"]
        for a in allocations
        if a["status"] == "Allocated"
    )

    internal_fragmentation = sum(
        a["internal_fragmentation"] for a in allocations
    )

    used_partition_memory = sum(
        a["block_size"] or 0
        for a in allocations
        if a["status"] == "Allocated"
    )

    free_blocks = [
        b for b in available if not b["allocated"]
    ]

    free_memory = sum(b["size"] for b in free_blocks)

    return {
        "algorithm": algorithm.title(),
        "allocations": allocations,
        "metrics": {
            "total_memory": total_memory,
            "allocated_process_memory": allocated_process_memory,
            "used_partition_memory": used_partition_memory,
            "free_memory": free_memory,
            "internal_fragmentation": internal_fragmentation,
            "external_fragmentation": None,
            "allocation_success": sum(
                1 for a in allocations if a["status"] == "Allocated"
            ),
            "allocation_failure": sum(
                1 for a in allocations if a["status"] == "Not Allocated"
            ),
            "utilization_percent": round(
                used_partition_memory / total_memory * 100, 2
            )
        }
    }


def first_fit(blocks, processes):
    """First Fit fixed-partition allocation."""
    return fixed_partition_allocation(blocks, processes, "First Fit")


def best_fit(blocks, processes):
    """Best Fit fixed-partition allocation."""
    return fixed_partition_allocation(blocks, processes, "Best Fit")


def worst_fit(blocks, processes):
    """Worst Fit fixed-partition allocation."""
    return fixed_partition_allocation(blocks, processes, "Worst Fit")


def variable_partition_allocation(total_memory, processes,
                                  algorithm="First Fit"):
    """
    Variable-partition allocation.
    Free partitions are split when a process is allocated.
    """

    if type(total_memory) is not int or total_memory <= 0:
        raise ValueError("Total memory must be a positive integer.")

    if not processes:
        raise ValueError("At least one process is required.")

    for size in processes:
        if type(size) is not int or size <= 0:
            raise ValueError("Process sizes must be positive integers.")

    algorithm = algorithm.strip().lower()

    if algorithm not in ("first fit", "best fit", "worst fit"):
        raise ValueError("Invalid allocation algorithm.")

    free_blocks = [total_memory]
    allocations = []

    for i, process_size in enumerate(processes):
        candidates = [
            (index, size)
            for index, size in enumerate(free_blocks)
            if size >= process_size
        ]

        if not candidates:
            allocations.append({
                "process_id": f"P{i + 1}",
                "process_size": process_size,
                "allocated": False,
                "status": "Not Allocated"
            })
            continue

        if algorithm == "first fit":
            index, selected_size = candidates[0]

        elif algorithm == "best fit":
            index, selected_size = min(
                candidates, key=lambda item: item[1]
            )

        else:
            index, selected_size = max(
                candidates, key=lambda item: item[1]
            )

        remaining_space = selected_size - process_size

        free_blocks.pop(index)

        if remaining_space > 0:
            free_blocks.insert(index, remaining_space)

        allocations.append({
            "process_id": f"P{i + 1}",
            "process_size": process_size,
            "allocated": True,
            "status": "Allocated"
        })

    total_free_memory = sum(free_blocks)
    largest_free_block = max(free_blocks, default=0)

    external_fragmentation = (
        total_free_memory - largest_free_block
    )

    allocated_memory = sum(
        a["process_size"]
        for a in allocations
        if a["allocated"]
    )

    return {
        "algorithm": algorithm.title(),
        "allocations": allocations,
        "free_blocks": free_blocks,
        "metrics": {
            "total_memory": total_memory,
            "allocated_memory": allocated_memory,
            "free_memory": total_free_memory,
            "largest_free_block": largest_free_block,
            "external_fragmentation": external_fragmentation,
            "internal_fragmentation": 0,
            "allocation_success": sum(
                1 for a in allocations if a["allocated"]
            ),
            "allocation_failure": sum(
                1 for a in allocations if not a["allocated"]
            ),
            "utilization_percent": round(
                allocated_memory / total_memory * 100, 2
            )
        }
    }
