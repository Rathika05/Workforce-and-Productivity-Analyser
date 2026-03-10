import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import plotly.graph_objects as go
from datetime import datetime, timedelta

class AIPredictor:
    """Class for AI-based productivity predictions"""
    
    @staticmethod
    def predict_productivity_trend(tasks_df, completion_df, periods_ahead=30):
        """
        Predict productivity trends using time series analysis
        
        Parameters:
        - tasks_df: Tasks DataFrame
        - completion_df: Task completion DataFrame
        - periods_ahead: Number of days to predict ahead
        
        Returns:
        - Plotly figure with predictions
        - DataFrame with prediction values
        """
        merged = tasks_df.merge(completion_df, on=['EmpID', 'TaskID'], how='left')
        merged['Date'] = pd.to_datetime(merged['Date'])
        
        daily_stats = merged.groupby('Date').agg({
            'TaskID': 'count',
            'Status': lambda x: (x == 'Completed').sum()
        }).reset_index()
        daily_stats.columns = ['Date', 'Tasks_Assigned', 'Tasks_Completed']
        daily_stats['Completion_Rate'] = (
            daily_stats['Tasks_Completed'] / daily_stats['Tasks_Assigned'] * 100
        )
        
        daily_stats = daily_stats.sort_values('Date')
        
        if len(daily_stats) < 14:
            return None, None
        
        try:
            model = ExponentialSmoothing(
                daily_stats['Completion_Rate'],
                seasonal_periods=7,
                trend='add',
                seasonal='add'
            ).fit()
            
            forecast = model.forecast(steps=periods_ahead)
            forecast = pd.Series(forecast, name='Predicted_Rate')
            
            last_date = daily_stats['Date'].max()
            future_dates = [last_date + timedelta(days=i+1) for i in range(periods_ahead)]
            
            forecast_df = pd.DataFrame({
                'Date': future_dates,
                'Predicted_Rate': forecast.values
            })
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=daily_stats['Date'],
                y=daily_stats['Completion_Rate'],
                mode='lines',
                name='Historical',
                line=dict(color='blue', width=2)
            ))
            
            fig.add_trace(go.Scatter(
                x=forecast_df['Date'],
                y=forecast_df['Predicted_Rate'],
                mode='lines',
                name='Forecast',
                line=dict(color='red', width=2, dash='dash')
            ))
            
            fig.add_trace(go.Scatter(
                x=forecast_df['Date'],
                y=forecast_df['Predicted_Rate'] * 1.1,
                mode='lines',
                name='Upper Bound',
                line=dict(width=0),
                showlegend=False,
                hoverinfo='skip'
            ))
            
            fig.add_trace(go.Scatter(
                x=forecast_df['Date'],
                y=forecast_df['Predicted_Rate'] * 0.9,
                mode='lines',
                name='Lower Bound',
                fill='tonexty',
                fillcolor='rgba(255, 0, 0, 0.1)',
                line=dict(width=0),
                showlegend=False,
                hoverinfo='skip'
            ))
            
            fig.update_layout(
                title='Productivity Trend Forecast (30 Days)',
                xaxis_title='Date',
                yaxis_title='Task Completion Rate (%)',
                height=500,
                hovermode='x unified'
            )
            
            return fig, forecast_df
            
        except Exception as e:
            return None, None
    
    @staticmethod
    def predict_employee_productivity(comprehensive_data):
        """
        Predict which employees are at risk of declining productivity
        
        Returns:
        - DataFrame with risk scores and predictions
        """
        if comprehensive_data is None or comprehensive_data.empty:
            return None
        
        risk_scores = []
        
        for _, emp in comprehensive_data.iterrows():
            risk_score = 0
            risk_factors = []
            
            attendance = emp.get('Attendance_Percentage', 100)
            if attendance < 80:
                risk_score += 30
                risk_factors.append('Low Attendance')
            elif attendance < 90:
                risk_score += 15
                risk_factors.append('Below Average Attendance')
            
            productivity = emp.get('Productivity_Score', 100)
            if productivity < 60:
                risk_score += 40
                risk_factors.append('Low Productivity')
            elif productivity < 75:
                risk_score += 20
                risk_factors.append('Below Average Productivity')
            
            delayed_tasks = emp.get('Tasks_Delayed', 0)
            if delayed_tasks > 5:
                risk_score += 20
                risk_factors.append('Multiple Delayed Tasks')
            elif delayed_tasks > 2:
                risk_score += 10
                risk_factors.append('Some Delayed Tasks')
            
            in_progress = emp.get('Tasks_InProgress', 0)
            if in_progress > 15:
                risk_score += 10
                risk_factors.append('High Task Load')
            
            if risk_score > 50:
                risk_level = 'High Risk'
            elif risk_score > 25:
                risk_level = 'Medium Risk'
            else:
                risk_level = 'Low Risk'
            
            risk_scores.append({
                'EmpID': emp['EmpID'],
                'Name': emp['Name'],
                'Department': emp['Department'],
                'Risk_Score': risk_score,
                'Risk_Level': risk_level,
                'Risk_Factors': ', '.join(risk_factors) if risk_factors else 'None'
            })
        
        risk_df = pd.DataFrame(risk_scores)
        risk_df = risk_df.sort_values('Risk_Score', ascending=False)
        
        return risk_df
    
    @staticmethod
    def predict_attendance_trend(attendance_df, emp_id=None, periods_ahead=14):
        """
        Predict attendance trends for employees
        """
        df = attendance_df.copy()
        df['Date'] = pd.to_datetime(df['Date'])
        
        if emp_id:
            df = df[df['EmpID'] == emp_id]
        
        daily_attendance = df.groupby('Date').agg({
            'Status': lambda x: (x == 'Present').sum() / len(x) * 100
        }).reset_index()
        daily_attendance.columns = ['Date', 'Attendance_Rate']
        daily_attendance = daily_attendance.sort_values('Date')
        
        if len(daily_attendance) < 14:
            return None, None
        
        try:
            X = np.arange(len(daily_attendance)).reshape(-1, 1)
            y = daily_attendance['Attendance_Rate'].values
            
            model = LinearRegression()
            model.fit(X, y)
            
            future_X = np.arange(len(daily_attendance), len(daily_attendance) + periods_ahead).reshape(-1, 1)
            predictions = model.predict(future_X)
            
            predictions = np.clip(predictions, 0, 100)
            
            last_date = daily_attendance['Date'].max()
            future_dates = [last_date + timedelta(days=i+1) for i in range(periods_ahead)]
            
            forecast_df = pd.DataFrame({
                'Date': future_dates,
                'Predicted_Attendance': predictions
            })
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=daily_attendance['Date'],
                y=daily_attendance['Attendance_Rate'],
                mode='lines+markers',
                name='Historical',
                line=dict(color='blue')
            ))
            
            fig.add_trace(go.Scatter(
                x=forecast_df['Date'],
                y=forecast_df['Predicted_Attendance'],
                mode='lines+markers',
                name='Forecast',
                line=dict(color='red', dash='dash')
            ))
            
            fig.update_layout(
                title='Attendance Trend Prediction',
                xaxis_title='Date',
                yaxis_title='Attendance Rate (%)',
                height=400,
                hovermode='x unified'
            )
            
            return fig, forecast_df
            
        except Exception as e:
            return None, None
