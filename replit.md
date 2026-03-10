# Workforce Analytics Dashboard

## Overview

This is a Streamlit-based workforce analytics dashboard that provides insights into employee productivity, attendance, and task completion metrics. The application allows users to either upload their own CSV data or generate sample data to explore departmental performance, individual employee metrics, and various workforce analytics visualizations. The system processes employee master data, task assignments, task completion records, and attendance logs to create comprehensive analytical views.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Framework**: Streamlit
- **Rationale**: Streamlit provides a rapid development framework for data applications with minimal frontend code, allowing focus on analytics rather than UI implementation
- **Layout**: Wide layout with expandable sidebar for controls and data upload
- **Session State Management**: Uses Streamlit's session state to persist data processor instances and loaded data across reruns
- **Pros**: Fast prototyping, built-in reactive components, easy integration with pandas/plotly
- **Cons**: Limited customization compared to traditional web frameworks

### Data Processing Layer

**Component**: DataProcessor class (data_processor.py)
- **Design Pattern**: Singleton-like processor stored in session state
- **Responsibilities**: 
  - Data cleaning and validation for four data sources (employees, tasks, task completion, attendance)
  - Data merging and transformation
  - Handling missing values and duplicates
- **Approach**: In-memory pandas DataFrame operations with method chaining for data transformations
- **Pros**: Centralized data logic, reusable processing methods
- **Cons**: All data held in memory, may not scale to very large datasets

### Visualization Layer

**Component**: Visualizations class (visualizations.py)
- **Library**: Plotly (express and graph_objects)
- **Design Pattern**: Static methods for creating charts
- **Chart Types**: Bar charts, comparison charts, leaderboards
- **Rationale**: Plotly chosen for interactive visualizations with hover capabilities and professional appearance
- **Pros**: Interactive charts, good mobile responsiveness, extensive customization
- **Cons**: Larger bundle size compared to matplotlib

### Data Generation

**Component**: Sample data generator (sample_data_generator.py)
- **Purpose**: Creates realistic sample datasets for demonstration and testing
- **Approach**: Generates synthetic employee, task, completion, and attendance data using numpy random functions
- **Parameters**: Configurable number of employees and time range (days back)
- **Rationale**: Allows users to explore the dashboard without providing sensitive real data

### Application Flow

**Data Loading Options**:
1. **Upload CSV Files**: Users provide four CSV files (employees, tasks, completions, attendance)
2. **Generate Sample Data**: System creates synthetic data with realistic patterns

**Processing Pipeline**:
1. Data validation and cleaning in DataProcessor
2. Merging of related datasets
3. Calculation of derived metrics (productivity scores, attendance percentages)
4. Filtering and aggregation for visualizations

**State Management**:
- Session state tracks whether data is loaded
- Processor instance persists across interactions
- Flag indicates if sample or uploaded data is being used

## External Dependencies

### Python Libraries

**Core Data Processing**:
- **pandas**: Primary data manipulation and analysis library
- **numpy**: Numerical operations and random data generation

**Visualization**:
- **plotly**: Interactive chart creation (both express and graph_objects modules)

**Web Framework**:
- **streamlit**: Application framework for the dashboard interface

### Data Format Requirements

**CSV Structure**: Application expects four CSV files with specific schemas:
1. **Employees**: EmpID, Name, Role, Department, DOJ (Date of Joining)
2. **Tasks**: TaskID, EmpID, Date, Task_Description
3. **Task Completion**: Related to TaskID (schema inferred from usage)
4. **Attendance**: Related to EmpID and dates (schema inferred from usage)

**Date Handling**: Uses pandas datetime conversion with error handling for flexible date format support

### No External Services

The application is self-contained with no external API calls, databases, or third-party service integrations. All data is processed in-memory and persists only during the session.