
from modules.deadlock import (
    bankers_algorithm,
    request_resources,
    detect_deadlock
)

available = [3, 3, 2]

allocation = [
    [0, 1, 0],
    [2, 0, 0],
    [3, 0, 2],
    [2, 1, 1],
    [0, 0, 2]
]

maximum = [
    [7, 5, 3],
    [3, 2, 2],
    [9, 0, 2],
    [2, 2, 2],
    [4, 3, 3]
]

print("\n========== BANKER'S ALGORITHM ==========")
print(bankers_algorithm(available, allocation, maximum))

print("\n========== RESOURCE REQUEST ==========")
print(request_resources(
    available, allocation, maximum,
    process_index=1,
    request=[1, 0, 2]
))

print("\n========== DEADLOCK DETECTION ==========")

detection_available = [0, 0]
detection_allocation = [
    [1, 0],
    [0, 1]
]
request = [
    [0, 1],
    [1, 0]
]

print(detect_deadlock(
    detection_available,
    detection_allocation,
    request
))
