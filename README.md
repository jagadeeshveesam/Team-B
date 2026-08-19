# Team-B
# 🏭 FacilityOps AI Platform

## AI-Powered Predictive Maintenance System

FacilityOps AI Platform is an AI-powered facility and predictive maintenance management system designed to help organizations monitor machines, manage maintenance activities, and reduce unexpected equipment failures.

The platform combines machine data, preventive maintenance scheduling, work-order management, dashboards, and AI-based recommendations into a single application.

---

## 🎯 Project Objective

The main objective of FacilityOps AI Platform is to:

- Monitor machine health and sensor data
- Predict potential machine failures
- Schedule preventive maintenance
- Manage maintenance work orders
- Track maintenance history
- Provide AI-powered maintenance recommendations
- Help technicians and administrators make faster decisions
- Reduce machine downtime and maintenance costs

---

## 🚨 Problem Statement

Traditional facility maintenance often depends on manual inspections and reactive maintenance.

This can lead to:

- Unexpected machine failures
- High maintenance costs
- Unplanned downtime
- Delayed maintenance activities
- Difficulty tracking maintenance history
- Poor resource and technician management

FacilityOps AI Platform addresses these challenges by providing a centralized and intelligent maintenance management system.

---

## 💡 Solution

Our platform provides a centralized dashboard where users can:

1. Monitor machine health
2. Analyze machine and sensor information
3. Create and manage work orders
4. Schedule preventive maintenance
5. Track upcoming and overdue maintenance
6. Maintain maintenance history
7. Generate preventive work orders
8. Get AI-powered maintenance recommendations

---

## 🧩 Main Modules

### 1. 📊 Dashboard

The dashboard provides an overview of the facility and maintenance operations.

It displays:

- Real-time maintenance KPIs
- Machine information
- Failure distribution
- Maintenance statistics
- Maintenance trends
- Overall system information

---

### 2. ⚙️ Machine Explorer

Machine Explorer is used to monitor individual machines and their health.

Features include:

- Search machine using Product ID
- View machine information
- Monitor sensor data
- View machine health
- Analyze machine parameters
- AI assistant support

---

### 3. 🔧 Work Orders

The Work Orders module manages maintenance tasks throughout their lifecycle.

Features include:

- Create work orders
- Assign technicians
- Set priority
- Track work-order status
- Update work orders
- Delete work orders
- Manage maintenance activities

---

### 4. 📅 Preventive Maintenance Schedule

This module is used to plan and manage preventive maintenance activities.

Users can create a maintenance schedule using:

- Product ID
- Machine Type
- Maintenance Type
- Maintenance Frequency
- Assigned Technician
- Scheduled Date
- Status
- Maintenance Checklist
- Remarks

The module also provides:

- Maintenance calendar
- Upcoming maintenance
- Overdue maintenance
- Maintenance dashboard
- Maintenance history
- Technician workload
- Maintenance timeline

---

### 5. 🤖 AI Maintenance Recommendation

The system provides AI-powered maintenance recommendations.

The module uses:

**Ollama + Llama 3**

to analyze maintenance schedules and provide recommended actions.

This helps users understand:

- What maintenance action should be performed
- Which maintenance tasks require attention
- Possible maintenance priorities
- Recommended preventive actions

---

### 6. 🛠️ Preventive Work Order Generation

The system can generate a preventive work order directly from an existing maintenance schedule.

This reduces manual work and connects:

**Maintenance Schedule → Work Order → Maintenance Activity**

---

### 7. 📈 Maintenance Analytics

The system provides visual analytics for maintenance operations.

Examples include:

- Maintenance Status
- Maintenance Frequency
- Technician Workload
- Maintenance Timeline
- Maintenance History

Charts and tables help administrators understand maintenance performance and workload.

---

## 🏗️ System Architecture

```text
                    ┌───────────────────────┐
                    │       User/Admin      │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │    React / Streamlit  │
                    │      Frontend/UI      │
                    └───────────┬───────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │       FastAPI         │
                    │       Backend         │
                    └───────────┬───────────┘
                                │
                ┌───────────────┼────────────────┐
                │               │                │
                ▼               ▼                ▼
        ┌─────────────┐ ┌──────────────┐ ┌──────────────┐
        │  MongoDB    │ │ ML/Predictive│ │ Ollama +     │
        │  Database   │ │  Analytics   │ │ Llama 3      │
        └─────────────┘ └──────────────┘ └──────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ AI Maintenance        │
                    │ Recommendations       │
                    └───────────────────────┘
