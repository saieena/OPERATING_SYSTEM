import argparse
import sys
from src.logger_setup import setup_logger
from src.scheduler import (
    load_processes, run_fcfs, run_sjf_non_preemptive,
    run_priority_non_preemptive, run_round_robin
)
from src.memory_mgr import load_reference_string, run_fifo, run_lru, run_optimal
from src.deadlock import load_deadlock_state, run_bankers_algorithm
from src.disk_sched import (
    load_disk_requests, run_disk_fcfs, run_disk_sstf,
    run_disk_scan, run_disk_cscan
)
from src.analytics import generate_full_report, format_table, render_ascii_bar_chart

logger = setup_logger()

def execute_scheduler(filepath: str, quantum: int = 3) -> dict:
    logger.info(f"Running CPU Scheduler module with {filepath} (quantum={quantum})")
    procs = load_processes(filepath)
    return {
        "FCFS": run_fcfs(procs),
        "SJF": run_sjf_non_preemptive(procs),
        "Priority": run_priority_non_preemptive(procs),
        f"RoundRobin(q={quantum})": run_round_robin(procs, quantum)
    }

def execute_memory(filepath: str, frames: int = 3) -> dict:
    logger.info(f"Running Memory Management module with {filepath} (frames={frames})")
    refs = load_reference_string(filepath)
    return {
        "FIFO": run_fifo(refs, frames),
        "LRU": run_lru(refs, frames),
        "Optimal": run_optimal(refs, frames)
    }

def execute_deadlock(filepath: str) -> dict:
    logger.info(f"Running Deadlock Avoidance module with {filepath}")
    state = load_deadlock_state(filepath)
    return run_bankers_algorithm(state)

def execute_disk(filepath: str) -> dict:
    logger.info(f"Running Disk Scheduling module with {filepath}")
    cfg = load_disk_requests(filepath)
    head = cfg["initial_head"]
    reqs = cfg["requests"]
    size = cfg["disk_size"]
    direction = cfg["direction"]
    return {
        "FCFS": run_disk_fcfs(head, reqs),
        "SSTF": run_disk_sstf(head, reqs),
        "SCAN": run_disk_scan(head, reqs, size, direction),
        "C-SCAN": run_disk_cscan(head, reqs, size, direction)
    }

def interactive_menu():
    while True:
        print("\n==============================================")
        print("   OS-SIM: OPERATING SYSTEM RESOURCE MANAGER  ")
        print("==============================================")
        print("1. Process Scheduling Simulation & Comparison")
        print("2. Virtual Memory Paging Simulation & Comparison")
        print("3. Deadlock Avoidance (Banker's Algorithm)")
        print("4. Storage / Disk I/O Scheduling Comparison")
        print("5. Run Full Integrated Suite & Export Report")
        print("0. Exit")
        choice = input("Select an option [0-5]: ").strip()

        try:
            if choice == "1":
                path = input("Process CSV path [data/processes.csv]: ").strip() or "data/processes.csv"
                q = int(input("Round Robin Time Quantum [3]: ").strip() or 3)
                res = execute_scheduler(path, q)
                print(generate_full_report({"scheduler": res}))
            elif choice == "2":
                path = input("Memory Refs path [data/memory_refs.txt]: ").strip() or "data/memory_refs.txt"
                f = int(input("Number of Page Frames [3]: ").strip() or 3)
                res = execute_memory(path, f)
                print(generate_full_report({"memory": res}))
            elif choice == "3":
                path = input("Deadlock JSON path [data/deadlock_state.json]: ").strip() or "data/deadlock_state.json"
                res = execute_deadlock(path)
                print(generate_full_report({"deadlock": res}))
            elif choice == "4":
                path = input("Disk CSV path [data/disk_requests.csv]: ").strip() or "data/disk_requests.csv"
                res = execute_disk(path)
                print(generate_full_report({"disk": res}))
            elif choice == "5":
                all_results = {
                    "scheduler": execute_scheduler("data/processes.csv", 3),
                    "memory": execute_memory("data/memory_refs.txt", 3),
                    "deadlock": execute_deadlock("data/deadlock_state.json"),
                    "disk": execute_disk("data/disk_requests.csv")
                }
                report = generate_full_report(all_results)
                print(report)
                print("[+] Full analytical report saved to reports/analytical_report.txt")
            elif choice == "0":
                logger.info("User exited interactive CLI.")
                print("Exiting OS-Sim.")
                break
            else:
                print("[!] Invalid selection. Enter 0-5.")
        except Exception as e:
            logger.error(f"Error during interactive execution: {e}")
            print(f"[ERROR] {e}")

def main():
    parser = argparse.ArgumentParser(description="OS-Sim: Integrated Python-Bash OS Simulator")
    parser.add_argument("--module", choices=["scheduler", "memory", "deadlock", "disk", "all"],
                        help="Run a specific OS module or 'all' in batch mode")
    parser.add_argument("--input", help="Custom input file path for the selected module")
    parser.add_argument("--quantum", type=int, default=3, help="Time quantum for Round Robin")
    parser.add_argument("--frames", type=int, default=3, help="Frame capacity for Paging")
    parser.add_argument("--output", default="reports/analytical_report.txt", help="Output report file path")

    args = parser.parse_args()

    if not args.module:
        interactive_menu()
        return

    try:
        results = {}
        if args.module == "scheduler":
            results["scheduler"] = execute_scheduler(args.input or "data/processes.csv", args.quantum)
        elif args.module == "memory":
            results["memory"] = execute_memory(args.input or "data/memory_refs.txt", args.frames)
        elif args.module == "deadlock":
            results["deadlock"] = execute_deadlock(args.input or "data/deadlock_state.json")
        elif args.module == "disk":
            results["disk"] = execute_disk(args.input or "data/disk_requests.csv")
        elif args.module == "all":
            results = {
                "scheduler": execute_scheduler("data/processes.csv", args.quantum),
                "memory": execute_memory("data/memory_refs.txt", args.frames),
                "deadlock": execute_deadlock("data/deadlock_state.json"),
                "disk": execute_disk("data/disk_requests.csv")
            }

        report_text = generate_full_report(results, args.output)
        print(report_text)
        logger.info(f"Batch run completed for module='{args.module}'. Report written to {args.output}")
    except Exception as e:
        logger.critical(f"Fatal execution error: {e}")
        print(f"[CRITICAL ERROR] {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()