from collections import deque
from typing import List, Dict

def load_reference_string(filepath: str) -> List[int]:
    with open(filepath, "r") as f:
        tokens = f.read().strip().split()
    if not tokens:
        raise ValueError("Memory reference file is empty.")
    refs = [int(t) for t in tokens]
    if any(r < 0 for r in refs):
        raise ValueError("Page reference numbers cannot be negative.")
    return refs

def _format_mem_metrics(faults: int, total: int, trace: List[str]) -> Dict:
    hits = total - faults
    hit_ratio = (hits / total) * 100 if total > 0 else 0.0
    fault_ratio = (faults / total) * 100 if total > 0 else 0.0
    return {
        "total_references": total,
        "page_faults": faults,
        "page_hits": hits,
        "hit_ratio": round(hit_ratio, 2),
        "fault_ratio": round(fault_ratio, 2),
        "trace": trace
    }

def run_fifo(refs: List[int], capacity: int) -> Dict:
    if capacity <= 0:
        raise ValueError("Frame capacity must be positive.")
    frames = []
    queue = deque()
    faults = 0
    trace = []

    for page in refs:
        if page not in frames:
            faults += 1
            if len(frames) == capacity:
                evicted = queue.popleft()
                frames.remove(evicted)
            frames.append(page)
            queue.append(page)
            trace.append(f"Ref {page}: FAULT -> Frames {frames}")
        else:
            trace.append(f"Ref {page}: HIT   -> Frames {frames}")

    return _format_mem_metrics(faults, len(refs), trace)

def run_lru(refs: List[int], capacity: int) -> Dict:
    if capacity <= 0:
        raise ValueError("Frame capacity must be positive.")
    frames = []
    recent = {}
    faults = 0
    trace = []

    for step, page in enumerate(refs):
        if page not in frames:
            faults += 1
            if len(frames) == capacity:
                lru_page = min(frames, key=lambda p: recent[p])
                frames.remove(lru_page)
            frames.append(page)
            trace.append(f"Ref {page}: FAULT -> Frames {frames}")
        else:
            trace.append(f"Ref {page}: HIT   -> Frames {frames}")
        recent[page] = step

    return _format_mem_metrics(faults, len(refs), trace)

def run_optimal(refs: List[int], capacity: int) -> Dict:
    if capacity <= 0:
        raise ValueError("Frame capacity must be positive.")
    frames = []
    faults = 0
    trace = []

    for i, page in enumerate(refs):
        if page not in frames:
            faults += 1
            if len(frames) == capacity:
                farthest_idx = -1
                victim = frames[0]
                for f_page in frames:
                    try:
                        next_use = refs[i + 1:].index(f_page)
                    except ValueError:
                        victim = f_page
                        break
                    if next_use > farthest_idx:
                        farthest_idx = next_use
                        victim = f_page
                frames.remove(victim)
            frames.append(page)
            trace.append(f"Ref {page}: FAULT -> Frames {frames}")
        else:
            trace.append(f"Ref {page}: HIT   -> Frames {frames}")

    return _format_mem_metrics(faults, len(refs), trace)