import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_employees(num_employees=50):
    """Generate sample employee master dataset"""
    departments = ['Sales', 'Engineering', 'Marketing', 'HR', 'Operations', 'Finance']
    roles = {
        'Sales': ['Sales Executive', 'Sales Manager', 'Account Manager'],
        'Engineering': ['Software Engineer', 'Senior Engineer', 'Tech Lead', 'DevOps Engineer'],
        'Marketing': ['Marketing Executive', 'Content Writer', 'SEO Specialist'],
        'HR': ['HR Executive', 'Recruiter', 'HR Manager'],
        'Operations': ['Operations Manager', 'Operations Executive', 'Logistics Coordinator'],
        'Finance': ['Accountant', 'Financial Analyst', 'Finance Manager']
    }
    
    first_names = ['John', 'Sarah', 'Michael', 'Emily', 'David', 'Lisa', 'James', 'Anna', 
                   'Robert', 'Maria', 'William', 'Jennifer', 'Richard', 'Linda', 'Thomas']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 
                  'Davis', 'Rodriguez', 'Martinez', 'Wilson', 'Anderson', 'Taylor']
    
    employees = []
    for i in range(1, num_employees + 1):
        dept = random.choice(departments)
        role = random.choice(roles[dept])
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        doj = datetime(2020, 1, 1) + timedelta(days=random.randint(0, 1800))
        
        employees.append({
            'EmpID': f'EMP{i:03d}',
            'Name': name,
            'Role': role,
            'Department': dept,
            'DOJ': doj.strftime('%Y-%m-%d')
        })
    
    return pd.DataFrame(employees)

def generate_sample_tasks(employees_df, days_back=90):
    """Generate sample task assignment data"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    tasks = []
    task_descriptions = [
        'Client Meeting Preparation', 'Code Review', 'Documentation Update',
        'Market Research', 'Sales Presentation', 'Bug Fix', 'Feature Development',
        'Performance Review', 'Training Session', 'Report Generation',
        'Campaign Planning', 'Database Optimization', 'Customer Support',
        'Financial Analysis', 'Process Improvement'
    ]
    
    task_id = 1
    for _, emp in employees_df.iterrows():
        # Each employee gets 2-5 tasks per week on average
        num_tasks = random.randint(int(days_back * 0.3), int(days_back * 0.5))
        
        for _ in range(num_tasks):
            task_date = start_date + timedelta(days=random.randint(0, days_back))
            tasks.append({
                'EmpID': emp['EmpID'],
                'Date': task_date.strftime('%Y-%m-%d'),
                'TaskID': f'TASK{task_id:04d}',
                'Task_Description': random.choice(task_descriptions)
            })
            task_id += 1
    
    return pd.DataFrame(tasks)

def generate_sample_task_completion(tasks_df):
    """Generate sample task completion data"""
    completions = []
    
    for _, task in tasks_df.iterrows():
        # 85% of tasks are completed, 10% in progress, 5% delayed
        status_choice = random.choices(
            ['Completed', 'In Progress', 'Delayed'],
            weights=[85, 10, 5]
        )[0]
        
        task_date = datetime.strptime(task['Date'], '%Y-%m-%d')
        
        if status_choice == 'Completed':
            # Completed within 1-7 days
            completion_date = task_date + timedelta(days=random.randint(1, 7))
        elif status_choice == 'In Progress':
            # Still in progress
            completion_date = None
        else:  # Delayed
            # Delayed - may or may not be completed
            if random.random() < 0.5:
                completion_date = task_date + timedelta(days=random.randint(8, 20))
            else:
                completion_date = None
        
        completions.append({
            'EmpID': task['EmpID'],
            'TaskID': task['TaskID'],
            'Completion_Date': completion_date.strftime('%Y-%m-%d') if completion_date else None,
            'Status': status_choice
        })
    
    return pd.DataFrame(completions)

def generate_sample_attendance(employees_df, days_back=90):
    """Generate sample attendance data"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    attendance = []
    
    for _, emp in employees_df.iterrows():
        # Employee attendance pattern - some are more regular than others
        attendance_rate = random.uniform(0.75, 0.98)
        
        current_date = start_date
        while current_date <= end_date:
            # Skip weekends
            if current_date.weekday() < 5:
                is_present = random.random() < attendance_rate
                
                if is_present:
                    # Working hours: 7-10 hours
                    hours_worked = random.uniform(7, 10)
                    status = 'Present'
                else:
                    hours_worked = 0
                    status = random.choice(['Absent', 'Leave', 'Sick Leave'])
                
                attendance.append({
                    'EmpID': emp['EmpID'],
                    'Date': current_date.strftime('%Y-%m-%d'),
                    'Status': status,
                    'Hours_Worked': round(hours_worked, 2)
                })
            
            current_date += timedelta(days=1)
    
    return pd.DataFrame(attendance)

def generate_all_sample_data(num_employees=50, days_back=90):
    """Generate all sample datasets"""
    print("Generating sample employee data...")
    employees_df = generate_sample_employees(num_employees)
    
    print("Generating sample task assignments...")
    tasks_df = generate_sample_tasks(employees_df, days_back)
    
    print("Generating sample task completion data...")
    task_completion_df = generate_sample_task_completion(tasks_df)
    
    print("Generating sample attendance data...")
    attendance_df = generate_sample_attendance(employees_df, days_back)
    
    return employees_df, tasks_df, task_completion_df, attendance_df

if __name__ == '__main__':
    # Generate and save sample data
    emp, tasks, completions, attendance = generate_all_sample_data()
    
    emp.to_csv('sample_employees.csv', index=False)
    tasks.to_csv('sample_tasks.csv', index=False)
    completions.to_csv('sample_task_completion.csv', index=False)
    attendance.to_csv('sample_attendance.csv', index=False)
    
    print("\nSample data generated successfully!")
    print(f"Employees: {len(emp)}")
    print(f"Tasks: {len(tasks)}")
    print(f"Task Completions: {len(completions)}")
    print(f"Attendance Records: {len(attendance)}")
