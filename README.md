# CPU Scheduling Simulator (Streamlit)

A clean, interactive **CPU Scheduling Simulator** built entirely with **Python, Streamlit, Pandas, and Plotly** for Operating Systems coursework and MCA academic projects. Ready to run locally and deploy directly on **Streamlit Community Cloud**.

---

## Features

- **6 CPU Scheduling Algorithms**
  1. **FCFS** — First-Come, First-Served (Non-Preemptive)
  2. **SJF (Non-Preemptive)** — Shortest Job First
  3. **SRTF (Preemptive)** — Shortest Remaining Time First
  4. **Priority (Non-Preemptive)** — Lower priority number indicates higher priority
  5. **Priority (Preemptive)** — Preemptive priority scheduling
  6. **Round Robin** — Configurable Time Quantum
- **Dynamic Process Management & CSV Import**: Add/remove processes manually, edit Process ID, Arrival Time, Burst Time, and Priority directly, or upload a CSV file (`PID, Arrival Time, Burst Time, Priority`) to populate the input table (with a built-in Sample CSV download).
- **Accurate CPU Idle & Preemption Handling**: Displays idle intervals (`IDLE`) when no process is ready and splits/merges preempted blocks cleanly.
- **Interactive Plotly Visuals**:
  - Visual Gantt Chart with exact timestamps
  - Waiting Time comparison bar chart (with average line)
  - Turnaround Time comparison bar chart (with average line)
- **Complete Metrics & Actual Formula Calculations**:
  - Completion Time (`CT`), Turnaround Time (`TAT = CT - AT`), Waiting Time (`WT = TAT - BT`), and Response Time (`RT = First Start Time - AT`)
  - Average WT, Average TAT, Average RT, CPU Utilization (%), and Throughput
  - Step-by-step arithmetic substitutions using the exact entered values.

---

## Project Structure

```text
cpu-scheduling-simulator/
├── app.py               # Main Streamlit dashboard UI
├── algorithms.py        # All 6 CPU scheduling algorithms
├── calculations.py      # Metrics table, averages, CPU utilization, formulas
├── gantt_chart.py       # Plotly Gantt chart and comparison graphs
├── requirements.txt     # Python dependencies for local & cloud deployment
└── README.md            # Setup and Streamlit Cloud deployment guide
```

---

## 1. Local Installation & Running

### Prerequisites
- Python **3.9 or higher** installed on your system.

### Steps

1. **Clone or download the project folder** and open a terminal inside it:
   ```bash
   cd cpu-scheduling-simulator
   ```

2. **Create and activate a virtual environment** (recommended):
   - **Windows (Command Prompt / PowerShell):**
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

5. Open the local URL shown in your terminal (typically `http://localhost:8501`).

---

## 2. Uploading the Project to GitHub

### Option A: Using Git CLI (Recommended)

1. Sign in to [GitHub](https://github.com) and click **New repository**.
2. Name the repository `cpu-scheduling-simulator`, keep it **Public** (or Private if you connect your GitHub account to Streamlit Cloud), and click **Create repository** (do not initialize with a README).
3. In your local project folder containing the 6 files (`app.py`, `algorithms.py`, `calculations.py`, `gantt_chart.py`, `requirements.txt`, `README.md`), run:
   ```bash
   git init
   git add app.py algorithms.py calculations.py gantt_chart.py requirements.txt README.md
   git commit -m "Initial commit: CPU Scheduling Simulator"
   git branch -M main
   git remote add origin https://github.com/<your-username>/cpu-scheduling-simulator.git
   git push -u origin main
   ```

### Option B: Uploading via GitHub Web Browser

1. Create a new empty repository named `cpu-scheduling-simulator` on GitHub.
2. Click **uploading an existing file** on the empty repository page.
3. Drag and drop these 6 files into the upload box:
   - `app.py`
   - `algorithms.py`
   - `calculations.py`
   - `gantt_chart.py`
   - `requirements.txt`
   - `README.md`
4. Enter a commit message (e.g., `Add CPU Scheduling Simulator files`) and click **Commit changes**.

---

## 3. Deploying on Streamlit Community Cloud

1. Go to [https://share.streamlit.io](https://share.streamlit.io) and sign in with your **GitHub** account.
2. Click **Create app** (or **New app**) in the top-right corner.
3. Choose **Yep, I have an app** (Deploy from an existing GitHub repository).
4. Configure the deployment form:
   - **Repository**: Select `<your-username>/cpu-scheduling-simulator`
   - **Branch**: `main`
   - **Main file path**: Type or select `app.py`
   - **App URL (optional)**: Choose a custom subdomain if desired
5. Click **Deploy!**.
6. Wait 1–2 minutes while Streamlit Community Cloud automatically installs `streamlit`, `pandas`, and `plotly` from `requirements.txt` and launches `app.py`.
7. Share your live `.streamlit.app` link for your project submission or viva demonstration!

---

## Formulas Reference

| Metric | Formula |
| :--- | :--- |
| **Turnaround Time (TAT)** | `CT − AT` |
| **Waiting Time (WT)** | `TAT − BT` |
| **Response Time (RT)** | `First Start Time − AT` |
| **Average Waiting Time** | `(Σ WT) / N` |
| **Average Turnaround Time** | `(Σ TAT) / N` |
| **Average Response Time** | `(Σ RT) / N` |
| **CPU Utilization (%)** | `(Total Busy Time / Total Execution Time) × 100` |
| **Throughput** | `N / Total Execution Time` |

*Note: For Priority Scheduling, a **lower priority number means higher priority** (e.g., Priority `1` runs before Priority `2`).*
