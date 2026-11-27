
from modules.disk_scheduling import (
    fcfs,
    sstf,
    scan,
    c_scan,
    look,
    c_look
)

requests = [82, 170, 43, 140, 24, 16, 190]
head = 50
disk_size = 200
direction = "right"

print("\n========== FCFS ==========")
print(fcfs(requests, head, disk_size))

print("\n========== SSTF ==========")
print(sstf(requests, head, disk_size))

print("\n========== SCAN ==========")
print(scan(requests, head, disk_size, direction))

print("\n========== C-SCAN ==========")
print(c_scan(requests, head, disk_size, direction))

print("\n========== LOOK ==========")
print(look(requests, head, disk_size, direction))

print("\n========== C-LOOK ==========")
print(c_look(requests, head, disk_size, direction))
