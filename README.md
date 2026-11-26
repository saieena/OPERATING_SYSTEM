# OS-Sim: Operating System Resource Manager

An interactive Python and Bash simulator for core operating system resource management modules, built as a capstone project.

## Modules Included
- **CPU Process Scheduling (`src/scheduler.py`):** Compares FCFS, SJF, Priority, and Round Robin scheduling metrics.
- **Virtual Memory Paging (`src/memory_mgr.py`):** Simulates page replacement and compares hit/fault rates.
- **Deadlock Avoidance (`src/deadlock.py`):** Checks system safety and safe sequences using Banker's Algorithm.
- **Storage / Disk I/O Scheduling (`src/disk_sched.py`):** Compares disk head movement across scheduling policies.
- **Analytics & Reporting (`src/analytics.py`):** Generates formatted comparison tables, ASCII charts, and exported reports.
- **Logging (`src/logger_setup.py`):** Writes execution timestamps, events, and errors to `logs/os_sim.log`.

## Project Structure
- `main.py` — Interactive CLI menu (`0–5`)
- `run_simulations.sh` — Bash script for automated/batch simulation runs
- `src/` — Core Python simulation and utility modules
- `data/` — Input datasets (`processes.csv`, `disk_requests.csv`, `deadlock_state.json`, and memory reference file)
- `tests/` — Unit tests (`test_os_sim.py`)
- `logs/` — Runtime log output (`os_sim.log`)
- `reports/` — Generated analytical reports (`analytical_report.txt`)

## How to Run

### Interactive Menu
```bash
python main.py
