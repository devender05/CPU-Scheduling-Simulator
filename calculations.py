"""
calculations.py
Metrics computation, results table creation, and step-by-step formula breakdown
for the CPU Scheduling Simulator.
"""

from typing import Any, Dict, List, Tuple
import pandas as pd


def calculate_metrics(
    scheduled_processes: List[Dict[str, Any]], gantt_segments: List[Dict[str, Any]]
) -> Tuple[pd.DataFrame, Dict[str, Any], List[Dict[str, str]]]:
    """
    Calculate per-process scheduling metrics, overall summary KPIs, and
    formula-by-formula substitutions using actual entered values.

    Formulas:
        TAT = CT - AT
        WT  = TAT - BT
        RT  = First Start Time - AT
        CPU Utilization = (Total Busy Time / Total Execution Time) * 100
        Throughput = Number of Processes / Total Execution Time
    """
    rows: List[Dict[str, Any]] = []
    formula_steps: List[Dict[str, str]] = []

    total_tat = 0
    total_wt = 0
    total_rt = 0
    total_burst = 0

    for proc in scheduled_processes:
        pid = proc["pid"]
        at = int(proc["arrival_time"])
        bt = int(proc["burst_time"])
        priority = int(proc["priority"])
        first_start = int(proc["first_start_time"])
        ct = int(proc["completion_time"])

        tat = ct - at
        wt = tat - bt
        rt = first_start - at

        total_tat += tat
        total_wt += wt
        total_rt += rt
        total_burst += bt

        rows.append(
            {
                "Process ID": pid,
                "Arrival Time (AT)": at,
                "Burst Time (BT)": bt,
                "Priority": priority,
                "First Start": first_start,
                "Completion Time (CT)": ct,
                "Turnaround Time (TAT)": tat,
                "Waiting Time (WT)": wt,
                "Response Time (RT)": rt,
            }
        )

        formula_steps.append(
            {
                "pid": pid,
                "tat_calc": f"TAT({pid}) = CT − AT = {ct} − {at} = {tat}",
                "wt_calc": f"WT({pid}) = TAT − BT = {tat} − {bt} = {wt}",
                "rt_calc": f"RT({pid}) = First Start − AT = {first_start} − {at} = {rt}",
            }
        )

    results_df = pd.DataFrame(rows)
    n = len(scheduled_processes)

    total_execution_time = max((seg["end"] for seg in gantt_segments), default=0)
    total_idle_time = sum(
        seg["end"] - seg["start"] for seg in gantt_segments if seg["pid"] == "IDLE"
    )
    total_busy_time = total_execution_time - total_idle_time

    avg_wt = total_wt / n if n > 0 else 0.0
    avg_tat = total_tat / n if n > 0 else 0.0
    avg_rt = total_rt / n if n > 0 else 0.0
    cpu_utilization = (
        (total_busy_time / total_execution_time) * 100.0
        if total_execution_time > 0
        else 0.0
    )
    throughput = n / total_execution_time if total_execution_time > 0 else 0.0

    summary = {
        "process_count": n,
        "total_wt": total_wt,
        "total_tat": total_tat,
        "total_rt": total_rt,
        "total_burst": total_burst,
        "total_busy_time": total_busy_time,
        "total_idle_time": total_idle_time,
        "total_execution_time": total_execution_time,
        "avg_wt": round(avg_wt, 2),
        "avg_tat": round(avg_tat, 2),
        "avg_rt": round(avg_rt, 2),
        "cpu_utilization": round(cpu_utilization, 2),
        "throughput": round(throughput, 4),
    }

    return results_df, summary, formula_steps
