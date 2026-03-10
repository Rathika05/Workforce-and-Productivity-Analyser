import os
from sqlalchemy import create_engine, Column, String, Float, Integer, Date, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import pandas as pd

Base = declarative_base()

class Employee(Base):
    __tablename__ = 'employees'
    
    emp_id = Column(String(50), primary_key=True)
    name = Column(String(200))
    role = Column(String(100))
    department = Column(String(100))
    doj = Column(Date)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Task(Base):
    __tablename__ = 'tasks'
    
    task_id = Column(String(50), primary_key=True)
    emp_id = Column(String(50))
    date = Column(Date)
    task_description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class TaskCompletion(Base):
    __tablename__ = 'task_completions'
    
    task_id = Column(String(50), primary_key=True)
    emp_id = Column(String(50))
    completion_date = Column(Date, nullable=True)
    status = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Attendance(Base):
    __tablename__ = 'attendance'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    emp_id = Column(String(50))
    date = Column(Date)
    status = Column(String(50))
    hours_worked = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class DatabaseManager:
    """Manager class for database operations"""
    
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable not set")
        
        self.engine = create_engine(self.database_url)
        self.Session = sessionmaker(bind=self.engine)
    
    def create_tables(self):
        """Create all tables in the database"""
        Base.metadata.create_all(self.engine)
    
    def drop_tables(self):
        """Drop all tables (use with caution)"""
        Base.metadata.drop_all(self.engine)
    
    def save_employees(self, employees_df):
        """Save employees DataFrame to database"""
        session = self.Session()
        try:
            for _, row in employees_df.iterrows():
                employee = Employee(
                    emp_id=row['EmpID'],
                    name=row['Name'],
                    role=row['Role'],
                    department=row['Department'],
                    doj=pd.to_datetime(row['DOJ']).date()
                )
                session.merge(employee)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def save_tasks(self, tasks_df):
        """Save tasks DataFrame to database"""
        session = self.Session()
        try:
            for _, row in tasks_df.iterrows():
                task = Task(
                    task_id=row['TaskID'],
                    emp_id=row['EmpID'],
                    date=pd.to_datetime(row['Date']).date(),
                    task_description=row['Task_Description']
                )
                session.merge(task)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def save_task_completions(self, completions_df):
        """Save task completions DataFrame to database"""
        session = self.Session()
        try:
            for _, row in completions_df.iterrows():
                completion_date = None
                if pd.notna(row['Completion_Date']):
                    completion_date = pd.to_datetime(row['Completion_Date']).date()
                
                completion = TaskCompletion(
                    task_id=row['TaskID'],
                    emp_id=row['EmpID'],
                    completion_date=completion_date,
                    status=row['Status']
                )
                session.merge(completion)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def save_attendance(self, attendance_df):
        """Save attendance DataFrame to database"""
        session = self.Session()
        try:
            session.query(Attendance).filter(
                Attendance.emp_id.in_(attendance_df['EmpID'].unique())
            ).delete(synchronize_session=False)
            
            for _, row in attendance_df.iterrows():
                attendance = Attendance(
                    emp_id=row['EmpID'],
                    date=pd.to_datetime(row['Date']).date(),
                    status=row['Status'],
                    hours_worked=float(row['Hours_Worked'])
                )
                session.add(attendance)
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def load_employees(self):
        """Load employees from database"""
        session = self.Session()
        try:
            employees = session.query(Employee).all()
            if not employees:
                return None
            
            data = [{
                'EmpID': emp.emp_id,
                'Name': emp.name,
                'Role': emp.role,
                'Department': emp.department,
                'DOJ': emp.doj
            } for emp in employees]
            
            return pd.DataFrame(data)
        finally:
            session.close()
    
    def load_tasks(self):
        """Load tasks from database"""
        session = self.Session()
        try:
            tasks = session.query(Task).all()
            if not tasks:
                return None
            
            data = [{
                'EmpID': task.emp_id,
                'Date': task.date,
                'TaskID': task.task_id,
                'Task_Description': task.task_description
            } for task in tasks]
            
            return pd.DataFrame(data)
        finally:
            session.close()
    
    def load_task_completions(self):
        """Load task completions from database"""
        session = self.Session()
        try:
            completions = session.query(TaskCompletion).all()
            if not completions:
                return None
            
            data = [{
                'EmpID': comp.emp_id,
                'TaskID': comp.task_id,
                'Completion_Date': comp.completion_date,
                'Status': comp.status
            } for comp in completions]
            
            return pd.DataFrame(data)
        finally:
            session.close()
    
    def load_attendance(self):
        """Load attendance from database"""
        session = self.Session()
        try:
            attendance_records = session.query(Attendance).all()
            if not attendance_records:
                return None
            
            data = [{
                'EmpID': att.emp_id,
                'Date': att.date,
                'Status': att.status,
                'Hours_Worked': att.hours_worked
            } for att in attendance_records]
            
            return pd.DataFrame(data)
        finally:
            session.close()
    
    def save_all_data(self, employees_df, tasks_df, completions_df, attendance_df):
        """Save all DataFrames to database"""
        self.save_employees(employees_df)
        self.save_tasks(tasks_df)
        self.save_task_completions(completions_df)
        self.save_attendance(attendance_df)
    
    def load_all_data(self):
        """Load all data from database"""
        employees_df = self.load_employees()
        tasks_df = self.load_tasks()
        completions_df = self.load_task_completions()
        attendance_df = self.load_attendance()
        
        return employees_df, tasks_df, completions_df, attendance_df
    
    def has_data(self):
        """Check if database has any data"""
        session = self.Session()
        try:
            emp_count = session.query(Employee).count()
            return emp_count > 0
        finally:
            session.close()
