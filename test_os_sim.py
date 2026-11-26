import unittest
from src.scheduler import Process, run_fcfs, run_sjf_non_preemptive, run_round_robin
from src.memory_mgr import run_fifo, run_lru, run_optimal
from src.deadlock import run_bankers_algorithm
from src.disk_sched import run_disk_fcfs, run_disk_sstf, run_disk_scan, run_disk_cscan

class TestOSSimulator(unittest.TestCase):

    def setUp(self):
        self.procs = [
            Process("P1", 0, 6, 2),
            Process("P2", 1, 2, 1),
            Process("P3", 2, 8, 3)
        ]
        self.refs = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]

    def test_scheduler_algorithms(self):
        fcfs = run_fcfs(self.procs)
        sjf = run_sjf_non_preemptive(self.procs)
        rr = run_round_robin(self.procs, quantum=2)
        self.assertGreater(fcfs["cpu_utilization"], 0)
        self.assertLessEqual(sjf["avg_waiting_time"], fcfs["avg_waiting_time"])
        self.assertEqual(len(rr["processes"]), 3)

    def test_scheduler_invalid_input(self):
        with self.assertRaises(ValueError):
            Process("BadProc", -1, 5, 1)
        with self.assertRaises(ValueError):
            run_round_robin(self.procs, quantum=0)

    def test_memory_paging(self):
        fifo = run_fifo(self.refs, 3)
        lru = run_lru(self.refs, 3)
        opt = run_optimal(self.refs, 3)
        self.assertLessEqual(opt["page_faults"], lru["page_faults"])
        self.assertLessEqual(opt["page_faults"], fifo["page_faults"])

    def test_memory_boundary(self):
        with self.assertRaises(ValueError):
            run_fifo(self.refs, 0)

    def test_deadlock_safe_and_unsafe(self):
        safe_state = {
            "processes": ["P0", "P1"],
            "resources": ["A"],
            "available": [2],
            "max": [[4], [3]],
            "allocation": [[2], [1]]
        }
        res_safe = run_bankers_algorithm(safe_state)
        self.assertTrue(res_safe["is_safe"])
        self.assertEqual(res_safe["safe_sequence"], ["P0", "P1"])

        unsafe_state = {
            "processes": ["P0", "P1"],
            "resources": ["A"],
            "available": [0],
            "max": [[4], [3]],
            "allocation": [[2], [1]]
        }
        res_unsafe = run_bankers_algorithm(unsafe_state)
        self.assertFalse(res_unsafe["is_safe"])

    def test_disk_scheduling(self):
        reqs = [98, 183, 37, 122, 14, 124, 65, 67]
        fcfs = run_disk_fcfs(53, reqs)
        sstf = run_disk_sstf(53, reqs)
        scan = run_disk_scan(53, reqs, 200, "right")
        cscan = run_disk_cscan(53, reqs, 200, "right")
        self.assertEqual(fcfs["total_head_movement"], 640)
        self.assertEqual(sstf["total_head_movement"], 236)
        self.assertLess(scan["total_head_movement"], fcfs["total_head_movement"])
        self.assertLess(cscan["total_head_movement"], fcfs["total_head_movement"])

if __name__ == "__main__":
    unittest.main()