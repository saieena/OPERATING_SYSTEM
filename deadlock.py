import json
from typing import Dict, List

def load_deadlock_state(filepath: str) -> Dict:
    with open(filepath, "r") as f:
        data = json.load(f)
    required_keys = {"processes", "resources", "available", "max", "allocation"}
    if not required_keys.issubset(data.keys()):
        raise ValueError(f"JSON missing required keys: {required_keys - set(data.keys())}")
    return data

def run_bankers_algorithm(state: Dict) -> Dict:
    processes: List[str] = state["processes"]
    avail: List[int] = list(state["available"])
    max_mat: List[List[int]] = state["max"]
    alloc_mat: List[List[int]] = state["allocation"]

    num_p = len(processes)
    num_r = len(avail)

    if len(max_mat) != num_p or len(alloc_mat) != num_p:
        raise ValueError("Matrix row count does not match number of processes.")

    need = [[max_mat[i][j] - alloc_mat[i][j] for j in range(num_r)] for i in range(num_p)]
    for i in range(num_p):
        if any(need[i][j] < 0 for j in range(num_r)):
            raise ValueError(f"Allocation exceeds Max claim for process {processes[i]}")

    work = list(avail)
    finish = [False] * num_p
    safe_sequence = []
    steps = []

    while len(safe_sequence) < num_p:
        allocated_in_round = False
        for i in range(num_p):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(num_r)):
                steps.append(
                    f"{processes[i]} executes (Need {need[i]} <= Work {work}) -> "
                    f"New Work: {[work[j] + alloc_mat[i][j] for j in range(num_r)]}"
                )
                for j in range(num_r):
                    work[j] += alloc_mat[i][j]
                finish[i] = True
                safe_sequence.append(processes[i])
                allocated_in_round = True
        if not allocated_in_round:
            break

    is_safe = len(safe_sequence) == num_p
    deadlocked = [processes[i] for i in range(num_p) if not finish[i]]

    return {
        "is_safe": is_safe,
        "safe_sequence": safe_sequence,
        "deadlocked_processes": deadlocked,
        "need_matrix": need,
        "steps": steps
    }