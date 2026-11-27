
import json
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from modules.scheduling import (
    fcfs,
    sjf_non_preemptive,
    srtf,
    round_robin,
    priority_scheduling,
)

from modules.memory import (
    fixed_partition_allocation,
    variable_partition_allocation,
)

from modules.deadlock import (
    bankers_algorithm,
    request_resources,
    detect_deadlock,
)

from modules.disk_scheduling import (
    fcfs as disk_fcfs,
    sstf,
    scan,
    c_scan,
    look,
    c_look,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="OS Resource Management Simulator",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM STYLING
# ============================================================

st.markdown(
    """
    <style>

    .main-header {
        font-size: 2.15rem;
        font-weight: 750;
        margin-bottom: 0.15rem;
    }

    .sub-header {
        color: #8b949e;
        margin-bottom: 1.5rem;
    }

    .module-card {
        padding: 20px;
        border: 1px solid rgba(128,128,128,0.3);
        border-radius: 12px;
        min-height: 155px;
        margin-bottom: 12px;
        background: rgba(128,128,128,0.04);
    }

    .module-card h3 {
        margin-top: 0;
        font-size: 19px;
    }

    .module-card p {
        color: #888888;
        font-size: 14px;
    }

    div[data-testid="stMetric"] {
        background: rgba(128,128,128,0.08);
        border: 1px solid rgba(128,128,128,0.18);
        padding: 15px;
        border-radius: 12px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid rgba(128,128,128,0.2);
        border-radius: 10px;
        overflow: hidden;
    }

    div[data-testid="stExpander"] {
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_STATE = {
    "simulation_history": [],
    "cpu_result": None,
    "memory_result": None,
    "memory_mode": None,
    "deadlock_result": None,
    "disk_result": None,
}

for key, value in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# COMMON HELPER FUNCTIONS
# ============================================================

def save_history(category, algorithm, result, metrics):
    """Save a completed simulation in the current session."""

    st.session_state["simulation_history"].append(
        {
            "timestamp": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "category": category,
            "algorithm": algorithm,
            "metrics": metrics or {},
            "result": result,
        }
    )


def safe_json(data):
    return json.dumps(data, indent=2, default=str)


def parse_size_list(raw_value, field_name):
    """Parse comma-separated positive integers."""

    try:
        values = [
            int(item.strip())
            for item in raw_value.split(",")
            if item.strip()
        ]
    except ValueError:
        raise ValueError(
            f"{field_name} must contain whole numbers."
        )

    if not values:
        raise ValueError(
            f"Enter at least one value for {field_name}."
        )

    if any(value <= 0 for value in values):
        raise ValueError(
            f"{field_name} must contain positive numbers."
        )

    return values


def parse_vector(raw_value, field_name):
    """Parse a comma-separated vector."""

    try:
        values = [
            int(item.strip())
            for item in raw_value.split(",")
            if item.strip()
        ]
    except ValueError:
        raise ValueError(
            f"{field_name} must contain whole numbers."
        )

    if not values:
        raise ValueError(
            f"Enter at least one value for {field_name}."
        )

    if any(value < 0 for value in values):
        raise ValueError(
            f"{field_name} cannot contain negative values."
        )

    return values


def parse_matrix(raw_value, field_name):
    """Parse matrices using semicolons between rows."""

    rows = []

    try:
        for line in raw_value.strip().split(";"):
            if line.strip():
                rows.append(
                    [
                        int(item.strip())
                        for item in line.split(",")
                        if item.strip()
                    ]
                )
    except ValueError:
        raise ValueError(
            f"{field_name} must contain whole numbers."
        )

    if not rows:
        raise ValueError(
            f"Enter at least one row for {field_name}."
        )

    if any(not row for row in rows):
        raise ValueError(
            f"{field_name} contains an empty row."
        )

    width = len(rows[0])

    if any(len(row) != width for row in rows):
        raise ValueError(
            f"Every row in {field_name} must have the same number of columns."
        )

    if any(value < 0 for row in rows for value in row):
        raise ValueError(
            f"{field_name} cannot contain negative values."
        )

    return rows


def parse_processes(raw_value):
    """
    Parse processes:
    PID, arrival, burst, priority
    """

    processes = []

    for line_number, line in enumerate(
        raw_value.strip().splitlines(),
        start=1,
    ):

        if not line.strip():
            continue

        parts = [
            part.strip()
            for part in line.split(",")
        ]

        if len(parts) not in (3, 4):
            raise ValueError(
                f"Line {line_number}: use PID, arrival, burst, priority."
            )

        pid = parts[0]

        if not pid:
            raise ValueError(
                f"Line {line_number}: process ID cannot be empty."
            )

        try:
            arrival = int(parts[1])
            burst = int(parts[2])
            priority = int(parts[3]) if len(parts) == 4 else 1
        except ValueError:
            raise ValueError(
                f"Line {line_number}: values must be integers."
            )

        if arrival < 0 or burst <= 0 or priority < 0:
            raise ValueError(
                f"Line {line_number}: invalid process values."
            )

        processes.append(
            {
                "pid": pid,
                "arrival": arrival,
                "burst": burst,
                "priority": priority,
            }
        )

    if not processes:
        raise ValueError(
            "Enter at least one process."
        )

    ids = [
        process["pid"]
        for process in processes
    ]

    if len(ids) != len(set(ids)):
        raise ValueError(
            "Process IDs must be unique."
        )

    return processes


def read_editor_values(dataframe, column, field_name):
    """Read positive integer values from an editable table."""

    values = []

    for value in dataframe[column]:

        if pd.isna(value):
            continue

        number = float(value)

        if not number.is_integer():
            raise ValueError(
                f"{field_name} must contain whole numbers."
            )

        number = int(number)

        if number <= 0:
            raise ValueError(
                f"{field_name} must contain positive numbers."
            )

        values.append(number)

    if not values:
        raise ValueError(
            f"Enter at least one value for {field_name}."
        )

    return values


def read_cpu_editor(dataframe, algorithm):
    """Convert the CPU input table into backend process data."""

    processes = []

    for _, row in dataframe.iterrows():

        pid = row["Process ID"]
        arrival = row["Arrival Time"]
        burst = row["Burst Time"]
        priority = row["Priority"]

        if (
            pd.isna(pid)
            and pd.isna(arrival)
            and pd.isna(burst)
        ):
            continue

        if pd.isna(pid) or not str(pid).strip():
            raise ValueError(
                "Every process must have a Process ID."
            )

        if pd.isna(arrival) or pd.isna(burst):
            raise ValueError(
                "Arrival Time and Burst Time cannot be empty."
            )

        arrival = float(arrival)
        burst = float(burst)

        if not arrival.is_integer() or not burst.is_integer():
            raise ValueError(
                "Arrival and Burst Times must be whole numbers."
            )

        arrival = int(arrival)
        burst = int(burst)

        if arrival < 0 or burst <= 0:
            raise ValueError(
                "Arrival Time must be non-negative and Burst Time must be positive."
            )

        process = {
            "pid": str(pid).strip(),
            "arrival": arrival,
            "burst": burst,
        }

        if algorithm in [
            "Priority (Non-Preemptive)",
            "Priority (Preemptive)",
        ]:

            if pd.isna(priority):
                raise ValueError(
                    "Priority cannot be empty."
                )

            priority = float(priority)

            if not priority.is_integer() or priority < 0:
                raise ValueError(
                    "Priority must be a non-negative whole number."
                )

            process["priority"] = int(priority)

        processes.append(process)

    if not processes:
        raise ValueError(
            "Please enter at least one process."
        )

    ids = [
        process["pid"]
        for process in processes
    ]

    if len(ids) != len(set(ids)):
        raise ValueError(
            "Process IDs must be unique."
        )

    return processes


# ============================================================
# COMMON DISPLAY FUNCTIONS
# ============================================================

def show_metric_cards(metrics, preferred=None):
    """Display module metrics in dashboard cards."""

    if not isinstance(metrics, dict):
        return

    preferred = preferred or list(metrics.keys())

    visible = []

    for key in preferred:

        if key not in metrics:
            continue

        value = metrics[key]

        if value is None:
            continue

        if isinstance(value, (int, float, str)):
            visible.append((key, value))

    if not visible:
        visible = [
            (key, value)
            for key, value in metrics.items()
            if isinstance(value, (int, float, str))
            and value is not None
        ]

    if not visible:
        return

    columns = st.columns(
        min(4, len(visible))
    )

    for index, (key, value) in enumerate(visible):

        label = key.replace("_", " ").title()

        columns[index % len(columns)].metric(
            label,
            value,
        )


def display_gantt_chart(gantt):
    """Display CPU Gantt chart."""

    if not gantt:
        st.info(
            "No Gantt chart data available."
        )
        return

    fig = go.Figure()

    for segment in gantt:

        start = segment.get("start", 0)
        end = segment.get("end", start)
        pid = segment.get("pid", "Idle")

        fig.add_trace(
            go.Bar(
                x=[end - start],
                y=[pid],
                base=[start],
                orientation="h",
                name=str(pid),
                text=[
                    f"{pid}<br>{start}–{end}"
                ],
                textposition="inside",
                hovertemplate=(
                    f"Process: {pid}<br>"
                    f"Start: {start}<br>"
                    f"End: {end}<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title="CPU Scheduling Gantt Chart",
        barmode="overlay",
        xaxis_title="CPU Time",
        yaxis_title="Process",
        height=380,
        showlegend=False,
        template="plotly_white",
        margin=dict(l=20, r=20, t=55, b=35),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def display_memory_results(result, memory_mode):
    """Display memory allocation results."""

    st.subheader("Simulation Results")

    metrics = result.get("metrics", {})

    show_metric_cards(
        metrics,
        [
            "total_memory",
            "allocated_memory",
            "allocated_process_memory",
            "used_partition_memory",
            "free_memory",
            "largest_free_block",
            "internal_fragmentation",
            "external_fragmentation",
            "allocation_success",
            "allocation_failure",
            "utilization_percent",
        ],
    )

    allocations = result.get("allocations", [])

    if allocations:

        st.markdown("#### Process Allocation Table")

        st.dataframe(
            pd.DataFrame(allocations),
            use_container_width=True,
            hide_index=True,
        )

    if (
        memory_mode == "Variable Partition"
        and result.get("free_blocks") is not None
    ):

        st.markdown("#### Remaining Free Blocks")

        st.write(result["free_blocks"])

    st.markdown("#### Memory Utilization")

    total = metrics.get("total_memory", 0)

    used = metrics.get(
        "allocated_memory",
        metrics.get("used_partition_memory", 0),
    )

    free = metrics.get("free_memory", 0)

    if total and total > 0:

        fig = go.Figure(
            data=[
                go.Pie(
                    labels=["Used", "Free"],
                    values=[
                        max(0, used),
                        max(0, free),
                    ],
                    hole=0.55,
                )
            ]
        )

        fig.update_layout(
            title="Memory Usage Distribution",
            height=350,
            margin=dict(t=45, b=20, l=20, r=20),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    with st.expander("View Complete Allocation Result"):
        st.json(result)


# ============================================================
# DASHBOARD PAGE
# ============================================================

def dashboard_page():

    st.markdown(
        '<div class="main-header">⚙️ OS Resource Management Simulator</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="sub-header">'
        'An interactive platform for simulating and analysing '
        'operating system resource-management algorithms.'
        '</div>',
        unsafe_allow_html=True,
    )

    history = st.session_state["simulation_history"]

    st.subheader("System Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Simulations",
        len(history),
    )

    col2.metric(
        "CPU Runs",
        sum(
            item["category"] == "CPU Scheduling"
            for item in history
        ),
    )

    col3.metric(
        "Memory Runs",
        sum(
            item["category"] == "Memory Management"
            for item in history
        ),
    )

    col4.metric(
        "Disk Runs",
        sum(
            item["category"] == "Disk Scheduling"
            for item in history
        ),
    )

    st.divider()

    st.subheader("Resource Management Modules")

    cards = [
        (
            "🖥️ CPU Scheduling",
            "Simulate FCFS, SJF, SRTF, Round Robin and Priority scheduling.",
        ),
        (
            "💾 Memory Management",
            "Explore fixed and variable partition allocation strategies.",
        ),
        (
            "🔒 Deadlock Management",
            "Analyse safe states, resource requests and deadlock detection.",
        ),
        (
            "💿 Disk Scheduling",
            "Compare FCFS, SSTF, SCAN, C-SCAN, LOOK and C-LOOK.",
        ),
        (
            "📊 Performance Analysis",
            "Compare results and review simulation performance.",
        ),
        (
            "📄 Reports",
            "Generate and download simulation reports.",
        ),
    ]

    for start in range(0, len(cards), 3):

        columns = st.columns(3)

        for column, (title, description) in zip(
            columns,
            cards[start:start + 3],
        ):

            with column:

                st.markdown(
                    f"""
                    <div class="module-card">
                        <h3>{title}</h3>
                        <p>{description}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.divider()

    st.subheader("Project Information")

    st.write(
        """
        This application provides an interactive environment
        for understanding how operating systems manage their resources.

        **Main objectives:**

        - Simulate operating system resource-management algorithms.
        - Compare algorithm performance using calculated metrics.
        - Visualize results through interactive charts.
        - Analyse resource utilization and fragmentation.
        - Maintain simulation history and generate reports.
        """
    )

    if history:

        st.divider()

        st.subheader("Recent Simulations")

        recent = [
            {
                "Time": item["timestamp"],
                "Module": item["category"],
                "Algorithm": item["algorithm"],
            }
            for item in history[-5:][::-1]
        ]

        st.dataframe(
            pd.DataFrame(recent),
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# CPU SCHEDULING PAGE
# ============================================================

def cpu_scheduling_page():

    st.title("🖥️ CPU Scheduling")

    st.write(
        "Simulate and compare CPU scheduling algorithms."
    )

    st.divider()

    st.subheader("1. Select Scheduling Algorithm")

    col1, col2 = st.columns(2)

    with col1:

        algorithm = st.selectbox(
            "Choose Algorithm",
            [
                "FCFS",
                "SJF (Non-Preemptive)",
                "SRTF",
                "Round Robin",
                "Priority (Non-Preemptive)",
                "Priority (Preemptive)",
            ],
            key="cpu_algorithm",
        )

    with col2:

        quantum = 2

        if algorithm == "Round Robin":

            quantum = st.number_input(
                "Time Quantum",
                min_value=1,
                value=2,
                step=1,
            )

        else:

            st.info(
                "Priority scheduling: lower number means higher priority."
            )

    st.divider()

    st.subheader("2. Enter Process Details")

    default_processes = pd.DataFrame(
        [
            {
                "Process ID": "P1",
                "Arrival Time": 0,
                "Burst Time": 5,
                "Priority": 2,
            },
            {
                "Process ID": "P2",
                "Arrival Time": 1,
                "Burst Time": 3,
                "Priority": 1,
            },
            {
                "Process ID": "P3",
                "Arrival Time": 2,
                "Burst Time": 4,
                "Priority": 3,
            },
            {
                "Process ID": "P4",
                "Arrival Time": 3,
                "Burst Time": 2,
                "Priority": 2,
            },
        ]
    )

    edited_processes = st.data_editor(
        default_processes,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Process ID": st.column_config.TextColumn(
                "Process ID",
                required=True,
            ),
            "Arrival Time": st.column_config.NumberColumn(
                "Arrival Time",
                min_value=0,
                step=1,
                required=True,
            ),
            "Burst Time": st.column_config.NumberColumn(
                "Burst Time",
                min_value=1,
                step=1,
                required=True,
            ),
            "Priority": st.column_config.NumberColumn(
                "Priority",
                min_value=0,
                step=1,
            ),
        },
        key="cpu_process_editor",
    )

    st.caption(
        "Add or remove rows to change the number of processes."
    )

    st.divider()

    if st.button(
        "▶ Run CPU Scheduling Simulation",
        type="primary",
        use_container_width=True,
    ):

        try:

            processes = read_cpu_editor(
                edited_processes,
                algorithm,
            )

            if algorithm == "FCFS":

                result = fcfs(processes)

            elif algorithm == "SJF (Non-Preemptive)":

                result = sjf_non_preemptive(processes)

            elif algorithm == "SRTF":

                result = srtf(processes)

            elif algorithm == "Round Robin":

                result = round_robin(
                    processes,
                    int(quantum),
                )

            elif algorithm == "Priority (Non-Preemptive)":

                result = priority_scheduling(
                    processes,
                    preemptive=False,
                )

            else:

                result = priority_scheduling(
                    processes,
                    preemptive=True,
                )

            st.session_state["cpu_result"] = result

            save_history(
                "CPU Scheduling",
                algorithm,
                result,
                result.get("averages", {}),
            )

        except Exception as error:

            st.error(
                f"Simulation Error: {error}"
            )

    result = st.session_state.get("cpu_result")

    if result:

        st.divider()

        st.subheader("3. Simulation Results")

        st.success(
            f"{result.get('algorithm', algorithm)} simulation completed successfully."
        )

        show_metric_cards(
            result.get("averages", {}),
            [
                "average_waiting_time",
                "average_turnaround_time",
                "average_response_time",
                "throughput",
                "total_execution_time",
            ],
        )

        st.divider()

        st.subheader("4. Gantt Chart")

        display_gantt_chart(
            result.get("gantt", [])
        )

        st.divider()

        st.subheader("5. Process Performance Details")

        if result.get("processes"):

            st.dataframe(
                pd.DataFrame(result["processes"]),
                use_container_width=True,
                hide_index=True,
            )

        st.divider()

        st.subheader("6. Algorithm Summary")

        st.write(
            f"**Selected Algorithm:** {result.get('algorithm')}"
        )

        st.write(
            f"**Number of Processes:** {len(result.get('processes', []))}"
        )

        st.write(
            "**Total CPU Execution Time:** "
            f"{result.get('averages', {}).get('total_execution_time')}"
        )

        with st.expander("View Complete Simulation Data"):
            st.json(result)


# ============================================================
# MEMORY MANAGEMENT PAGE
# ============================================================

def memory_management_page():

    st.title("💾 Memory Management")

    st.write(
        "Simulate memory allocation strategies and analyse memory utilization and fragmentation."
    )

    st.divider()

    st.subheader("1. Memory Configuration")

    col1, col2 = st.columns(2)

    with col1:

        memory_mode = st.selectbox(
            "Memory Management Technique",
            [
                "Fixed Partition",
                "Variable Partition",
            ],
            key="memory_mode_selector",
        )

    with col2:

        memory_algorithm = st.selectbox(
            "Allocation Algorithm",
            [
                "First Fit",
                "Best Fit",
                "Worst Fit",
            ],
            key="memory_algorithm_selector",
        )

    st.divider()

    if memory_mode == "Fixed Partition":

        st.subheader("2. Memory Block Details")

        default_blocks = pd.DataFrame(
            {
                "Block ID": ["B1", "B2", "B3", "B4", "B5"],
                "Block Size": [100, 500, 200, 300, 600],
            }
        )

        edited_blocks = st.data_editor(
            default_blocks,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Block ID": st.column_config.TextColumn(
                    "Block ID",
                    required=True,
                ),
                "Block Size": st.column_config.NumberColumn(
                    "Block Size",
                    min_value=1,
                    step=1,
                    required=True,
                ),
            },
            key="memory_block_editor",
        )

    else:

        st.subheader("2. Total Memory Configuration")

        total_memory = st.number_input(
            "Total Available Memory",
            min_value=1,
            value=1000,
            step=100,
            key="variable_total_memory",
        )

    st.divider()

    st.subheader("3. Process Memory Requirements")

    default_processes = pd.DataFrame(
        {
            "Process ID": ["P1", "P2", "P3", "P4"],
            "Process Size": (
                [212, 417, 112, 426]
                if memory_mode == "Fixed Partition"
                else [200, 300, 100, 250]
            ),
        }
    )

    edited_processes = st.data_editor(
        default_processes,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        column_config={
            "Process ID": st.column_config.TextColumn(
                "Process ID",
                required=True,
            ),
            "Process Size": st.column_config.NumberColumn(
                "Process Size",
                min_value=1,
                step=1,
                required=True,
            ),
        },
        key="memory_process_editor",
    )

    st.caption(
        "You can add or remove rows to change memory blocks and processes."
    )

    st.divider()

    run_label = (
        "▶ Run Fixed Partition Allocation"
        if memory_mode == "Fixed Partition"
        else "▶ Run Variable Partition Allocation"
    )

    if st.button(
        run_label,
        type="primary",
        use_container_width=True,
    ):

        try:

            process_sizes = read_editor_values(
                edited_processes,
                "Process Size",
                "Process sizes",
            )

            if memory_mode == "Fixed Partition":

                block_sizes = read_editor_values(
                    edited_blocks,
                    "Block Size",
                    "Memory block sizes",
                )

                result = fixed_partition_allocation(
                    block_sizes,
                    process_sizes,
                    memory_algorithm,
                )

            else:

                result = variable_partition_allocation(
                    int(total_memory),
                    process_sizes,
                    memory_algorithm,
                )

            st.session_state["memory_result"] = result

            st.session_state["memory_mode"] = memory_mode

            save_history(
                "Memory Management",
                f"{memory_mode} - {memory_algorithm}",
                result,
                result.get("metrics", {}),
            )

        except Exception as error:

            st.error(
                f"Simulation Error: {error}"
            )

    result = st.session_state.get("memory_result")

    if (
        result is not None
        and st.session_state.get("memory_mode") == memory_mode
    ):

        st.divider()

        display_memory_results(
            result,
            memory_mode,
        )


# ============================================================
# DEADLOCK MANAGEMENT PAGE
# ============================================================

def deadlock_management_page():

    st.title("🔒 Deadlock Management")

    st.write(
        "Analyse safe states, evaluate resource requests and detect deadlocks."
    )

    st.divider()

    operation = st.selectbox(
        "Select Operation",
        [
            "Banker's Algorithm - Safety Check",
            "Resource Request Algorithm",
            "Deadlock Detection",
        ],
    )

    if operation == "Banker's Algorithm - Safety Check":

        st.subheader("1. Resource Configuration")

        available_input = st.text_input(
            "Available Resources",
            "3, 3, 2",
            key="bank_available",
        )

        col1, col2 = st.columns(2)

        with col1:

            allocation_input = st.text_area(
                "Allocation Matrix",
                "0, 1, 0; 2, 0, 0; 3, 0, 2; 2, 1, 1; 0, 0, 2",
                key="bank_allocation",
            )

        with col2:

            maximum_input = st.text_area(
                "Maximum Demand Matrix",
                "7, 5, 3; 3, 2, 2; 9, 0, 2; 2, 2, 2; 4, 3, 3",
                key="bank_maximum",
            )

        st.caption(
            "Separate matrix rows with semicolons and columns with commas."
        )

        if st.button(
            "▶ Run Safety Algorithm",
            type="primary",
            use_container_width=True,
        ):

            try:

                available = parse_vector(
                    available_input,
                    "Available resources",
                )

                allocation = parse_matrix(
                    allocation_input,
                    "Allocation matrix",
                )

                maximum = parse_matrix(
                    maximum_input,
                    "Maximum matrix",
                )

                result = bankers_algorithm(
                    available,
                    allocation,
                    maximum,
                )

                st.session_state["deadlock_result"] = result

                st.session_state["deadlock_operation"] = operation

                save_history(
                    "Deadlock Management",
                    operation,
                    result,
                    {},
                )

            except Exception as error:

                st.error(
                    f"Simulation Error: {error}"
                )

    elif operation == "Resource Request Algorithm":

        st.subheader("1. Resource Configuration")

        available_input = st.text_input(
            "Available Resources",
            "3, 3, 2",
            key="request_available",
        )

        col1, col2 = st.columns(2)

        with col1:

            allocation_input = st.text_area(
                "Allocation Matrix",
                "0, 1, 0; 2, 0, 0; 3, 0, 2; 2, 1, 1; 0, 0, 2",
                key="request_allocation",
            )

        with col2:

            maximum_input = st.text_area(
                "Maximum Demand Matrix",
                "7, 5, 3; 3, 2, 2; 9, 0, 2; 2, 2, 2; 4, 3, 3",
                key="request_maximum",
            )

        st.divider()

        st.subheader("2. Resource Request")

        col1, col2 = st.columns(2)

        with col1:

            process_index = st.number_input(
                "Requesting Process Index",
                min_value=0,
                value=1,
                step=1,
            )

        with col2:

            request_input = st.text_input(
                "Resource Request Vector",
                "1, 0, 2",
                key="request_vector",
            )

        if st.button(
            "▶ Evaluate Resource Request",
            type="primary",
            use_container_width=True,
        ):

            try:

                available = parse_vector(
                    available_input,
                    "Available resources",
                )

                allocation = parse_matrix(
                    allocation_input,
                    "Allocation matrix",
                )

                maximum = parse_matrix(
                    maximum_input,
                    "Maximum matrix",
                )

                request = parse_vector(
                    request_input,
                    "Request vector",
                )

                result = request_resources(
                    available,
                    allocation,
                    maximum,
                    int(process_index),
                    request,
                )

                st.session_state["deadlock_result"] = result

                st.session_state["deadlock_operation"] = operation

                save_history(
                    "Deadlock Management",
                    operation,
                    result,
                    {},
                )

            except Exception as error:

                st.error(
                    f"Simulation Error: {error}"
                )

    else:

        st.subheader("1. Deadlock Detection Configuration")

        available_input = st.text_input(
            "Available Resources",
            "0, 0",
            key="detect_available",
        )

        col1, col2 = st.columns(2)

        with col1:

            allocation_input = st.text_area(
                "Allocation Matrix",
                "1, 0; 0, 1",
                key="detect_allocation",
            )

        with col2:

            request_input = st.text_area(
                "Outstanding Request Matrix",
                "0, 1; 1, 0",
                key="detect_request",
            )

        if st.button(
            "▶ Detect Deadlock",
            type="primary",
            use_container_width=True,
        ):

            try:

                available = parse_vector(
                    available_input,
                    "Available resources",
                )

                allocation = parse_matrix(
                    allocation_input,
                    "Allocation matrix",
                )

                request_matrix = parse_matrix(
                    request_input,
                    "Request matrix",
                )

                result = detect_deadlock(
                    available,
                    allocation,
                    request_matrix,
                )

                st.session_state["deadlock_result"] = result

                st.session_state["deadlock_operation"] = operation

                save_history(
                    "Deadlock Management",
                    operation,
                    result,
                    {},
                )

            except Exception as error:

                st.error(
                    f"Simulation Error: {error}"
                )

    result = st.session_state.get("deadlock_result")

    if (
        result
        and st.session_state.get("deadlock_operation") == operation
    ):

        st.divider()

        st.subheader("3. Deadlock Analysis Results")

        if "safe" in result:

            if result["safe"]:

                st.success(
                    "The system is in a SAFE state."
                )

            else:

                st.error(
                    "The system is in an UNSAFE state."
                )

            if result.get("safe_sequence"):

                st.markdown("#### Safe Sequence")

                st.success(
                    " → ".join(result["safe_sequence"])
                )

            if result.get("need") is not None:

                st.markdown("#### Need Matrix")

                st.dataframe(
                    pd.DataFrame(result["need"]),
                    use_container_width=True,
                )

        elif "granted" in result:

            if result["granted"]:

                st.success(
                    "Resource request granted."
                )

                st.write(
                    "**Safe Sequence:**",
                    " → ".join(
                        result.get("safe_sequence", [])
                    ),
                )

                st.write(
                    "**New Available Resources:**",
                    result.get("new_available"),
                )

                st.markdown("#### Updated Allocation Matrix")

                st.dataframe(
                    pd.DataFrame(
                        result.get("new_allocation", [])
                    ),
                    use_container_width=True,
                )

            else:

                st.warning(
                    "Resource request not granted."
                )

            st.write(
                result.get("reason", "")
            )

        else:

            if result.get("deadlock_detected"):

                st.error(
                    "Deadlock detected."
                )

                st.write(
                    "**Deadlocked Processes:**",
                    ", ".join(
                        result.get("deadlocked_processes", [])
                    ),
                )

            else:

                st.success(
                    "No deadlock detected."
                )

        with st.expander("View Complete Deadlock Result"):
            st.json(result)


# ============================================================
# DISK SCHEDULING PAGE
# ============================================================

def disk_scheduling_page():

    st.title("💿 Disk Scheduling")

    st.write(
        "Compare disk head movement using different disk scheduling algorithms."
    )

    st.divider()

    st.subheader("1. Disk Configuration")

    request_input = st.text_input(
        "Disk Request Queue",
        "82, 170, 43, 140, 24, 16, 190",
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        initial_head = st.number_input(
            "Initial Head Position",
            min_value=0,
            value=50,
            step=1,
        )

    with col2:

        disk_size = st.number_input(
            "Disk Size",
            min_value=1,
            value=200,
            step=10,
        )

    with col3:

        direction = st.selectbox(
            "Initial Direction",
            ["right", "left"],
        )

    st.divider()

    st.subheader("2. Select Disk Scheduling Algorithm")

    algorithm = st.selectbox(
        "Scheduling Algorithm",
        [
            "FCFS",
            "SSTF",
            "SCAN",
            "C-SCAN",
            "LOOK",
            "C-LOOK",
        ],
    )

    if st.button(
        "▶ Run Disk Scheduling",
        type="primary",
        use_container_width=True,
    ):

        try:

            try:

                requests = [
                    int(item.strip())
                    for item in request_input.split(",")
                    if item.strip()
                ]

            except ValueError:

                raise ValueError(
                    "Disk requests must contain whole numbers."
                )

            if not requests:

                raise ValueError(
                    "Enter at least one disk request."
                )

            if any(value < 0 for value in requests):

                raise ValueError(
                    "Disk requests cannot be negative."
                )

            if any(value >= int(disk_size) for value in requests):

                raise ValueError(
                    "Every request must be smaller than disk size."
                )

            if int(initial_head) >= int(disk_size):

                raise ValueError(
                    "Initial head position must be smaller than disk size."
                )

            if algorithm == "FCFS":

                result = disk_fcfs(
                    requests,
                    int(initial_head),
                    int(disk_size),
                )

            elif algorithm == "SSTF":

                result = sstf(
                    requests,
                    int(initial_head),
                    int(disk_size),
                )

            elif algorithm == "SCAN":

                result = scan(
                    requests,
                    int(initial_head),
                    int(disk_size),
                    direction,
                )

            elif algorithm == "C-SCAN":

                result = c_scan(
                    requests,
                    int(initial_head),
                    int(disk_size),
                    direction,
                )

            elif algorithm == "LOOK":

                result = look(
                    requests,
                    int(initial_head),
                    int(disk_size),
                    direction,
                )

            else:

                result = c_look(
                    requests,
                    int(initial_head),
                    int(disk_size),
                    direction,
                )

            st.session_state["disk_result"] = result

            save_history(
                "Disk Scheduling",
                algorithm,
                result,
                {
                    "total_head_movement": result.get(
                        "total_head_movement"
                    ),
                    "seek_operations": result.get(
                        "seek_operations"
                    ),
                },
            )

        except Exception as error:

            st.error(
                f"Simulation Error: {error}"
            )

    result = st.session_state.get("disk_result")

    if result:

        st.divider()

        st.subheader("3. Simulation Results")

        show_metric_cards(
            {
                "total_head_movement": result.get(
                    "total_head_movement"
                ),
                "seek_operations": result.get(
                    "seek_operations"
                ),
                "initial_head": result.get(
                    "initial_head"
                ),
            }
        )

        st.divider()

        st.subheader("4. Disk Head Movement Chart")

        path = result.get("head_path", [])

        if path:

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=list(range(len(path))),
                    y=path,
                    mode="lines+markers+text",
                    text=[
                        str(value)
                        for value in path
                    ],
                    textposition="top center",
                    name="Head Position",
                )
            )

            fig.update_layout(
                title="Disk Head Movement",
                xaxis_title="Movement Step",
                yaxis_title="Track Number",
                height=400,
                template="plotly_white",
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

        st.divider()

        st.subheader("5. Seek Sequence")

        st.write(
            result.get("seek_sequence", [])
        )

        with st.expander("View Complete Disk Result"):
            st.json(result)


# ============================================================
# PERFORMANCE ANALYSIS PAGE
# ============================================================

def performance_analysis_page():

    st.title("📊 Performance Analysis")

    st.write(
        "Compare and analyse the performance of completed simulations."
    )

    history = st.session_state["simulation_history"]

    if not history:

        st.info(
            "No simulations recorded yet. Run a module first."
        )

        return

    st.divider()

    st.subheader("1. Simulation Overview")

    st.metric(
        "Total Recorded Simulations",
        len(history),
    )

    rows = []

    for item in history:

        row = {
            "Timestamp": item["timestamp"],
            "Module": item["category"],
            "Algorithm": item["algorithm"],
        }

        for key, value in (
            item.get("metrics") or {}
        ).items():

            if isinstance(
                value,
                (int, float, str),
            ) or value is None:

                row[
                    key.replace("_", " ").title()
                ] = value

        rows.append(row)

    dataframe = pd.DataFrame(rows)

    st.subheader("2. Simulation Comparison Table")

    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True,
    )

    numeric_columns = [
        column
        for column in dataframe.select_dtypes(
            include="number"
        ).columns
        if dataframe[column].notna().any()
    ]

    if numeric_columns:

        st.divider()

        st.subheader("3. Performance Comparison Chart")

        selected_metric = st.selectbox(
            "Select Metric to Compare",
            numeric_columns,
        )

        chart_data = dataframe[
            ["Algorithm", selected_metric]
        ].dropna()

        if not chart_data.empty:

            fig = go.Figure(
                data=[
                    go.Bar(
                        x=chart_data["Algorithm"],
                        y=chart_data[selected_metric],
                        text=chart_data[selected_metric],
                        textposition="auto",
                    )
                ]
            )

            fig.update_layout(
                title=f"{selected_metric} Across Simulations",
                xaxis_title="Algorithm",
                yaxis_title=selected_metric,
                height=400,
                template="plotly_white",
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    st.divider()

    if st.button(
        "Clear Session History",
        type="secondary",
    ):

        st.session_state["simulation_history"] = []

        st.success(
            "Session history cleared."
        )

        st.rerun()


# ============================================================
# REPORTS PAGE
# ============================================================

def reports_page():

    st.title("📄 Reports")

    st.write(
        "View and download reports of simulations performed during this session."
    )

    history = st.session_state["simulation_history"]

    if not history:

        st.info(
            "No report data available. Run at least one simulation."
        )

        return

    st.divider()

    st.subheader("1. Simulation Report")

    report_rows = []

    for item in history:

        row = {
            "Timestamp": item["timestamp"],
            "Module": item["category"],
            "Algorithm": item["algorithm"],
        }

        for key, value in (
            item.get("metrics") or {}
        ).items():

            row[
                key.replace("_", " ").title()
            ] = value

        report_rows.append(row)

    report_df = pd.DataFrame(report_rows)

    st.dataframe(
        report_df,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = report_df.to_csv(
        index=False
    ).encode("utf-8")

    json_data = safe_json(
        history
    ).encode("utf-8")

    st.divider()

    st.subheader("2. Export Reports")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "⬇ Download CSV Report",
            data=csv_data,
            file_name="os_simulation_report.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with col2:

        st.download_button(
            "⬇ Download JSON Report",
            data=json_data,
            file_name="os_simulation_report.json",
            mime="application/json",
            use_container_width=True,
        )

    st.caption(
        "Reports are based on the current Streamlit session history."
    )


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.title("⚙️ OS Simulator")

    st.caption(
        "Resource Management Dashboard"
    )

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "CPU Scheduling",
            "Memory Management",
            "Deadlock Management",
            "Disk Scheduling",
            "Performance Analysis",
            "Reports",
        ],
        label_visibility="collapsed",
    )

    st.divider()

    st.caption(
        "Operating Systems Capstone Project"
    )

    st.caption(
        "Version 1.0"
    )


# ============================================================
# MAIN PAGE ROUTING
# ============================================================

if page == "Dashboard":

    dashboard_page()

elif page == "CPU Scheduling":

    cpu_scheduling_page()

elif page == "Memory Management":

    memory_management_page()

elif page == "Deadlock Management":

    deadlock_management_page()

elif page == "Disk Scheduling":

    disk_scheduling_page()

elif page == "Performance Analysis":

    performance_analysis_page()

elif page == "Reports":

    reports_page()
