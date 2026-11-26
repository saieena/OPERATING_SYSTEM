import os
from datetime import datetime
from typing import Dict

def render_ascii_bar_chart(title: str, data: Dict[str, float], unit: str = "") -> str:
    lines = [f"\n--- {title} ---"]
    if not data:
        return "\n".join(lines + ["No data available."])
    max_val = max(data.values()) or 1
    max_bar_width = 40

    for label, val in data.items():
        bar_len = int((val / max_val) * max_bar_width)
        bar = "█" * max(bar_len, 1) if val > 0 else ""
        lines.append(f"{label:<16} | {bar:<40} {val} {unit}")
    return "\n".join(lines)

def format_table(headers: list, rows: list) -> str:
    col_widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    sep = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"
    header_line = "| " + " | ".join(str(headers[i]).ljust(col_widths[i]) for i in range(len(headers))) + " |"

    table_lines = [sep, header_line, sep]
    for row in rows:
        table_lines.append("| " + " | ".join(str(row[i]).ljust(col_widths[i]) for i in range(len(row))) + " |")
    table_lines.append(sep)
    return "\n".join(table_lines)

def generate_full_report(results: Dict, output_path: str = "reports/analytical_report.txt") -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    report = [
        "======================================================================",
        "       OS-SIM: INTEGRATED RESOURCE MANAGEMENT ANALYTICAL REPORT       ",
        f"       Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "======================================================================\n"
    ]

    # 1. CPU Scheduler Section
    if "scheduler" in results:
        sched = results["scheduler"]
        report.append("1. CPU PROCESS SCHEDULING COMPARISON")
        headers = ["Algorithm", "Avg Waiting (ms)", "Avg Turnaround (ms)", "CPU Util (%)", "Throughput"]
        rows = []
        wt_chart = {}
        for algo, m in sched.items():
            rows.append([algo, m["avg_waiting_time"], m["avg_turnaround_time"], m["cpu_utilization"], m["throughput"]])
            wt_chart[algo] = m["avg_waiting_time"]
        report.append(format_table(headers, rows))
        report.append(render_ascii_bar_chart("Average Waiting Time Comparison (Lower is Better)", wt_chart, "ms"))
        best_sched = min(sched.items(), key=lambda x: x[1]["avg_waiting_time"])[0]
        report.append(f"\n[Observation] {best_sched} achieved the lowest average waiting time on the workload.\n")

    # 2. Memory Management Section
    if "memory" in results:
        mem = results["memory"]
        report.append("2. VIRTUAL MEMORY PAGE REPLACEMENT COMPARISON")
        headers = ["Algorithm", "Total Refs", "Page Faults", "Page Hits", "Hit Ratio (%)"]
        rows = []
        fault_chart = {}
        for algo, m in mem.items():
            rows.append([algo, m["total_references"], m["page_faults"], m["page_hits"], m["hit_ratio"]])
            fault_chart[algo] = m["page_faults"]
        report.append(format_table(headers, rows))
        report.append(render_ascii_bar_chart("Page Faults Comparison (Lower is Better)", fault_chart, "faults"))
        best_mem = min(mem.items(), key=lambda x: x[1]["page_faults"])[0]
        report.append(f"\n[Observation] {best_mem} minimized page faults; Optimal serves as the theoretical lower bound.\n")

    # 3. Deadlock Section
    if "deadlock" in results:
        dl = results["deadlock"]
        report.append("3. DEADLOCK AVOIDANCE (BANKER'S ALGORITHM)")
        status = "SAFE STATE" if dl["is_safe"] else "UNSAFE / DEADLOCK RISK"
        report.append(f"System Status : {status}")
        if dl["is_safe"]:
            report.append(f"Safe Sequence : {' -> '.join(dl['safe_sequence'])}")
        else:
            report.append(f"Blocked Procs : {', '.join(dl['deadlocked_processes'])}")
        report.append("Execution Trace:")
        for step in dl["steps"]:
            report.append(f"  * {step}")
        report.append("")

    # 4. Disk Scheduling Section
    if "disk" in results:
        disk = results["disk"]
        report.append("4. STORAGE / DISK I/O SCHEDULING COMPARISON")
        headers = ["Algorithm", "Total Head Movement (Cylinders)", "Avg Seek Length"]
        rows = []
        seek_chart = {}
        for algo, m in disk.items():
            rows.append([algo, m["total_head_movement"], m["avg_seek_length"]])
            seek_chart[algo] = m["total_head_movement"]
        report.append(format_table(headers, rows))
        report.append(render_ascii_bar_chart("Total Disk Head Movement (Lower is Better)", seek_chart, "cylinders"))
        best_disk = min(disk.items(), key=lambda x: x[1]["total_head_movement"])[0]
        report.append(f"\n[Observation] {best_disk} minimized mechanical seek distance across cylinders.\n")

    full_text = "\n".join(report)
    with open(output_path, "w") as f:
        f.write(full_text)
    return full_text