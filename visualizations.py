import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

class Visualizations:
    """Class to create all dashboard visualizations"""
    
    @staticmethod
    def create_department_productivity_chart(dept_summary):
        """Create department-wise productivity comparison chart"""
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Avg Attendance %',
            x=dept_summary['Department'],
            y=dept_summary['Avg_Attendance'],
            marker_color='lightblue',
            text=dept_summary['Avg_Attendance'].round(1),
            textposition='auto',
        ))
        
        fig.add_trace(go.Bar(
            name='Avg Productivity %',
            x=dept_summary['Department'],
            y=dept_summary['Avg_Productivity'],
            marker_color='lightgreen',
            text=dept_summary['Avg_Productivity'].round(1),
            textposition='auto',
        ))
        
        fig.update_layout(
            title='Department-wise Performance Comparison',
            xaxis_title='Department',
            yaxis_title='Percentage (%)',
            barmode='group',
            height=500,
            hovermode='x unified',
            showlegend=True
        )
        
        return fig
    
    @staticmethod
    def create_leaderboard_chart(top_employees, metric='Productivity_Score'):
        """Create horizontal bar chart for top performers"""
        top_10 = top_employees.nlargest(10, metric)
        
        fig = go.Figure(go.Bar(
            x=top_10[metric],
            y=top_10['Name'],
            orientation='h',
            marker=dict(
                color=top_10[metric],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title=metric.replace('_', ' '))
            ),
            text=top_10[metric].round(1),
            textposition='auto',
        ))
        
        fig.update_layout(
            title=f'Top 10 Employees by {metric.replace("_", " ")}',
            xaxis_title=metric.replace('_', ' '),
            yaxis_title='Employee',
            height=500,
            yaxis={'categoryorder': 'total ascending'}
        )
        
        return fig
    
    @staticmethod
    def create_attendance_trend_chart(attendance_df, emp_ids=None):
        """Create attendance trend over time"""
        df = attendance_df.copy()
        df['Date'] = pd.to_datetime(df['Date'])
        
        if emp_ids:
            df = df[df['EmpID'].isin(emp_ids)]
        
        # Daily attendance rate
        daily_stats = df.groupby('Date').agg({
            'Status': lambda x: (x == 'Present').sum() / len(x) * 100
        }).reset_index()
        daily_stats.columns = ['Date', 'Attendance_Rate']
        
        # Calculate rolling average
        daily_stats['7_Day_Avg'] = daily_stats['Attendance_Rate'].rolling(window=7).mean()
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=daily_stats['Date'],
            y=daily_stats['Attendance_Rate'],
            mode='lines',
            name='Daily Attendance',
            line=dict(color='lightblue', width=1),
            opacity=0.5
        ))
        
        fig.add_trace(go.Scatter(
            x=daily_stats['Date'],
            y=daily_stats['7_Day_Avg'],
            mode='lines',
            name='7-Day Average',
            line=dict(color='blue', width=3)
        ))
        
        fig.update_layout(
            title='Attendance Trend Over Time',
            xaxis_title='Date',
            yaxis_title='Attendance Rate (%)',
            height=400,
            hovermode='x unified'
        )
        
        return fig
    
    @staticmethod
    def create_productivity_trend_chart(tasks_df, completion_df):
        """Create weekly productivity trend"""
        merged = tasks_df.merge(completion_df, on=['EmpID', 'TaskID'], how='left')
        merged['Date'] = pd.to_datetime(merged['Date'])
        merged['Week'] = merged['Date'].dt.to_period('W').dt.start_time
        
        weekly_stats = merged.groupby('Week').agg({
            'TaskID': 'count',
            'Status': lambda x: (x == 'Completed').sum()
        }).reset_index()
        weekly_stats.columns = ['Week', 'Tasks_Assigned', 'Tasks_Completed']
        weekly_stats['Completion_Rate'] = (
            weekly_stats['Tasks_Completed'] / weekly_stats['Tasks_Assigned'] * 100
        )
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(
                x=weekly_stats['Week'],
                y=weekly_stats['Tasks_Assigned'],
                name='Tasks Assigned',
                marker_color='lightcoral'
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Bar(
                x=weekly_stats['Week'],
                y=weekly_stats['Tasks_Completed'],
                name='Tasks Completed',
                marker_color='lightgreen'
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=weekly_stats['Week'],
                y=weekly_stats['Completion_Rate'],
                name='Completion Rate %',
                line=dict(color='blue', width=3),
                mode='lines+markers'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title='Weekly Task Assignment & Completion Trend',
            xaxis_title='Week',
            height=400,
            hovermode='x unified'
        )
        
        fig.update_yaxis(title_text='Number of Tasks', secondary_y=False)
        fig.update_yaxis(title_text='Completion Rate (%)', secondary_y=True)
        
        return fig
    
    @staticmethod
    def create_task_status_pie_chart(completion_df):
        """Create pie chart for task status distribution"""
        status_counts = completion_df['Status'].value_counts()
        
        fig = go.Figure(data=[go.Pie(
            labels=status_counts.index,
            values=status_counts.values,
            hole=0.4,
            marker=dict(colors=['#2ecc71', '#f39c12', '#e74c3c'])
        )])
        
        fig.update_layout(
            title='Overall Task Status Distribution',
            height=400
        )
        
        return fig
    
    @staticmethod
    def create_hours_worked_chart(attendance_df, employees_df):
        """Create chart for hours worked by department"""
        merged = attendance_df.merge(
            employees_df[['EmpID', 'Department']], 
            on='EmpID', 
            how='left'
        )
        
        dept_hours = merged.groupby('Department')['Hours_Worked'].sum().reset_index()
        dept_hours = dept_hours.sort_values('Hours_Worked', ascending=False)
        
        fig = go.Figure(go.Bar(
            x=dept_hours['Department'],
            y=dept_hours['Hours_Worked'],
            marker_color='teal',
            text=dept_hours['Hours_Worked'].round(0),
            textposition='auto'
        ))
        
        fig.update_layout(
            title='Total Hours Worked by Department',
            xaxis_title='Department',
            yaxis_title='Total Hours',
            height=400
        )
        
        return fig
    
    @staticmethod
    def create_employee_performance_scatter(comprehensive_data):
        """Create scatter plot of attendance vs productivity"""
        fig = px.scatter(
            comprehensive_data,
            x='Attendance_Percentage',
            y='Productivity_Score',
            color='Department',
            size='Tasks_Assigned',
            hover_data=['Name', 'Role'],
            title='Employee Performance Matrix: Attendance vs Productivity',
            labels={
                'Attendance_Percentage': 'Attendance %',
                'Productivity_Score': 'Productivity Score %'
            }
        )
        
        # Add quadrant lines
        fig.add_hline(y=60, line_dash="dash", line_color="red", opacity=0.5)
        fig.add_vline(x=80, line_dash="dash", line_color="red", opacity=0.5)
        
        fig.update_layout(height=500)
        
        return fig
    
    @staticmethod
    def create_monthly_comparison_chart(monthly_data):
        """Create monthly comparison chart"""
        monthly_data['Month_Name'] = pd.to_datetime(
            monthly_data['Year'].astype(str) + '-' + monthly_data['Month'].astype(str) + '-01'
        ).dt.strftime('%b %Y')
        
        monthly_summary = monthly_data.groupby('Month_Name').agg({
            'Attendance_Rate': 'mean',
            'Total_Hours': 'sum'
        }).reset_index()
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Bar(
                x=monthly_summary['Month_Name'],
                y=monthly_summary['Attendance_Rate'],
                name='Avg Attendance Rate',
                marker_color='skyblue'
            ),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(
                x=monthly_summary['Month_Name'],
                y=monthly_summary['Total_Hours'],
                name='Total Hours',
                line=dict(color='orange', width=3),
                mode='lines+markers'
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title='Monthly Attendance & Hours Worked Comparison',
            xaxis_title='Month',
            height=400
        )
        
        fig.update_yaxis(title_text='Attendance Rate (%)', secondary_y=False)
        fig.update_yaxis(title_text='Total Hours Worked', secondary_y=True)
        
        return fig
