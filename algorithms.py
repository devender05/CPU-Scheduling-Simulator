"""
algorithms.py
CPU Scheduling Algorithms implementation for the CPU Scheduling Simulator.

Supported algorithms:
1. FCFS (First-Come, First-Served)
2. SJF (Non-Preemptive)
3. SRTF (Preemptive)
4. Priority (Non-Preemptive)  -- Lower numeric value indicates higher priority
5. Priority (Preemptive)      -- Lower numeric value indicates higher priority
6. Round Robin
"""

from collections import deque
from typing import Any, Dict, List, Tuple

ALGORITHMS = [
    "FCFS",
    "SJF (Non-Preemptive)",
    "SRTF (Preemptive)",
    "Priority (Non-Preemptive)",
    "Priority (Preemptive)",
    "Round Robin",
]


def _prepare_processes(processes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return a clean, deep-copied list of processes with normalized numeric types."""
    prepared = []
    for idx, proc in enumerate(processes):
        prepared.append(
            {
                "pid": str(proc["pid"]).strip(),
                "arrival_time": int(proc["arrival_time"]),
                "burst_time": int(proc["burst_time"]),
                "priority": int(proc.get("priority", 1)),
                "order": idx,
                "remaining_time": int(proc["burst_time"]),
                "first_start_time": None,
                "completion_time": None,
            }
        )
    return prepared


def _append_gantt_segment(
    gantt: List[Dict[str, Any]], pid: str, start: int, end: int
) -> None:
    """Append a segment to the Gantt timeline, merging contiguous blocks of the same process."""
    if start >= end:
        return
    if gantt and gantt[-1]["pid"] == pid and gantt[-1]["end"] == start:
        gantt[-1]["end"] = end
    else:
        gantt.append({"pid": pid, "start": start, "end": end})


def fcfs(processes: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """First-Come, First-Served (Non-Preemptive) scheduling."""
    procs = _prepare_processes(processes)
    procs_sorted = sorted(procs, key=lambda p: (p["arrival_time"], p["order"]))

    gantt: List[Dict[str, Any]] = []
    current_time = 0

    for proc in procs_sorted:
        if current_time < proc["arrival_time"]:
            _append_gantt_segment(gantt, "IDLE", current_time, proc["arrival_time"])
            current_time = proc["arrival_time"]

        proc["first_start_time"] = current_time
        end_time = current_time + proc["burst_time"]
        _append_gantt_segment(gantt, proc["pid"], current_time, end_time)
        proc["completion_time"] = end_time
        proc["remaining_time"] = 0
        current_time = end_time

    procs_by_order = sorted(procs, key=lambda p: p["order"])
    return gantt, procs_by_order


def sjf_non_preemptive(
    processes: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Shortest Job First (Non-Preemptive) scheduling."""
    procs = _prepare_processes(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    gantt: List[Dict[str, Any]] = []

    while completed < n:
        available = [
            p
            for p in procs
            if p["completion_time"] is None and p["arrival_time"] <= current_time
        ]

        if not available:
            next_arrival = min(
                p["arrival_time"] for p in procs if p["completion_time"] is None
            )
            _append_gantt_segment(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        selected = min(
            available, key=lambda p: (p["burst_time"], p["arrival_time"], p["order"])
        )
        selected["first_start_time"] = current_time
        end_time = current_time + selected["burst_time"]
        _append_gantt_segment(gantt, selected["pid"], current_time, end_time)
        selected["completion_time"] = end_time
        selected["remaining_time"] = 0
        current_time = end_time
        completed += 1

    procs_by_order = sorted(procs, key=lambda p: p["order"])
    return gantt, procs_by_order


def srtf_preemptive(
    processes: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Shortest Remaining Time First (Preemptive SJF) scheduling."""
    procs = _prepare_processes(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    gantt: List[Dict[str, Any]] = []

    while completed < n:
        available = [
            p
            for p in procs
            if p["remaining_time"] > 0 and p["arrival_time"] <= current_time
        ]

        if not available:
            next_arrival = min(
                p["arrival_time"] for p in procs if p["remaining_time"] > 0
            )
            _append_gantt_segment(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        selected = min(
            available,
            key=lambda p: (p["remaining_time"], p["arrival_time"], p["order"]),
        )

        if selected["first_start_time"] is None:
            selected["first_start_time"] = current_time

        # Run until either this process finishes or a new process arrives
        future_arrivals = [
            p["arrival_time"]
            for p in procs
            if p["remaining_time"] > 0 and p["arrival_time"] > current_time
        ]
        next_event = (
            min(future_arrivals)
            if future_arrivals
            else current_time + selected["remaining_time"]
        )
        run_duration = min(selected["remaining_time"], next_event - current_time)
        if run_duration <= 0:
            run_duration = 1

        end_time = current_time + run_duration
        _append_gantt_segment(gantt, selected["pid"], current_time, end_time)
        selected["remaining_time"] -= run_duration
        current_time = end_time

        if selected["remaining_time"] == 0:
            selected["completion_time"] = current_time
            completed += 1

    procs_by_order = sorted(procs, key=lambda p: p["order"])
    return gantt, procs_by_order


def priority_non_preemptive(
    processes: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Priority Scheduling (Non-Preemptive). Lower priority number = higher priority."""
    procs = _prepare_processes(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    gantt: List[Dict[str, Any]] = []

    while completed < n:
        available = [
            p
            for p in procs
            if p["completion_time"] is None and p["arrival_time"] <= current_time
        ]

        if not available:
            next_arrival = min(
                p["arrival_time"] for p in procs if p["completion_time"] is None
            )
            _append_gantt_segment(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        selected = min(
            available, key=lambda p: (p["priority"], p["arrival_time"], p["order"])
        )
        selected["first_start_time"] = current_time
        end_time = current_time + selected["burst_time"]
        _append_gantt_segment(gantt, selected["pid"], current_time, end_time)
        selected["completion_time"] = end_time
        selected["remaining_time"] = 0
        current_time = end_time
        completed += 1

    procs_by_order = sorted(procs, key=lambda p: p["order"])
    return gantt, procs_by_order


def priority_preemptive(
    processes: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Priority Scheduling (Preemptive). Lower priority number = higher priority."""
    procs = _prepare_processes(processes)
    n = len(procs)
    completed = 0
    current_time = 0
    gantt: List[Dict[str, Any]] = []

    while completed < n:
        available = [
            p
            for p in procs
            if p["remaining_time"] > 0 and p["arrival_time"] <= current_time
        ]

        if not available:
            next_arrival = min(
                p["arrival_time"] for p in procs if p["remaining_time"] > 0
            )
            _append_gantt_segment(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            continue

        selected = min(
            available, key=lambda p: (p["priority"], p["arrival_time"], p["order"])
        )

        if selected["first_start_time"] is None:
            selected["first_start_time"] = current_time

        future_arrivals = [
            p["arrival_time"]
            for p in procs
            if p["remaining_time"] > 0 and p["arrival_time"] > current_time
        ]
        next_event = (
            min(future_arrivals)
            if future_arrivals
            else current_time + selected["remaining_time"]
        )
        run_duration = min(selected["remaining_time"], next_event - current_time)
        if run_duration <= 0:
            run_duration = 1

        end_time = current_time + run_duration
        _append_gantt_segment(gantt, selected["pid"], current_time, end_time)
        selected["remaining_time"] -= run_duration
        current_time = end_time

        if selected["remaining_time"] == 0:
            selected["completion_time"] = current_time
            completed += 1

    procs_by_order = sorted(procs, key=lambda p: p["order"])
    return gantt, procs_by_order


def round_robin(
    processes: List[Dict[str, Any]], time_quantum: int = 2
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Round Robin (Preemptive) scheduling with a fixed time quantum.
    Processes arriving during a time slice are enqueued before the preempted
    process is placed back at the tail of the ready queue.
    """
    if time_quantum <= 0:
        raise ValueError("Time quantum must be a positive integer.")

    procs = _prepare_processes(processes)
    procs_by_arrival = sorted(procs, key=lambda p: (p["arrival_time"], p["order"]))
    n = len(procs)

    ready_queue: deque = deque()
    gantt: List[Dict[str, Any]] = []
    current_time = 0
    next_idx = 0
    completed = 0

    def enqueue_arrivals(up_to_time: int) -> None:
        nonlocal next_idx
        while next_idx < n and procs_by_arrival[next_idx]["arrival_time"] <= up_to_time:
            ready_queue.append(procs_by_arrival[next_idx])
            next_idx += 1

    enqueue_arrivals(current_time)

    while completed < n:
        if not ready_queue:
            next_arrival = procs_by_arrival[next_idx]["arrival_time"]
            _append_gantt_segment(gantt, "IDLE", current_time, next_arrival)
            current_time = next_arrival
            enqueue_arrivals(current_time)
            continue

        current_proc = ready_queue.popleft()

        if current_proc["first_start_time"] is None:
            current_proc["first_start_time"] = current_time

        run_duration = min(time_quantum, current_proc["remaining_time"])
        end_time = current_time + run_duration
        _append_gantt_segment(gantt, current_proc["pid"], current_time, end_time)

        current_proc["remaining_time"] -= run_duration
        current_time = end_time

        # Enqueue newly arrived processes before re-queuing the current process
        enqueue_arrivals(current_time)

        if current_proc["remaining_time"] > 0:
            ready_queue.append(current_proc)
        else:
            current_proc["completion_time"] = current_time
            completed += 1

    procs_by_order = sorted(procs, key=lambda p: p["order"])
    return gantt, procs_by_order


def run_scheduling_algorithm(
    algorithm_name: str, processes: List[Dict[str, Any]], time_quantum: int = 2
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Dispatch execution to the selected CPU scheduling algorithm."""
    if not processes:
        raise ValueError("Please add at least one process before running the simulation.")

    if algorithm_name == "FCFS":
        return fcfs(processes)
    if algorithm_name == "SJF (Non-Preemptive)":
        return sjf_non_preemptive(processes)
    if algorithm_name == "SRTF (Preemptive)":
        return srtf_preemptive(processes)
    if algorithm_name == "Priority (Non-Preemptive)":
        return priority_non_preemptive(processes)
    if algorithm_name == "Priority (Preemptive)":
        return priority_preemptive(processes)
    if algorithm_name == "Round Robin":
        return round_robin(processes, time_quantum=time_quantum)

    raise ValueError(f"Unsupported scheduling algorithm: {algorithm_name}")
