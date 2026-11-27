# OS Resource Management Simulator

An interactive Operating System Resource Management Simulator developed using Python. The project demonstrates fundamental Operating System concepts through a dashboard-based application, allowing users to understand and simulate different resource management techniques.

## Introduction

Operating Systems manage hardware and software resources efficiently to ensure smooth execution of processes. Important responsibilities include CPU scheduling, memory allocation, deadlock handling, and disk scheduling.

The OS Resource Management Simulator is designed to demonstrate these core operating system concepts through an interactive application. It provides a practical way to understand how different resource management algorithms work and how they affect system performance.

## Objectives

- To understand fundamental Operating System resource management concepts.
- To implement CPU scheduling algorithms.
- To simulate memory management techniques.
- To demonstrate deadlock management.
- To implement disk scheduling algorithms.
- To provide an interactive dashboard for exploring OS concepts.
- To analyze and understand resource allocation and scheduling performance.

## Features

- **CPU Scheduling:** Simulates process scheduling techniques.
- **Memory Management:** Demonstrates memory allocation and management.
- **Deadlock Management:** Provides deadlock-related simulation functionality.
- **Disk Scheduling:** Simulates disk scheduling algorithms.
- **Interactive Dashboard:** Provides a user-friendly interface to access the simulator's modules.
- **Testing:** Includes test files for checking individual modules.

## Technologies Used

- Python
- Streamlit (if used for the dashboard)
- Git and GitHub

## Project Structure

```text
OS-Resource-Management-Simulator/
│
├── app.py
├── modules/
│   ├── scheduling.py
│   ├── memory.py
│   ├── deadlock.py
│   └── disk_scheduling.py
│
├── database/
├── services/
├── utils/
├── tests/
├── reports/
├── screenshots/
├── sample_data/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Execution

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/OS-Resource-Management-Simulator.git
```

### 2. Navigate to the Project Directory

```bash
cd OS-Resource-Management-Simulator
```

### 3. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 4. Activate the Virtual Environment

For Ubuntu/Linux:

```bash
source venv/bin/activate
```

For Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

Open the localhost URL displayed in the terminal to access the application.

## Testing

The project includes test files for individual resource management modules, including:

- CPU scheduling
- Memory management
- Deadlock management
- Disk scheduling

## Applications

- Learning fundamental Operating System concepts.
- Understanding CPU and disk scheduling algorithms.
- Exploring memory allocation and deadlock handling.
- Demonstrating practical applications of OS resource management.

## Future Enhancements

- Addition of more scheduling and allocation algorithms.
- Enhanced visualization of resource allocation.
- More comprehensive performance analysis.
- Improved testing and reporting features.

## Conclusion

The OS Resource Management Simulator provides a practical implementation of fundamental Operating System concepts. By integrating different resource management modules into a single application, the project helps users understand how operating systems manage processes and system resources.

## Author

**Aadya Diwan**

B.Tech – Computer Science and Engineering  
K.R. Mangalam University

---

*Developed as an Operating Systems Academic Capstone Project.*
