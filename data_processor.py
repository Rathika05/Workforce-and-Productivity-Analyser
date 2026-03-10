import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class DataProcessor:
    """Class to handle data cleaning, validation, and merging"""
    
    def __init__(self):
        self.employees_df = None
        self.tasks_df = None
        self.task_completion_df = None
        self.attendance_df = None
        self.merged_data = None
    
    def clean_employees_data(self, df):
        """Clean and validate employee data"""
        df = df.copy()
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['EmpID'])
        
        # Fill missing values
        df['Name'] = df['Name'].fillna('Unknown')
        df['Role'] = df['Role'].fillna('Not Specified')
        df['Department'] = df['Department'].fillna('General')
        
        # Ensure DOJ is in datetime format
        df['DOJ'] = pd.to_datetime(df['DOJ'], errors='coerce')
        
        return df
    
    def clean_tasks_data(self, df):
        """Clean and validate tasks data"""
        df = df.copy()
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['TaskID'])
        
        # Ensure Date is in datetime format
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        
        # Fill missing descriptions
        df['Task_Description'] = df['Task_Description'].fillna('General Task')
        
        # Remove rows with missing EmpID or TaskID
        df = df.dropna(subset=['EmpID', 'TaskID'])
        
        return df
    
    def clean_task_completion_data(self, df):
        """Clean and validate task completion data"""
        df = df.copy()
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['TaskID'])
        
        # Ensure Completion_Date is in datetime format
        df['Completion_Date'] = pd.to_datetime(df['Completion_Date'], errors='coerce')
        
        # Standardize Status values
        df['Status'] = df['Status'].fillna('In Progress')
        
        # Remove rows with missing TaskID
        df = df.dropna(subset=['TaskID'])
        
        return df
    
    def clean_attendance_data(self, df):
        """Clean and validate attendance data"""
        df = df.copy()
        
        # Remove duplicates (same employee, same date)
        df = df.drop_duplicates(subset=['EmpID', 'Date'])
        
        # Ensure Date is in datetime format
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        
        # Fill missing status
        df['Status'] = df['Status'].fillna('Present')
        
        # Ensure Hours_Worked is numeric
        df['Hours_Worked'] = pd.to_numeric(df['Hours_Worked'], errors='coerce').fillna(0)
        
        # Remove rows with missing critical data
        df = df.dropna(subset=['EmpID', 'Date'])
        
        return df
    
    def load_and_clean_data(self, employees_df, tasks_df, task_completion_df, attendance_df):
        """Load and clean all datasets"""
        self.employees_df = self.clean_employees_data(employees_df)
        self.tasks_df = self.clean_tasks_data(tasks_df)
        self.task_completion_df = self.clean_task_completion_data(task_completion_df)
        self.attendance_df = self.clean_attendance_data(attendance_df)
        
        return True
    
    def calculate_attendance_metrics(self):
        """Calculate attendance percentage for each employee"""
        if self.attendance_df is None:
            return None
        
        # Group by employee
        attendance_summary = self.attendance_df.groupby('EmpID').agg({
            'Date': 'count',  # Total days
            'Status': lambda x: (x == 'Present').sum(),  # Present days
            'Hours_Worked': 'sum'  # Total hours
        }).reset_index()
        
        attendance_summary.columns = ['EmpID', 'Total_Days', 'Present_Days', 'Total_Hours']
        attendance_summary['Attendance_Percentage'] = (
            attendance_summary['Present_Days'] / attendance_summary['Total_Days'] * 100
        ).round(2)
        
        return attendance_summary
    
    def calculate_productivity_metrics(self):
        """Calculate task completion and productivity scores"""
        if self.tasks_df is None or self.task_completion_df is None:
            return None
        
        # Merge tasks with completion data
        tasks_merged = self.tasks_df.merge(
            self.task_completion_df,
            on=['EmpID', 'TaskID'],
            how='left'
        )
        
        # Group by employee
        productivity = tasks_merged.groupby('EmpID').agg({
            'TaskID': 'count',  # Total tasks assigned
            'Status': lambda x: (x == 'Completed').sum()  # Completed tasks
        }).reset_index()
        
        productivity.columns = ['EmpID', 'Tasks_Assigned', 'Tasks_Completed']
        
        # Calculate productivity score
        productivity['Productivity_Score'] = (
            productivity['Tasks_Completed'] / productivity['Tasks_Assigned'] * 100
        ).round(2)
        
        # Calculate tasks in progress and delayed
        in_progress = tasks_merged[tasks_merged['Status'] == 'In Progress'].groupby('EmpID').size()
        delayed = tasks_merged[tasks_merged['Status'] == 'Delayed'].groupby('EmpID').size()
        
        productivity['Tasks_InProgress'] = productivity['EmpID'].map(in_progress).fillna(0).astype(int)
        productivity['Tasks_Delayed'] = productivity['EmpID'].map(delayed).fillna(0).astype(int)
        
        return productivity
    
    def get_comprehensive_employee_data(self):
        """Merge all data to create comprehensive employee performance dataset"""
        if self.employees_df is None:
            return None
        
        # Start with employee master data
        result = self.employees_df.copy()
        
        # Add attendance metrics
        attendance_metrics = self.calculate_attendance_metrics()
        if attendance_metrics is not None:
            result = result.merge(attendance_metrics, on='EmpID', how='left')
        
        # Add productivity metrics
        productivity_metrics = self.calculate_productivity_metrics()
        if productivity_metrics is not None:
            result = result.merge(productivity_metrics, on='EmpID', how='left')
        
        # Fill NaN values with 0 for numeric columns
        numeric_cols = result.select_dtypes(include=[np.number]).columns
        result[numeric_cols] = result[numeric_cols].fillna(0)
        
        return result
    
    def get_monthly_summary(self, year=None, month=None):
        """Get monthly performance summary"""
        if self.attendance_df is None:
            return None
        
        # Filter by year and month if provided
        df = self.attendance_df.copy()
        df['Year'] = pd.to_datetime(df['Date']).dt.year
        df['Month'] = pd.to_datetime(df['Date']).dt.month
        
        if year:
            df = df[df['Year'] == year]
        if month:
            df = df[df['Month'] == month]
        
        # Calculate monthly metrics
        monthly_summary = df.groupby(['EmpID', 'Year', 'Month']).agg({
            'Date': 'count',
            'Status': lambda x: (x == 'Present').sum(),
            'Hours_Worked': 'sum'
        }).reset_index()
        
        monthly_summary.columns = ['EmpID', 'Year', 'Month', 'Total_Days', 'Present_Days', 'Total_Hours']
        monthly_summary['Attendance_Rate'] = (
            monthly_summary['Present_Days'] / monthly_summary['Total_Days'] * 100
        ).round(2)
        
        # Merge with employee data
        result = monthly_summary.merge(self.employees_df[['EmpID', 'Name', 'Department']], on='EmpID', how='left')
        
        return result
    
    def get_department_summary(self):
        """Get department-wise performance summary"""
        comprehensive_data = self.get_comprehensive_employee_data()
        if comprehensive_data is None:
            return None
        
        dept_summary = comprehensive_data.groupby('Department').agg({
            'EmpID': 'count',
            'Attendance_Percentage': 'mean',
            'Productivity_Score': 'mean',
            'Tasks_Assigned': 'sum',
            'Tasks_Completed': 'sum',
            'Total_Hours': 'sum'
        }).reset_index()
        
        dept_summary.columns = [
            'Department', 'Employee_Count', 'Avg_Attendance',
            'Avg_Productivity', 'Total_Tasks_Assigned',
            'Total_Tasks_Completed', 'Total_Hours_Worked'
        ]
        
        # Round values
        dept_summary['Avg_Attendance'] = dept_summary['Avg_Attendance'].round(2)
        dept_summary['Avg_Productivity'] = dept_summary['Avg_Productivity'].round(2)
        dept_summary['Total_Hours_Worked'] = dept_summary['Total_Hours_Worked'].round(2)
        
        return dept_summary
    
    def identify_alerts(self, attendance_threshold=80, productivity_threshold=60, overload_threshold=15):
        """Identify employees with issues"""
        comprehensive_data = self.get_comprehensive_employee_data()
        if comprehensive_data is None:
            return None
        
        alerts = []
        
        for _, emp in comprehensive_data.iterrows():
            emp_alerts = []
            
            # Check low attendance
            if emp.get('Attendance_Percentage', 100) < attendance_threshold:
                emp_alerts.append(f"Low Attendance ({emp.get('Attendance_Percentage', 0):.1f}%)")
            
            # Check low productivity
            if emp.get('Productivity_Score', 100) < productivity_threshold:
                emp_alerts.append(f"Low Productivity ({emp.get('Productivity_Score', 0):.1f}%)")
            
            # Check task delays
            if emp.get('Tasks_Delayed', 0) > 0:
                emp_alerts.append(f"Delayed Tasks ({int(emp.get('Tasks_Delayed', 0))})")
            
            # Check overload
            if emp.get('Tasks_InProgress', 0) > overload_threshold:
                emp_alerts.append(f"Task Overload ({int(emp.get('Tasks_InProgress', 0))} in progress)")
            
            if emp_alerts:
                alerts.append({
                    'EmpID': emp['EmpID'],
                    'Name': emp['Name'],
                    'Department': emp['Department'],
                    'Alerts': ', '.join(emp_alerts),
                    'Alert_Count': len(emp_alerts)
                })
        
        if alerts:
            return pd.DataFrame(alerts).sort_values('Alert_Count', ascending=False)
        else:
            return pd.DataFrame(columns=['EmpID', 'Name', 'Department', 'Alerts', 'Alert_Count'])
