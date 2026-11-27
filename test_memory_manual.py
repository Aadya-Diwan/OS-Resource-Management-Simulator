
from modules.memory import (
    first_fit,
    best_fit,
    worst_fit,
    variable_partition_allocation
)

blocks = [100, 500, 200, 300, 600]
processes = [212, 417, 112, 426]

print("\n========== FIRST FIT ==========")
print(first_fit(blocks, processes))

print("\n========== BEST FIT ==========")
print(best_fit(blocks, processes))

print("\n========== WORST FIT ==========")
print(worst_fit(blocks, processes))

print("\n========== VARIABLE PARTITION ==========")
print(variable_partition_allocation(
    1000, [200, 300, 100, 250], "First Fit"
))
