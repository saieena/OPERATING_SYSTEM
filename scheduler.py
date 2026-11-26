import csv
from collections import deque
from dataclasses import dataclass
from typing import List, Dict

@dataclass
class Process:
    pid: str
    arrival_time: int
    burst_time: int
    priority: int
    remaining_time: int = 0
    completion_time: int = 0
    turnaround_time: int = 0
    waiting_time: int = 0

    def __post_init__(self):
        if self.arrival_time < 0 or self.burst_time <= 0:
            raise ValueError(f"Invalid timing values for process {self.pid}")
        self.remaining_time = self.burst_time

def load_processes(filepath: str) -> List[Process]:
    processes = []
    with open(filepath, mode="r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            processes.append(Process(
                pid=row["pid"].strip(),
                arrival_time=int(row["arrival_time"]),
                burst_time=int(row["burst_time"]),
                priority=int(row["priority"])
            ))
    if not processes:
        raise ValueError("Process input file is empty.")
    return processes

def _clone_processes(processes: List[Process]) -> List[Process]:
    return [Process(p.pid, p.arrival_time, p.burst_time, p.priority) for p in processes]

def _calculate_metrics(procs: List[Process], total_time: int, idle_time: int) -> Dict:
    n = len(procs)
    avg_wt = sum(p.waiting_time for p in procs) / n
    avg_tat = sum(p.turnaround_time for p in procs) / n
    cpu_util = ((total_time - idle_time) / total_time) * 100 if total_time > 0 else 0.0
    throughput = n / total_time if total_time > 0 else 0.0
    return {
        "processes": procs,
        "avg_waiting_time": round(avg_wt, 2),
        "avg_turnaround_time": round(avg_tat, 2),
        "cpu_utilization": round(cpu_util, 2),
        "throughput": round(throughput, 4)
    }

def run_fcfs(processes: List[Process]) -> Dict:
    procs = sorted(_clone_processes(processes), key=lambda x: x.arrival_time)
    current_time = 0
    idle_time = 0
    for p in procs:
        if current_time < p.arrival_time:
            idle_time += p.arrival_time - current_time
            current_time = p.arrival_time
        current_time += p.burst_time
        p.completion_time = current_time
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
    return _calculate_metrics(procs, current_time, idle_time)

def run_sjf_non_preemptive(processes: List[Process]) -> Dict:
    procs = _clone_processes(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    idle_time = 0
    visited = [False] * n

    while completed < n:
        idx = -1
        min_burst = float("inf")
        for i in range(n):
            if not visited[i] and procs[i].arrival_time <= current_time:
                if procs[i].burst_time < min_burst:
                    min_burst = procs[i].burst_time
                    idx = i
        if idx == -1:
            current_time += 1
            idle_time += 1
        else:
            visited[idx] = True
            current_time += procs[idx].burst_time
            procs[idx].completion_time = current_time
            procs[idx].turnaround_time = procs[idx].completion_time - procs[idx].arrival_time
            procs[idx].waiting_time = procs[idx].turnaround_time - procs[idx].burst_time
            completed += 1
    return _calculate_metrics(procs, current_time, idle_time)

def run_priority_non_preemptive(processes: List[Process]) -> Dict:
    # Lower priority number = higher priority
    procs = _clone_processes(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    idle_time = 0
    visited = [False] * n

    while completed < n:
        idx = -1
        highest_prio = float("inf")
        for i in range(n):
            if not visited[i] and procs[i].arrival_time <= current_time:
                if procs[i].priority < highest_prio:
                    highest_prio = procs[i].priority
                    idx = i
        if idx == -1:
            current_time += 1
            idle_time += 1
        else:
            visited[idx] = True
            current_time += procs[idx].burst_time
            procs[idx].completion_time = current_time
            procs[idx].turnaround_time = procs[idx].completion_time - procs[idx].arrival_time
            procs[idx].waiting_time = procs[idx].turnaround_time - procs[idx].burst_time
            completed += 1
    return _calculate_metrics(procs, current_time, idle_time)

def run_round_robin(processes: List[Process], quantum: int = 3) -> Dict:
    if quantum <= 0:
        raise ValueError("Time quantum must be greater than 0.")
    procs = sorted(_clone_processes(processes), key=lambda x: x.arrival_time)
    n = len(procs)
    queue = deque()
    current_time = 0
    idle_time = 0
    completed = 0
    idx = 0

    while completed < n:
        while idx < n and procs[idx].arrival_time <= current_time:
            queue.append(procs[idx])
            idx += 1

        if not queue:
            next_arrival = procs[idx].arrival_time
            idle_time += next_arrival - current_time
            current_time = next_arrival
            continue

        p = queue.popleft()
        exec_time = min(p.remaining_time, quantum)
        p.remaining_time -= exec_time
        current_time += exec_time

        while idx < n and procs[idx].arrival_time <= current_time:
            queue.append(procs[idx])
            idx += 1

        if p.remaining_time > 0:
            queue.append(p)
        else:
            completed += 1
            p.completion_time = current_time
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time

    return _calculate_metrics(procs, current_time, idle_time)