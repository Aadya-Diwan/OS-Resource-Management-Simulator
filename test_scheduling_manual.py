
from modules.scheduling import (
    fcfs,
    sjf_non_preemptive,
    srtf,
    round_robin,
    priority_scheduling
)

processes = [
    {"pid": "P1", "arrival": 0, "burst": 5, "priority": 2},
    {"pid": "P2", "arrival": 1, "burst": 3, "priority": 1},
    {"pid": "P3", "arrival": 2, "burst": 4, "priority": 3},
    {"pid": "P4", "arrival": 3, "burst": 2, "priority": 2}
]

print("\n========== FCFS ==========")
print(fcfs(processes))

print("\n========== SJF ==========")
print(sjf_non_preemptive(processes))

print("\n========== SRTF ==========")
print(srtf(processes))

print("\n========== ROUND ROBIN ==========")
print(round_robin(processes, quantum=2))

print("\n========== PRIORITY NON-PREEMPTIVE ==========")
print(priority_scheduling(processes, preemptive=False))

print("\n========== PRIORITY PREEMPTIVE ==========")
print(priority_scheduling(processes, preemptive=True))
