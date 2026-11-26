import csv
from typing import Dict, List

def load_disk_requests(filepath: str) -> Dict:
    with open(filepath, "r", newline="") as f:
        reader = csv.DictReader(f)
        row = next(reader, None)
        if not row:
            raise ValueError("Disk requests CSV is empty.")
        head = int(row["initial_head"])
        disk_size = int(row["disk_size"])
        direction = row["direction"].strip().lower()
        requests = [int(x.strip()) for x in row["requests"].split(",") if x.strip()]

    if head < 0 or head >= disk_size or any(r < 0 or r >= disk_size for r in requests):
        raise ValueError("Head or cylinder request out of valid disk bounds.")
    if direction not in ("left", "right"):
        raise ValueError("Direction must be 'left' or 'right'.")

    return {
        "initial_head": head,
        "disk_size": disk_size,
        "direction": direction,
        "requests": requests
    }

def _calc_disk_metrics(sequence: List[int]) -> Dict:
    total_seek = sum(abs(sequence[i] - sequence[i - 1]) for i in range(1, len(sequence)))
    avg_seek = total_seek / (len(sequence) - 1) if len(sequence) > 1 else 0.0
    return {
        "sequence": sequence,
        "total_head_movement": total_seek,
        "avg_seek_length": round(avg_seek, 2)
    }

def run_disk_fcfs(head: int, requests: List[int]) -> Dict:
    seq = [head] + list(requests)
    return _calc_disk_metrics(seq)

def run_disk_sstf(head: int, requests: List[int]) -> Dict:
    pending = list(requests)
    curr = head
    seq = [curr]
    while pending:
        closest = min(pending, key=lambda r: abs(r - curr))
        seq.append(closest)
        curr = closest
        pending.remove(closest)
    return _calc_disk_metrics(seq)

def run_disk_scan(head: int, requests: List[int], disk_size: int, direction: str = "right") -> Dict:
    left = sorted([r for r in requests if r < head])
    right = sorted([r for r in requests if r >= head])
    seq = [head]

    if direction == "right":
        seq.extend(right)
        if left:
            if seq[-1] != disk_size - 1:
                seq.append(disk_size - 1)
            seq.extend(reversed(left))
    else:
        seq.extend(reversed(left))
        if right:
            if seq[-1] != 0:
                seq.append(0)
            seq.extend(right)

    return _calc_disk_metrics(seq)

def run_disk_cscan(head: int, requests: List[int], disk_size: int, direction: str = "right") -> Dict:
    left = sorted([r for r in requests if r < head])
    right = sorted([r for r in requests if r >= head])
    seq = [head]

    if direction == "right":
        seq.extend(right)
        if left:
            if seq[-1] != disk_size - 1:
                seq.append(disk_size - 1)
            seq.append(0)
            seq.extend(left)
    else:
        seq.extend(reversed(left))
        if right:
            if seq[-1] != 0:
                seq.append(0)
            seq.append(disk_size - 1)
            seq.extend(reversed(right))

    return _calc_disk_metrics(seq)