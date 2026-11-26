#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

echo "=================================================================="
echo "   OS-SIM CAPSTONE: BASH SYSTEM ORCHESTRATOR & BENCHMARK SUITE    "
echo "=================================================================="

# 1. Environment Check
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 is not installed or not in PATH."
    exit 1
fi

echo "[*] Python Environment : $(python3 --version)"
echo "[*] Host OS Kernel     : $(uname -srm)"
echo "[*] CPU Cores Detected : $(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 'Unknown')"

# 2. Directory Provisioning
mkdir -p logs reports

# 3. Execute Automated Unit & Boundary Test Suite
echo ""
echo "[Phase 4] Running Automated Unit & Boundary Verification Suite..."
python3 -m unittest discover -s tests -p "test_*.py" -v

# 4. Run Integrated Simulation Suite across all 4 OS Modules
echo ""
echo "[Phase 2 & 3] Executing Integrated OS Resource-Management Simulations..."
python3 main.py --module all --quantum 3 --frames 3 --output reports/analytical_report.txt

# 5. Sensitivity Analysis: Multi-Parameter Sweep (Frames = 3 vs 4, Quantum = 2 vs 4)
echo ""
echo "[Phase 3] Running Parameter Sensitivity Benchmarks..."
python3 main.py --module memory --frames 4 --output reports/memory_frames4_report.txt > /dev/null
python3 main.py --module scheduler --quantum 2 --output reports/scheduler_q2_report.txt > /dev/null
echo "[+] Sensitivity reports saved in reports/"

# 6. Summary of Artifacts
echo ""
echo "=================================================================="
echo "   EXECUTION COMPLETE - GENERATED ARTIFACTS SUMMARY               "
echo "=================================================================="
ls -lh logs/ reports/