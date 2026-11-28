"""
app.py
Main Streamlit application for the CPU Scheduling Simulator.
Built strictly with Python, Streamlit, Pandas, and Plotly.
Centered layout with no left sidebar; action buttons placed below process entry blocks.
"""

import io
import pandas as pd
import streamlit as st

from algorithms import ALGORITHMS, run_scheduling_algorithm
from calculations import calculate_metrics
from gantt_chart import (
    create_gantt_chart,
    create_turnaround_time_chart,
    create_waiting_time_chart,
)

SAMPLE_CSV = (
    "PID,Arrival Time,Burst Time,Priority\n"
    "P1,0,5,2\n"
    "P2,1,3,1\n"
    "P3,2,8,4\n"
    "P4,3,6,3\n"
)

st.set_page_config(
    page_title="CPU Scheduling Simulator",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _default_processes(start_uid: int = 1):
    """Return a clean initial set of sample processes with stable widget keys."""
    return [
        {"uid": start_uid, "pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
        {"uid": start_uid + 1, "pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
        {"uid": start_uid + 2, "pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 4},
        {"uid": start_uid + 3, "pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 3},
    ]


def _init_session_state():
    """Initialize Streamlit session state variables."""
    if "next_uid" not in st.session_state:
        st.session_state.next_uid = 5
    if "processes" not in st.session_state:
        st.session_state.processes = _default_processes(start_uid=1)
    if "next_pid_num" not in st.session_state:
        st.session_state.next_pid_num = 5
    if "simulation_result" not in st.session_state:
        st.session_state.simulation_result = None
    if "last_uploaded_sig" not in st.session_state:
        st.session_state.last_uploaded_sig = None
    if "csv_status" not in st.session_state:
        st.session_state.csv_status = None


def _add_process():
    """Append a new editable process to session state."""
    pid_num = st.session_state.next_pid_num
    uid = st.session_state.next_uid
    st.session_state.processes.append(
        {
            "uid": uid,
            "pid": f"P{pid_num}",
            "arrival_time": 0,
            "burst_time": 4,
            "priority": 1,
        }
    )
    st.session_state.next_pid_num += 1
    st.session_state.next_uid += 1
    st.session_state.simulation_result = None


def _remove_process(index: int):
    """Remove a specific process row by index."""
    if len(st.session_state.processes) > 1:
        st.session_state.processes.pop(index)
        st.session_state.simulation_result = None


def _remove_last_process():
    """Remove the last process row if more than one exists."""
    if len(st.session_state.processes) > 1:
        st.session_state.processes.pop()
        st.session_state.simulation_result = None


def _reset_all():
    """Restore default processes with fresh widget keys and clear simulation output."""
    start_uid = st.session_state.next_uid
    st.session_state.processes = _default_processes(start_uid=start_uid)
    st.session_state.next_uid = start_uid + 4
    st.session_state.next_pid_num = 5
    st.session_state.simulation_result = None
    st.session_state.csv_status = None


def _validate_processes(processes):
    """Validate user-entered process fields before running the simulation."""
    if not processes:
        return "Add at least one process to run the simulation."

    seen_pids = set()
    for idx, proc in enumerate(processes, start=1):
        pid = str(proc["pid"]).strip()
        if not pid:
            return f"Row {idx}: Process ID cannot be empty."
        if pid.upper() == "IDLE":
            return f"Row {idx}: 'IDLE' is reserved for CPU idle periods."
        if pid in seen_pids:
            return f"Duplicate Process ID '{pid}'. Each process must have a unique ID."
        seen_pids.add(pid)

        if proc["arrival_time"] < 0:
            return f"Process '{pid}': Arrival Time cannot be negative."
        if proc["burst_time"] <= 0:
            return f"Process '{pid}': Burst Time must be greater than 0."
        if proc["priority"] < 0:
            return f"Process '{pid}': Priority must be 0 or greater."

    return None


def _parse_int_field(raw_value, field_label: str, row_num: int):
    """Parse a CSV cell into an integer, raising ValueError on invalid values."""
    if pd.isna(raw_value):
        raise ValueError(f"Row {row_num}: Missing value for {field_label}.")
    text = str(raw_value).strip()
    if not text:
        raise ValueError(f"Row {row_num}: Empty value for {field_label}.")
    try:
        numeric = float(text)
    except ValueError as exc:
        raise ValueError(
            f"Row {row_num}: '{text}' is not a valid integer for {field_label}."
        ) from exc
    if not numeric.is_integer():
        raise ValueError(
            f"Row {row_num}: '{text}' must be a whole number for {field_label}."
        )
    return int(numeric)


def _parse_csv_processes(csv_bytes: bytes, start_uid: int):
    """
    Parse uploaded CSV bytes into process dictionaries compatible with the input table.
    Accepts columns: PID, Arrival Time, Burst Time, Priority (case-insensitive aliases).
    """
    try:
        decoded = csv_bytes.decode("utf-8-sig")
        df = pd.read_csv(io.StringIO(decoded))
    except Exception as exc:
        return None, f"Could not read CSV file: {exc}"

    df = df.dropna(how="all")
    if df.empty:
        return None, "The uploaded CSV file does not contain any process rows."

    normalized_cols = {
        " ".join(str(col).strip().lower().replace("_", " ").split()): col
        for col in df.columns
    }

    def _find_col(aliases):
        for alias in aliases:
            if alias in normalized_cols:
                return normalized_cols[alias]
        return None

    pid_col = _find_col(["pid", "process id", "process", "id"])
    at_col = _find_col(["arrival time", "arrival time (at)", "arrival", "at"])
    bt_col = _find_col(["burst time", "burst time (bt)", "burst", "bt"])
    pr_col = _find_col(["priority", "prio", "pr"])

    missing = []
    if pid_col is None:
        missing.append("PID")
    if at_col is None:
        missing.append("Arrival Time")
    if bt_col is None:
        missing.append("Burst Time")

    if missing:
        return (
            None,
            "Missing required CSV column(s): "
            + ", ".join(missing)
            + ". Expected columns: PID, Arrival Time, Burst Time, Priority.",
        )

    parsed_processes = []
    for row_idx, (_, row) in enumerate(df.iterrows(), start=1):
        raw_pid = row[pid_col]
        pid = "" if pd.isna(raw_pid) else str(raw_pid).strip()
        try:
            arrival_time = _parse_int_field(row[at_col], "Arrival Time", row_idx)
            burst_time = _parse_int_field(row[bt_col], "Burst Time", row_idx)
            if (
                pr_col is not None
                and not pd.isna(row[pr_col])
                and str(row[pr_col]).strip() != ""
            ):
                priority = _parse_int_field(row[pr_col], "Priority", row_idx)
            else:
                priority = 1
        except ValueError as err:
            return None, str(err)

        parsed_processes.append(
            {
                "uid": start_uid + row_idx - 1,
                "pid": pid,
                "arrival_time": arrival_time,
                "burst_time": burst_time,
                "priority": priority,
            }
        )

    validation_error = _validate_processes(parsed_processes)
    if validation_error:
        return None, validation_error

    return parsed_processes, None


def main():
    _init_session_state()

    # Center all content with generous side margins and no left sidebar
    _, center_col, _ = st.columns([1, 8, 1])

    with center_col:
        st.title("CPU Scheduling Simulator")
        st.markdown(
            "Simulate **FCFS, SJF, SRTF, Priority (Non-Preemptive & Preemptive), and Round Robin** "
            "with visual Gantt charts, performance tables, comparison graphs, and step-by-step formulas."
        )

        # 1. Algorithm Selection Card
        with st.container(border=True):
            st.subheader("1. Select Scheduling Algorithm")

            algo_col, tq_col = st.columns([2.2, 1.2])
            with algo_col:
                selected_algorithm = st.selectbox(
                    "Scheduling Algorithm",
                    options=ALGORITHMS,
                    index=0,
                )

            time_quantum = 2
            with tq_col:
                if selected_algorithm == "Round Robin":
                    time_quantum = st.number_input(
                        "Time Quantum (units)",
                        min_value=1,
                        max_value=100,
                        value=2,
                        step=1,
                        help="Maximum CPU time slice assigned to each process per turn.",
                    )
                else:
                    st.markdown("**Priority Rule**")
                    st.markdown("Lower number = Higher priority (e.g., 1 > 2 > 3).")

            if "Priority" in selected_algorithm:
                st.info(
                    "Priority Scheduling active: Lower priority value is treated as higher priority."
                )

        # 2. Process Table Input Card
        with st.container(border=True):
            st.subheader("2. Enter Process Details")

            # CSV Import & Sample Template
            csv_col1, csv_col2 = st.columns([3.2, 1.4], vertical_alignment="bottom")
            with csv_col1:
                uploaded_csv = st.file_uploader(
                    "Import processes from CSV (PID, Arrival Time, Burst Time, Priority)",
                    type=["csv"],
                    help="Upload a CSV with columns: PID, Arrival Time, Burst Time, Priority (Priority is optional and defaults to 1).",
                )
            with csv_col2:
                st.download_button(
                    label="Download Sample CSV",
                    data=SAMPLE_CSV,
                    file_name="sample_processes.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            if uploaded_csv is not None:
                raw_bytes = uploaded_csv.getvalue()
                file_sig = (uploaded_csv.name, len(raw_bytes), raw_bytes)
                if st.session_state.last_uploaded_sig != file_sig:
                    st.session_state.last_uploaded_sig = file_sig
                    start_uid = st.session_state.next_uid
                    parsed_procs, parse_error = _parse_csv_processes(raw_bytes, start_uid)
                    if parse_error:
                        st.session_state.csv_status = ("error", parse_error)
                    else:
                        st.session_state.processes = parsed_procs
                        st.session_state.next_uid = start_uid + len(parsed_procs)
                        st.session_state.next_pid_num = len(parsed_procs) + 1
                        st.session_state.simulation_result = None
                        st.session_state.csv_status = (
                            "success",
                            f"Loaded {len(parsed_procs)} process(es) from '{uploaded_csv.name}'.",
                        )
                    st.rerun()
            else:
                st.session_state.last_uploaded_sig = None

            if st.session_state.csv_status is not None:
                status_kind, status_msg = st.session_state.csv_status
                if status_kind == "error":
                    st.error(status_msg)
                else:
                    st.success(status_msg)

            st.divider()

            # Process Row Headers
            hdr_pid, hdr_at, hdr_bt, hdr_pr, hdr_act = st.columns([2, 2, 2, 2, 1.2])
            hdr_pid.markdown("**Process ID**")
            hdr_at.markdown("**Arrival Time (AT)**")
            hdr_bt.markdown("**Burst Time (BT)**")
            hdr_pr.markdown("**Priority**")
            hdr_act.markdown("**Remove**")

            updated_processes = []
            remove_index = None

            for idx, proc in enumerate(st.session_state.processes):
                uid = proc["uid"]
                c_pid, c_at, c_bt, c_pr, c_act = st.columns([2, 2, 2, 2, 1.2])

                pid_val = c_pid.text_input(
                    f"PID {uid}",
                    value=proc["pid"],
                    key=f"pid_input_{uid}",
                    label_visibility="collapsed",
                )
                at_val = c_at.number_input(
                    f"AT {uid}",
                    min_value=0,
                    max_value=1000,
                    value=int(proc["arrival_time"]),
                    step=1,
                    key=f"at_input_{uid}",
                    label_visibility="collapsed",
                )
                bt_val = c_bt.number_input(
                    f"BT {uid}",
                    min_value=1,
                    max_value=1000,
                    value=int(proc["burst_time"]),
                    step=1,
                    key=f"bt_input_{uid}",
                    label_visibility="collapsed",
                )
                pr_val = c_pr.number_input(
                    f"PR {uid}",
                    min_value=0,
                    max_value=100,
                    value=int(proc["priority"]),
                    step=1,
                    key=f"pr_input_{uid}",
                    label_visibility="collapsed",
                )

                if c_act.button(
                    "Remove",
                    key=f"remove_btn_{uid}",
                    disabled=len(st.session_state.processes) <= 1,
                    use_container_width=True,
                ):
                    remove_index = idx

                updated_processes.append(
                    {
                        "uid": uid,
                        "pid": pid_val,
                        "arrival_time": int(at_val),
                        "burst_time": int(bt_val),
                        "priority": int(pr_val),
                    }
                )

            st.session_state.processes = updated_processes

            if remove_index is not None:
                _remove_process(remove_index)
                st.rerun()

            st.divider()

            # Action Buttons Placed Directly Below Process Entry Blocks
            btn_col1, btn_col2, btn_col3, btn_col4 = st.columns([1.3, 1.3, 1.8, 1.3])
            with btn_col1:
                if st.button("Add Process", use_container_width=True):
                    _add_process()
                    st.rerun()
            with btn_col2:
                if st.button(
                    "Remove Last",
                    disabled=len(st.session_state.processes) <= 1,
                    use_container_width=True,
                ):
                    _remove_last_process()
                    st.rerun()
            with btn_col3:
                run_clicked = st.button(
                    "Run Simulation",
                    type="primary",
                    use_container_width=True,
                )
            with btn_col4:
                reset_clicked = st.button(
                    "Reset",
                    use_container_width=True,
                )

            if reset_clicked:
                _reset_all()
                st.rerun()

        # Execute Simulation when requested
        if run_clicked:
            error_message = _validate_processes(st.session_state.processes)
            if error_message:
                st.error(error_message)
                st.session_state.simulation_result = None
            else:
                gantt_segments, scheduled_procs = run_scheduling_algorithm(
                    selected_algorithm,
                    st.session_state.processes,
                    time_quantum=int(time_quantum),
                )
                results_df, summary, formula_steps = calculate_metrics(
                    scheduled_procs, gantt_segments
                )
                st.session_state.simulation_result = {
                    "algorithm": selected_algorithm,
                    "time_quantum": int(time_quantum),
                    "gantt_segments": gantt_segments,
                    "results_df": results_df,
                    "summary": summary,
                    "formula_steps": formula_steps,
                }

        # 3. Results Section
        result = st.session_state.simulation_result
        if result is None:
            st.info(
                "Enter or upload your processes above, select a scheduling algorithm, "
                "and click **Run Simulation** to generate the Gantt chart, metrics table, "
                "comparison graphs, and formula calculations."
            )
            return

        summary = result["summary"]
        results_df = result["results_df"]
        gantt_segments = result["gantt_segments"]
        formula_steps = result["formula_steps"]

        subtitle = f"{result['algorithm']}"
        if result["algorithm"] == "Round Robin":
            subtitle += f" (Time Quantum = {result['time_quantum']})"

        st.divider()
        st.header(f"Simulation Results — {subtitle}")

        # Key Performance Metrics
        with st.container(border=True):
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Avg Waiting Time", f"{summary['avg_wt']:.2f} units")
            m2.metric("Avg Turnaround Time", f"{summary['avg_tat']:.2f} units")
            m3.metric("Avg Response Time", f"{summary['avg_rt']:.2f} units")
            m4.metric("CPU Utilization", f"{summary['cpu_utilization']:.2f}%")
            m5.metric("Throughput", f"{summary['throughput']:.4f} / unit")

        # Gantt Chart
        with st.container(border=True):
            gantt_fig = create_gantt_chart(gantt_segments)
            st.plotly_chart(gantt_fig, use_container_width=True)

        # Process Results Table
        with st.container(border=True):
            st.subheader("Process Metrics Table")
            st.dataframe(results_df, use_container_width=True, hide_index=True)

        # Comparison Graphs
        with st.container(border=True):
            st.subheader("Performance Comparison Graphs")
            g_col1, g_col2 = st.columns(2)
            with g_col1:
                wt_fig = create_waiting_time_chart(results_df, summary["avg_wt"])
                st.plotly_chart(wt_fig, use_container_width=True)
            with g_col2:
                tat_fig = create_turnaround_time_chart(results_df, summary["avg_tat"])
                st.plotly_chart(tat_fig, use_container_width=True)

        # Formulas & Step-by-Step Actual Calculations
        with st.container(border=True):
            st.subheader("Formulas & Step-by-Step Calculations")

            f_col1, f_col2, f_col3 = st.columns(3)
            with f_col1:
                st.markdown("**Turnaround Time (TAT)**")
                st.latex(r"\text{TAT} = \text{CT} - \text{AT}")
            with f_col2:
                st.markdown("**Waiting Time (WT)**")
                st.latex(r"\text{WT} = \text{TAT} - \text{BT}")
            with f_col3:
                st.markdown("**Response Time (RT)**")
                st.latex(r"\text{RT} = \text{First Start Time} - \text{AT}")

            tab_per_proc, tab_overall = st.tabs(
                ["Per-Process Calculations", "Overall Averages & CPU Metrics"]
            )

            with tab_per_proc:
                for step in formula_steps:
                    with st.expander(f"Process {step['pid']} Calculation", expanded=True):
                        c1, c2, c3 = st.columns(3)
                        c1.code(step["tat_calc"], language=None)
                        c2.code(step["wt_calc"], language=None)
                        c3.code(step["rt_calc"], language=None)

            with tab_overall:
                n = summary["process_count"]
                wt_terms = " + ".join(
                    str(x) for x in results_df["Waiting Time (WT)"].tolist()
                )
                tat_terms = " + ".join(
                    str(x) for x in results_df["Turnaround Time (TAT)"].tolist()
                )
                rt_terms = " + ".join(
                    str(x) for x in results_df["Response Time (RT)"].tolist()
                )

                st.markdown("**Average Waiting Time**")
                st.code(
                    f"Avg WT = ({wt_terms}) / {n} = {summary['total_wt']} / {n} = {summary['avg_wt']:.2f}",
                    language=None,
                )

                st.markdown("**Average Turnaround Time**")
                st.code(
                    f"Avg TAT = ({tat_terms}) / {n} = {summary['total_tat']} / {n} = {summary['avg_tat']:.2f}",
                    language=None,
                )

                st.markdown("**Average Response Time**")
                st.code(
                    f"Avg RT = ({rt_terms}) / {n} = {summary['total_rt']} / {n} = {summary['avg_rt']:.2f}",
                    language=None,
                )

                st.markdown("**CPU Utilization**")
                st.code(
                    f"CPU Utilization = (Total Busy Time / Total Execution Time) × 100 "
                    f"= ({summary['total_busy_time']} / {summary['total_execution_time']}) × 100 "
                    f"= {summary['cpu_utilization']:.2f}%",
                    language=None,
                )

                st.markdown("**Throughput**")
                st.code(
                    f"Throughput = Number of Processes / Total Execution Time "
                    f"= {n} / {summary['total_execution_time']} "
                    f"= {summary['throughput']:.4f} processes/unit time",
                    language=None,
                )


if __name__ == "__main__":
    main()
