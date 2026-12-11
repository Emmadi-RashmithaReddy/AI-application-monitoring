# AI-Powered Application Monitoring and Automated Root Cause Analysis System

## 📌 Project Overview

The AI-Powered Application Monitoring and Automated Root Cause Analysis System is a web-based application designed to monitor application performance, detect abnormal behavior, and identify the possible root cause of problems.

Normally, when an application has a problem such as high CPU usage, memory usage, slow response time, or server errors, developers need to manually check different logs and performance metrics.

Our system helps automate this process by analyzing application monitoring data and identifying unusual patterns.

---

## 🎯 Problem Statement

Modern applications generate a large amount of monitoring data and logs.

When a failure occurs, it can be difficult and time-consuming to identify:

- What went wrong?
- When did the problem start?
- Which component caused the problem?
- What could be the possible root cause?
- What action should be taken?

Manual investigation can take a lot of time.

Our project aims to reduce this effort by using AI-based anomaly detection and automated root cause analysis.

---

## 🎯 Objective

The main objectives of this project are:

1. Monitor application performance.
2. Collect important application metrics.
3. Detect abnormal behavior automatically.
4. Identify possible root causes of failures.
5. Display monitoring information through a simple dashboard.
6. Provide useful recommendations for solving detected problems.
7. Reduce the time required for troubleshooting.

---

## ✨ Unique Features

### 1. AI-Based Anomaly Detection

The system can identify unusual application behavior from monitoring data.

For example:

If CPU usage suddenly increases from 30% to 95%, the system can identify it as an abnormal event.

### 2. Automated Root Cause Analysis

Instead of only showing that an error occurred, the system attempts to determine the possible reason behind the problem.

For example:

High CPU Usage
→ Increased application requests
→ One service is overloaded
→ Possible root cause: Service overload

### 3. Isolation Forest Algorithm

Isolation Forest is used for detecting anomalies in application monitoring data.

It can identify unusual values such as:

- Very high CPU usage
- High memory usage
- Unusual response time
- Sudden increase in errors

### 4. Real-Time Monitoring Dashboard

The frontend provides a dashboard where important application information can be displayed in an easy-to-understand format.

### 5. Problem-to-Solution Guidance

The system is designed not only to detect a problem but also to provide possible actions that can help developers investigate and solve it.

---

## 🧠 Algorithm Used

### Isolation Forest

Isolation Forest is the main machine learning algorithm used for anomaly detection.

It works by isolating unusual data points from normal data.

Example:

Normal CPU usage:

30%, 35%, 32%, 40%, 38%

Abnormal CPU usage:

95%

The algorithm can identify 95% as an anomaly because it is significantly different from the normal pattern.

---

## 🛠️ Technologies Used

### Frontend

- HTML5
- CSS3
- JavaScript

### Backend

- Python
- Flask

### Machine Learning

- Python
- Scikit-learn
- Isolation Forest

### Data Processing

- Pandas
- NumPy

### Development Tools

- Visual Studio Code
- Git
- GitHub

---

## 🖥️ System Workflow

```text
Application
     ↓
Monitoring Data
     ↓
Data Collection
     ↓
Data Processing
     ↓
AI Anomaly Detection
     ↓
Root Cause Analysis
     ↓
Possible Solution / Recommendation
     ↓
Dashboard

## Progress: 50% milestone

Working now:
- FastAPI backend with health, metrics, logs, analysis and incidents APIs
- Real CPU and memory metrics (labelled "system"); hand-sent data is labelled "simulated"
- SQLite database with 8 tables
- Log collection with Python logging saved in the database
- Isolation Forest anomaly detection (trained on simulated normal data; no accuracy is claimed yet)
- Rule-based root cause analysis with an evidence score (not a calibrated probability)
- Troubleshooting recommendations for each cause
- Incident management (create, list, update, resolve)
- 9 automated tests

Still to build: incident timeline, failure simulator, recovery verification, frontend connection, final documentation.

How to run:
1. Create and activate a virtual environment, then install the packages: pip install -r backend/requirements.txt
2. Train the model: python -m ml.model_training
3. Start the backend: python -m uvicorn backend.app:app --reload
4. Open http://127.0.0.1:8000/docs
5. Run the tests: python -m pytest tests -v