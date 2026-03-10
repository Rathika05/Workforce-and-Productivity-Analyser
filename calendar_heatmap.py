import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class CalendarHeatmap:
    """Class to create calendar heatmap visualizations for attendance"""
    
    @staticmethod
    def create_attendance_heatmap(attendance_df, emp_id=None, year=None, month=None):
        """
        Create a calendar heatmap showing attendance patterns
        
        Parameters:
        - attendance_df: DataFrame with attendance data
        - emp_id: Optional employee ID to filter (if None, shows all employees)
        - year: Optional year to filter
        - month: Optional month to filter
        """
        df = attendance_df.copy()
        df['Date'] = pd.to_datetime(df['Date'])
        
        if emp_id:
            df = df[df['EmpID'] == emp_id]
        
        if year:
            df = df[df['Date'].dt.year == year]
        
        if month:
            df = df[df['Date'].dt.month == month]
        
        if df.empty:
            return None
        
        df = df.groupby('Date').agg({
            'Status': lambda x: (x == 'Present').sum() / len(x) * 100
        }).reset_index()
        df.columns = ['Date', 'Attendance_Rate']
        
        df['Weekday'] = df['Date'].dt.dayofweek
        df['Week'] = df['Date'].dt.isocalendar().week
        df['DayName'] = df['Date'].dt.strftime('%a')
        df['DateStr'] = df['Date'].dt.strftime('%Y-%m-%d')
        
        start_week = df['Week'].min()
        df['WeekOffset'] = df['Week'] - start_week
        
        weeks = df['WeekOffset'].unique()
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        
        heatmap_data = np.full((7, len(weeks)), np.nan)
        hover_text = np.full((7, len(weeks)), '', dtype=object)
        
        for _, row in df.iterrows():
            week_idx = int(row['WeekOffset'])
            day_idx = int(row['Weekday'])
            heatmap_data[day_idx, week_idx] = row['Attendance_Rate']
            hover_text[day_idx, week_idx] = f"{row['DateStr']}<br>Attendance: {row['Attendance_Rate']:.1f}%"
        
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_data,
            x=[f'Week {i+1}' for i in range(len(weeks))],
            y=days,
            colorscale=[
                [0, '#ff4444'],
                [0.5, '#ffaa00'],
                [0.75, '#88dd88'],
                [1, '#44bb44']
            ],
            text=hover_text,
            hovertemplate='%{text}<extra></extra>',
            colorbar=dict(
                title='Attendance<br>Rate (%)',
                ticksuffix='%'
            ),
            zmin=0,
            zmax=100
        ))
        
        fig.update_layout(
            title='Attendance Calendar Heatmap',
            xaxis_title='Week',
            yaxis_title='Day of Week',
            height=400,
            yaxis=dict(autorange='reversed')
        )
        
        return fig
    
    @staticmethod
    def create_monthly_grid_heatmap(attendance_df, emp_id, year, month):
        """
        Create a monthly calendar grid heatmap for a specific employee
        """
        df = attendance_df.copy()
        df['Date'] = pd.to_datetime(df['Date'])
        
        df = df[(df['EmpID'] == emp_id) & 
                (df['Date'].dt.year == year) & 
                (df['Date'].dt.month == month)]
        
        if df.empty:
            return None
        
        first_day = datetime(year, month, 1)
        if month == 12:
            last_day = datetime(year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = datetime(year, month + 1, 1) - timedelta(days=1)
        
        days_in_month = (last_day - first_day).days + 1
        
        status_map = {
            'Present': 100,
            'Absent': 0,
            'Leave': 50,
            'Sick Leave': 25
        }
        
        date_to_status = {}
        for _, row in df.iterrows():
            date_to_status[row['Date'].date()] = status_map.get(row['Status'], 0)
        
        calendar_data = []
        current_date = first_day
        while current_date <= last_day:
            status_value = date_to_status.get(current_date.date(), -1)
            calendar_data.append({
                'Date': current_date,
                'Day': current_date.day,
                'Weekday': current_date.weekday(),
                'Status': status_value,
                'DateStr': current_date.strftime('%Y-%m-%d')
            })
            current_date += timedelta(days=1)
        
        cal_df = pd.DataFrame(calendar_data)
        
        first_weekday = first_day.weekday()
        
        weeks_needed = int(np.ceil((days_in_month + first_weekday) / 7))
        
        grid = np.full((7, weeks_needed), np.nan)
        labels = np.full((7, weeks_needed), '', dtype=object)
        hover = np.full((7, weeks_needed), '', dtype=object)
        
        for idx, row in cal_df.iterrows():
            day_offset = (row['Day'] - 1) + first_weekday
            week_num = day_offset // 7
            day_num = day_offset % 7
            
            if row['Status'] >= 0:
                grid[day_num, week_num] = row['Status']
                labels[day_num, week_num] = str(row['Day'])
                
                status_text = 'Unknown'
                if row['Status'] == 100:
                    status_text = 'Present'
                elif row['Status'] == 0:
                    status_text = 'Absent'
                elif row['Status'] == 50:
                    status_text = 'Leave'
                elif row['Status'] == 25:
                    status_text = 'Sick Leave'
                
                hover[day_num, week_num] = f"{row['DateStr']}<br>Status: {status_text}"
        
        fig = go.Figure(data=go.Heatmap(
            z=grid,
            x=[f'Week {i+1}' for i in range(weeks_needed)],
            y=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            colorscale=[
                [0, '#ff4444'],
                [0.25, '#ff8844'],
                [0.5, '#ffdd44'],
                [1, '#44bb44']
            ],
            text=labels,
            hovertext=hover,
            hovertemplate='%{hovertext}<extra></extra>',
            showscale=True,
            colorbar=dict(
                title='Status',
                tickvals=[0, 25, 50, 100],
                ticktext=['Absent', 'Sick', 'Leave', 'Present']
            )
        ))
        
        for i in range(7):
            for j in range(weeks_needed):
                if labels[i, j]:
                    fig.add_annotation(
                        x=j,
                        y=i,
                        text=labels[i, j],
                        showarrow=False,
                        font=dict(size=12, color='black')
                    )
        
        month_name = datetime(year, month, 1).strftime('%B %Y')
        fig.update_layout(
            title=f'Monthly Attendance Calendar - {month_name}',
            xaxis_title='',
            yaxis_title='',
            height=400,
            yaxis=dict(autorange='reversed'),
            xaxis=dict(side='top')
        )
        
        return fig
