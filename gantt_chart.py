"""
gantt_chart.py
Interactive Plotly visualizations for the CPU Scheduling Simulator:
1. Visual Gantt Chart with exact timestamps and idle-time blocks.
2. Waiting Time comparison bar chart.
3. Turnaround Time comparison bar chart.
"""

from typing import Any, Dict, List
import pandas as pd
import plotly.graph_objects as go

PROCESS_COLORS = [
    "#1D4ED8",  # Deep Cobalt Blue
    "#0F766E",  # Deep Teal
    "#B45309",  # Deep Amber
    "#BE123C",  # Deep Rose
    "#6D28D9",  # Deep Violet
    "#047857",  # Deep Emerald
    "#0E7490",  # Deep Cyan
    "#C2410C",  # Deep Orange
    "#4338CA",  # Deep Indigo
    "#4D7C0F",  # Deep Olive
]

IDLE_COLOR = "#CBD5E1"
DARK_TEXT = "#0F172A"
GRID_COLOR = "#CBD5E1"


def _build_color_map(pids: List[str]) -> Dict[str, str]:
    """Assign a consistent distinct color to each unique process ID."""
    color_map: Dict[str, str] = {"IDLE": IDLE_COLOR}
    unique_pids = [pid for pid in dict.fromkeys(pids) if pid != "IDLE"]
    for index, pid in enumerate(unique_pids):
        color_map[pid] = PROCESS_COLORS[index % len(PROCESS_COLORS)]
    return color_map


def create_gantt_chart(gantt_segments: List[Dict[str, Any]]) -> go.Figure:
    """Create an interactive horizontal Plotly Gantt Chart with dark, legible labels."""
    fig = go.Figure()

    if not gantt_segments:
        return fig

    color_map = _build_color_map([seg["pid"] for seg in gantt_segments])
    shown_in_legend = set()
    timestamps = sorted(
        {seg["start"] for seg in gantt_segments}
        | {seg["end"] for seg in gantt_segments}
    )

    for seg in gantt_segments:
        pid = seg["pid"]
        start = seg["start"]
        end = seg["end"]
        duration = end - start
        is_idle = pid == "IDLE"

        show_legend = pid not in shown_in_legend
        shown_in_legend.add(pid)

        fig.add_trace(
            go.Bar(
                name=pid,
                x=[duration],
                y=["CPU"],
                base=[start],
                orientation="h",
                marker=dict(
                    color=color_map[pid],
                    line=dict(color="#FFFFFF", width=1.5),
                    pattern=dict(shape="/", fgcolor="#64748B") if is_idle else None,
                ),
                text=[f"<b>{pid}</b><br>({start}–{end})"],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(
                    color=DARK_TEXT if is_idle else "#FFFFFF",
                    size=13,
                ),
                hovertemplate=(
                    f"<b>{pid}</b><br>"
                    f"Start Time: {start}<br>"
                    f"End Time: {end}<br>"
                    f"Duration: {duration} unit(s)"
                    "<extra></extra>"
                ),
                showlegend=show_legend,
                legendgroup=pid,
                width=0.58,
            )
        )

    fig.update_layout(
        title=dict(
            text="<b>CPU Execution Gantt Chart</b>",
            font=dict(color=DARK_TEXT, size=16),
            x=0.01,
        ),
        font=dict(color=DARK_TEXT, size=13),
        barmode="overlay",
        height=270,
        margin=dict(l=55, r=30, t=65, b=60),
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        xaxis=dict(
            title=dict(text="<b>Time (units)</b>", font=dict(color=DARK_TEXT, size=13)),
            tickmode="array",
            tickvals=timestamps,
            ticktext=[str(t) for t in timestamps],
            tickfont=dict(color=DARK_TEXT, size=12),
            showgrid=True,
            gridcolor=GRID_COLOR,
            zeroline=True,
            zerolinecolor="#475569",
            range=[0, max(timestamps)],
        ),
        yaxis=dict(
            tickfont=dict(color=DARK_TEXT, size=13),
            showgrid=False,
            fixedrange=True,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="right",
            x=1,
            font=dict(color=DARK_TEXT, size=12),
        ),
    )

    return fig


def create_waiting_time_chart(
    results_df: pd.DataFrame, avg_wt: float
) -> go.Figure:
    """Create a Plotly bar chart comparing Waiting Time across processes."""
    color_map = _build_color_map(results_df["Process ID"].tolist())
    bar_colors = [color_map[pid] for pid in results_df["Process ID"]]

    fig = go.Figure(
        data=[
            go.Bar(
                x=results_df["Process ID"],
                y=results_df["Waiting Time (WT)"],
                marker_color=bar_colors,
                text=results_df["Waiting Time (WT)"],
                textposition="outside",
                textfont=dict(color=DARK_TEXT, size=13),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Waiting Time: %{y} unit(s)"
                    "<extra></extra>"
                ),
            )
        ]
    )

    fig.add_hline(
        y=avg_wt,
        line_dash="dash",
        line_color=DARK_TEXT,
        line_width=2,
        annotation_text=f"<b>Avg WT = {avg_wt:.2f}</b>",
        annotation_position="top right",
        annotation_font=dict(color=DARK_TEXT, size=12),
    )

    max_y = max(results_df["Waiting Time (WT)"].max(), avg_wt, 1)
    fig.update_layout(
        title=dict(
            text="<b>Waiting Time Comparison</b>",
            font=dict(color=DARK_TEXT, size=15),
            x=0.02,
        ),
        font=dict(color=DARK_TEXT, size=13),
        xaxis=dict(
            title=dict(text="<b>Process ID</b>", font=dict(color=DARK_TEXT, size=13)),
            tickfont=dict(color=DARK_TEXT, size=12),
        ),
        yaxis=dict(
            title=dict(text="<b>Waiting Time (units)</b>", font=dict(color=DARK_TEXT, size=13)),
            tickfont=dict(color=DARK_TEXT, size=12),
            range=[0, max_y * 1.25],
            gridcolor=GRID_COLOR,
        ),
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        height=370,
        margin=dict(l=55, r=25, t=60, b=50),
        showlegend=False,
    )

    return fig


def create_turnaround_time_chart(
    results_df: pd.DataFrame, avg_tat: float
) -> go.Figure:
    """Create a Plotly bar chart comparing Turnaround Time across processes."""
    color_map = _build_color_map(results_df["Process ID"].tolist())
    bar_colors = [color_map[pid] for pid in results_df["Process ID"]]

    fig = go.Figure(
        data=[
            go.Bar(
                x=results_df["Process ID"],
                y=results_df["Turnaround Time (TAT)"],
                marker_color=bar_colors,
                text=results_df["Turnaround Time (TAT)"],
                textposition="outside",
                textfont=dict(color=DARK_TEXT, size=13),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Turnaround Time: %{y} unit(s)"
                    "<extra></extra>"
                ),
            )
        ]
    )

    fig.add_hline(
        y=avg_tat,
        line_dash="dash",
        line_color=DARK_TEXT,
        line_width=2,
        annotation_text=f"<b>Avg TAT = {avg_tat:.2f}</b>",
        annotation_position="top right",
        annotation_font=dict(color=DARK_TEXT, size=12),
    )

    max_y = max(results_df["Turnaround Time (TAT)"].max(), avg_tat, 1)
    fig.update_layout(
        title=dict(
            text="<b>Turnaround Time Comparison</b>",
            font=dict(color=DARK_TEXT, size=15),
            x=0.02,
        ),
        font=dict(color=DARK_TEXT, size=13),
        xaxis=dict(
            title=dict(text="<b>Process ID</b>", font=dict(color=DARK_TEXT, size=13)),
            tickfont=dict(color=DARK_TEXT, size=12),
        ),
        yaxis=dict(
            title=dict(text="<b>Turnaround Time (units)</b>", font=dict(color=DARK_TEXT, size=13)),
            tickfont=dict(color=DARK_TEXT, size=12),
            range=[0, max_y * 1.25],
            gridcolor=GRID_COLOR,
        ),
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        height=370,
        margin=dict(l=55, r=25, t=60, b=50),
        showlegend=False,
    )

    return fig
