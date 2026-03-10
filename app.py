import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import io

from sample_data_generator import generate_all_sample_data
from data_processor import DataProcessor
from visualizations import Visualizations
from export_utils import ExportUtils
from database import DatabaseManager
from calendar_heatmap import CalendarHeatmap
from ai_predictions import AIPredictor
from recommendations import WorkforceRecommendations

st.set_page_config(
    page_title="Workforce Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def initialize_session_state():
    """Initialize session state variables"""
    if 'data_loaded' not in st.session_state:
        st.session_state.data_loaded = False
    if 'processor' not in st.session_state:
        st.session_state.processor = DataProcessor()
    if 'use_sample_data' not in st.session_state:
        st.session_state.use_sample_data = False
    if 'db_manager' not in st.session_state:
        try:
            st.session_state.db_manager = DatabaseManager()
            st.session_state.db_manager.create_tables()
        except Exception as e:
            st.session_state.db_manager = None
            st.warning(f"Database not available: {str(e)}")

def load_sample_data():
    """Load sample data"""
    with st.spinner("Generating sample data..."):
        emp_df, tasks_df, completion_df, attendance_df = generate_all_sample_data(
            num_employees=50, 
            days_back=90
        )
        st.session_state.processor.load_and_clean_data(
            emp_df, tasks_df, completion_df, attendance_df
        )
        
        if st.session_state.db_manager:
            try:
                st.session_state.db_manager.save_all_data(
                    emp_df, tasks_df, completion_df, attendance_df
                )
            except Exception as e:
                st.warning(f"Data loaded but not saved to database: {str(e)}")
        
        st.session_state.data_loaded = True
        st.session_state.use_sample_data = True
        st.success("✅ Sample data loaded successfully!")

def load_uploaded_data(emp_file, tasks_file, completion_file, attendance_file):
    """Load data from uploaded CSV files"""
    try:
        emp_df = pd.read_csv(emp_file)
        tasks_df = pd.read_csv(tasks_file)
        completion_df = pd.read_csv(completion_file)
        attendance_df = pd.read_csv(attendance_file)
        
        st.session_state.processor.load_and_clean_data(
            emp_df, tasks_df, completion_df, attendance_df
        )
        
        if st.session_state.db_manager:
            try:
                st.session_state.db_manager.save_all_data(
                    emp_df, tasks_df, completion_df, attendance_df
                )
            except Exception as e:
                st.warning(f"Data loaded but not saved to database: {str(e)}")
        
        st.session_state.data_loaded = True
        st.session_state.use_sample_data = False
        st.success("✅ Data loaded successfully!")
        return True
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")
        return False

def load_data_from_database():
    """Load data from database if available"""
    if not st.session_state.db_manager:
        return False
    
    try:
        if st.session_state.db_manager.has_data():
            emp_df, tasks_df, completion_df, attendance_df = st.session_state.db_manager.load_all_data()
            if all([df is not None for df in [emp_df, tasks_df, completion_df, attendance_df]]):
                st.session_state.processor.load_and_clean_data(
                    emp_df, tasks_df, completion_df, attendance_df
                )
                st.session_state.data_loaded = True
                return True
        return False
    except Exception as e:
        st.warning(f"Could not load data from database: {str(e)}")
        return False

def show_data_upload_section():
    """Display data upload section"""
    st.header("📤 Data Upload")
    
    if st.session_state.db_manager and st.session_state.db_manager.has_data():
        st.info("💾 Previously saved data found in database")
        if st.button("Load Data from Database", type="secondary", use_container_width=True):
            if load_data_from_database():
                st.success("✅ Data loaded from database!")
                st.rerun()
        st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Use Sample Data")
        st.write("Click below to load pre-generated sample data for demonstration")
        if st.button("Load Sample Data", type="primary", use_container_width=True):
            load_sample_data()
    
    with col2:
        st.subheader("Upload Your CSV Files")
        with st.expander("Upload Data Files", expanded=False):
            emp_file = st.file_uploader("Employee Master Data", type=['csv'], key='emp')
            tasks_file = st.file_uploader("Task Assignment Data", type=['csv'], key='tasks')
            completion_file = st.file_uploader("Task Completion Data", type=['csv'], key='completion')
            attendance_file = st.file_uploader("Attendance Data", type=['csv'], key='attendance')
            
            if st.button("Load Uploaded Data", use_container_width=True):
                if all([emp_file, tasks_file, completion_file, attendance_file]):
                    load_uploaded_data(emp_file, tasks_file, completion_file, attendance_file)
                else:
                    st.warning("⚠️ Please upload all four CSV files")

def show_overview_metrics():
    """Display key metrics overview"""
    processor = st.session_state.processor
    comprehensive_data = processor.get_comprehensive_employee_data()
    
    if comprehensive_data is None:
        st.warning("No data available")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Employees",
            value=len(comprehensive_data),
            delta=None
        )
    
    with col2:
        avg_attendance = comprehensive_data['Attendance_Percentage'].mean()
        st.metric(
            label="Avg Attendance",
            value=f"{avg_attendance:.1f}%",
            delta=None
        )
    
    with col3:
        avg_productivity = comprehensive_data['Productivity_Score'].mean()
        st.metric(
            label="Avg Productivity",
            value=f"{avg_productivity:.1f}%",
            delta=None
        )
    
    with col4:
        total_tasks = comprehensive_data['Tasks_Assigned'].sum()
        st.metric(
            label="Total Tasks",
            value=int(total_tasks),
            delta=None
        )

def show_department_analysis():
    """Display department-wise analysis"""
    st.header("🏢 Department Analysis")
    
    processor = st.session_state.processor
    dept_summary = processor.get_department_summary()
    
    if dept_summary is None or dept_summary.empty:
        st.warning("No department data available")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig = Visualizations.create_department_productivity_chart(dept_summary)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Department Summary")
        st.dataframe(
            dept_summary.style.format({
                'Avg_Attendance': '{:.1f}%',
                'Avg_Productivity': '{:.1f}%',
                'Total_Hours_Worked': '{:.0f}'
            }),
            use_container_width=True,
            height=400
        )

def show_employee_leaderboard():
    """Display employee leaderboard"""
    st.header("🏆 Employee Leaderboard")
    
    processor = st.session_state.processor
    comprehensive_data = processor.get_comprehensive_employee_data()
    
    if comprehensive_data is None or comprehensive_data.empty:
        st.warning("No employee data available")
        return
    
    tab1, tab2, tab3 = st.tabs(["Productivity Leaders", "Attendance Leaders", "Performance Matrix"])
    
    with tab1:
        fig = Visualizations.create_leaderboard_chart(comprehensive_data, 'Productivity_Score')
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        fig = Visualizations.create_leaderboard_chart(comprehensive_data, 'Attendance_Percentage')
        st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        fig = Visualizations.create_employee_performance_scatter(comprehensive_data)
        st.plotly_chart(fig, use_container_width=True)

def show_trends_analysis():
    """Display trend analysis"""
    st.header("📈 Trend Analysis")
    
    processor = st.session_state.processor
    
    col1, col2 = st.columns(2)
    
    with col1:
        if processor.attendance_df is not None:
            fig = Visualizations.create_attendance_trend_chart(processor.attendance_df)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if processor.tasks_df is not None and processor.task_completion_df is not None:
            fig = Visualizations.create_productivity_trend_chart(
                processor.tasks_df, 
                processor.task_completion_df
            )
            st.plotly_chart(fig, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        if processor.task_completion_df is not None:
            fig = Visualizations.create_task_status_pie_chart(processor.task_completion_df)
            st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        if processor.attendance_df is not None and processor.employees_df is not None:
            fig = Visualizations.create_hours_worked_chart(
                processor.attendance_df, 
                processor.employees_df
            )
            st.plotly_chart(fig, use_container_width=True)

def show_alerts_section():
    """Display alerts for employees with issues"""
    st.header("⚠️ Performance Alerts")
    
    processor = st.session_state.processor
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        attendance_threshold = st.slider(
            "Low Attendance Threshold (%)",
            min_value=50,
            max_value=95,
            value=80,
            step=5
        )
    
    with col2:
        productivity_threshold = st.slider(
            "Low Productivity Threshold (%)",
            min_value=40,
            max_value=90,
            value=60,
            step=5
        )
    
    with col3:
        overload_threshold = st.slider(
            "Task Overload Threshold",
            min_value=5,
            max_value=30,
            value=15,
            step=5
        )
    
    alerts_df = processor.identify_alerts(
        attendance_threshold=attendance_threshold,
        productivity_threshold=productivity_threshold,
        overload_threshold=overload_threshold
    )
    
    if alerts_df is not None and not alerts_df.empty:
        st.subheader(f"🚨 {len(alerts_df)} Employees Need Attention")
        
        st.dataframe(
            alerts_df,
            use_container_width=True,
            height=400
        )
        
        csv = alerts_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Alerts Report (CSV)",
            data=csv,
            file_name=f"performance_alerts_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    else:
        st.success("✅ No critical alerts! All employees are performing well.")

def show_employee_details():
    """Display detailed employee information"""
    st.header("👥 Employee Details")
    
    processor = st.session_state.processor
    comprehensive_data = processor.get_comprehensive_employee_data()
    
    if comprehensive_data is None or comprehensive_data.empty:
        st.warning("No employee data available")
        return
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        department_filter = st.multiselect(
            "Filter by Department",
            options=sorted(comprehensive_data['Department'].unique()),
            default=None
        )
    
    filtered_data = comprehensive_data.copy()
    if department_filter:
        filtered_data = filtered_data[filtered_data['Department'].isin(department_filter)]
    
    st.subheader(f"Showing {len(filtered_data)} Employees")
    
    display_columns = [
        'EmpID', 'Name', 'Department', 'Role', 'DOJ',
        'Attendance_Percentage', 'Productivity_Score',
        'Tasks_Assigned', 'Tasks_Completed', 'Tasks_InProgress', 'Tasks_Delayed'
    ]
    
    st.dataframe(
        filtered_data[display_columns].style.format({
            'Attendance_Percentage': '{:.1f}%',
            'Productivity_Score': '{:.1f}%',
            'Tasks_Assigned': '{:.0f}',
            'Tasks_Completed': '{:.0f}',
            'Tasks_InProgress': '{:.0f}',
            'Tasks_Delayed': '{:.0f}'
        }),
        use_container_width=True,
        height=500
    )
    
    csv = filtered_data.to_csv(index=False)
    st.download_button(
        label="📥 Export Employee Data (CSV)",
        data=csv,
        file_name=f"employee_data_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

def show_monthly_report():
    """Display monthly performance report"""
    st.header("📅 Monthly Performance Report")
    
    processor = st.session_state.processor
    
    if processor.attendance_df is None:
        st.warning("No attendance data available")
        return
    
    col1, col2 = st.columns(2)
    
    processor.attendance_df['Date'] = pd.to_datetime(processor.attendance_df['Date'])
    available_years = sorted(processor.attendance_df['Date'].dt.year.unique(), reverse=True)
    
    with col1:
        selected_year = st.selectbox("Select Year", available_years)
    
    with col2:
        selected_month = st.selectbox(
            "Select Month", 
            range(1, 13),
            format_func=lambda x: datetime(2000, x, 1).strftime('%B')
        )
    
    monthly_data = processor.get_monthly_summary(year=selected_year, month=selected_month)
    
    if monthly_data is not None and not monthly_data.empty:
        st.subheader(f"Report for {datetime(selected_year, selected_month, 1).strftime('%B %Y')}")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            avg_attendance = monthly_data['Attendance_Rate'].mean()
            st.metric("Average Attendance", f"{avg_attendance:.1f}%")
        
        with col2:
            total_hours = monthly_data['Total_Hours'].sum()
            st.metric("Total Hours Worked", f"{total_hours:.0f}")
        
        with col3:
            total_employees = len(monthly_data['EmpID'].unique())
            st.metric("Active Employees", total_employees)
        
        st.dataframe(
            monthly_data.style.format({
                'Attendance_Rate': '{:.1f}%',
                'Total_Hours': '{:.1f}'
            }),
            use_container_width=True,
            height=400
        )
        
        csv = monthly_data.to_csv(index=False)
        st.download_button(
            label="📥 Export Monthly Report (CSV)",
            data=csv,
            file_name=f"monthly_report_{selected_year}_{selected_month:02d}.csv",
            mime="text/csv"
        )
    else:
        st.warning("No data available for the selected period")

def main():
    """Main application"""
    initialize_session_state()
    
    st.title("📊 Workforce Attendance & Productivity Analysis Dashboard")
    st.markdown("---")
    
    if not st.session_state.data_loaded:
        show_data_upload_section()
        st.info("👆 Please load data to view the dashboard")
    else:
        with st.sidebar:
            st.header("🔧 Dashboard Controls")
            
            page = st.radio(
                "Select View",
                [
                    "Overview",
                    "Department Analysis",
                    "Employee Leaderboard",
                    "Trends & Analytics",
                    "Performance Alerts",
                    "Employee Details",
                    "Monthly Report",
                    "Calendar Heatmap",
                    "AI Predictions",
                    "Recommendations",
                    "Export Reports"
                ]
            )
            
            st.markdown("---")
            
            if st.button("🔄 Reset Data", use_container_width=True):
                st.session_state.data_loaded = False
                st.session_state.processor = DataProcessor()
                st.rerun()
            
            st.markdown("---")
            st.markdown("### 📋 Data Status")
            st.write(f"**Source:** {'Sample Data' if st.session_state.use_sample_data else 'Uploaded Data'}")
            
            if st.session_state.processor.employees_df is not None:
                st.write(f"**Employees:** {len(st.session_state.processor.employees_df)}")
            if st.session_state.processor.tasks_df is not None:
                st.write(f"**Tasks:** {len(st.session_state.processor.tasks_df)}")
            if st.session_state.processor.attendance_df is not None:
                st.write(f"**Attendance Records:** {len(st.session_state.processor.attendance_df)}")
        
        if page == "Overview":
            show_overview_metrics()
            st.markdown("---")
            show_department_analysis()
        
        elif page == "Department Analysis":
            show_department_analysis()
        
        elif page == "Employee Leaderboard":
            show_employee_leaderboard()
        
        elif page == "Trends & Analytics":
            show_trends_analysis()
        
        elif page == "Performance Alerts":
            show_alerts_section()
        
        elif page == "Employee Details":
            show_employee_details()
        
        elif page == "Monthly Report":
            show_monthly_report()
        
        elif page == "Calendar Heatmap":
            show_calendar_heatmap()
        
        elif page == "AI Predictions":
            show_ai_predictions()
        
        elif page == "Recommendations":
            show_recommendations()
        
        elif page == "Export Reports":
            show_export_reports()

def show_export_reports():
    """Display export reports section with Excel and PDF options"""
    st.header("📤 Export Comprehensive Reports")
    
    processor = st.session_state.processor
    comprehensive_data = processor.get_comprehensive_employee_data()
    dept_summary = processor.get_department_summary()
    alerts_df = processor.identify_alerts()
    
    if comprehensive_data is None:
        st.warning("No data available to export")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Excel Report")
        st.write("Download a comprehensive Excel workbook with multiple sheets:")
        st.write("- Executive Summary")
        st.write("- Employee Details")
        st.write("- Department Summary")
        st.write("- Performance Alerts")
        st.write("- Monthly Report")
        
        if st.button("Generate Excel Report", type="primary", use_container_width=True):
            with st.spinner("Generating Excel report..."):
                try:
                    monthly_data = processor.get_monthly_summary()
                    excel_data = ExportUtils.create_excel_report(
                        comprehensive_data,
                        dept_summary,
                        alerts_df,
                        monthly_data
                    )
                    
                    st.download_button(
                        label="📥 Download Excel Report",
                        data=excel_data,
                        file_name=f"workforce_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                    st.success("✅ Excel report generated successfully!")
                except Exception as e:
                    st.error(f"Error generating Excel report: {str(e)}")
    
    with col2:
        st.subheader("📄 PDF Report")
        st.write("Download a comprehensive PDF report with:")
        st.write("- Executive Summary")
        st.write("- Department Performance")
        st.write("- Performance Alerts")
        st.write("- Visual Charts")
        
        include_charts = st.checkbox("Include Charts in PDF", value=True)
        
        if st.button("Generate PDF Report", type="primary", use_container_width=True):
            with st.spinner("Generating PDF report..."):
                try:
                    charts = None
                    if include_charts:
                        charts = {}
                        if dept_summary is not None:
                            charts['department_chart'] = Visualizations.create_department_productivity_chart(dept_summary)
                        if comprehensive_data is not None:
                            charts['leaderboard'] = Visualizations.create_leaderboard_chart(comprehensive_data, 'Productivity_Score')
                    
                    pdf_data = ExportUtils.create_pdf_report(
                        comprehensive_data,
                        dept_summary,
                        alerts_df,
                        charts
                    )
                    
                    st.download_button(
                        label="📥 Download PDF Report",
                        data=pdf_data,
                        file_name=f"workforce_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    st.success("✅ PDF report generated successfully!")
                except Exception as e:
                    st.error(f"Error generating PDF report: {str(e)}")
    
    st.markdown("---")
    st.subheader("📋 Quick CSV Exports")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        csv_emp = comprehensive_data.to_csv(index=False)
        st.download_button(
            label="📥 Employee Data (CSV)",
            data=csv_emp,
            file_name=f"employee_data_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col2:
        csv_dept = dept_summary.to_csv(index=False)
        st.download_button(
            label="📥 Department Summary (CSV)",
            data=csv_dept,
            file_name=f"department_summary_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col3:
        if alerts_df is not None and not alerts_df.empty:
            csv_alerts = alerts_df.to_csv(index=False)
            st.download_button(
                label="📥 Alerts (CSV)",
                data=csv_alerts,
                file_name=f"performance_alerts_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            st.info("No alerts to export")

def show_calendar_heatmap():
    """Display calendar heatmap view for attendance"""
    st.header("📅 Calendar Heatmap - Attendance Tracking")
    
    processor = st.session_state.processor
    
    if processor.attendance_df is None:
        st.warning("No attendance data available")
        return
    
    processor.attendance_df['Date'] = pd.to_datetime(processor.attendance_df['Date'])
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        view_type = st.radio("View Type", ["All Employees", "Individual Employee"])
    
    with col2:
        available_years = sorted(processor.attendance_df['Date'].dt.year.unique(), reverse=True)
        selected_year = st.selectbox("Year", available_years)
    
    with col3:
        selected_month = st.selectbox(
            "Month",
            range(1, 13),
            format_func=lambda x: datetime(2000, x, 1).strftime('%B')
        )
    
    if view_type == "Individual Employee":
        emp_options = processor.employees_df['EmpID'].tolist()
        selected_emp = st.selectbox("Select Employee", emp_options)
        
        emp_name = processor.employees_df[processor.employees_df['EmpID'] == selected_emp]['Name'].values[0]
        st.subheader(f"Attendance Calendar for {emp_name} ({selected_emp})")
        
        fig = CalendarHeatmap.create_monthly_grid_heatmap(
            processor.attendance_df,
            selected_emp,
            selected_year,
            selected_month
        )
        
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No data available for selected period")
    else:
        fig = CalendarHeatmap.create_attendance_heatmap(
            processor.attendance_df,
            year=selected_year,
            month=selected_month
        )
        
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No data available for selected period")

def show_ai_predictions():
    """Display AI-based predictions"""
    st.header("🤖 AI-Powered Productivity Predictions")
    
    processor = st.session_state.processor
    
    tab1, tab2, tab3 = st.tabs(["Productivity Forecast", "Employee Risk Analysis", "Attendance Predictions"])
    
    with tab1:
        st.subheader("30-Day Productivity Trend Forecast")
        
        if processor.tasks_df is not None and processor.task_completion_df is not None:
            fig, forecast_df = AIPredictor.predict_productivity_trend(
                processor.tasks_df,
                processor.task_completion_df,
                periods_ahead=30
            )
            
            if fig:
                st.plotly_chart(fig, use_container_width=True)
                
                st.write("### Forecast Summary")
                if forecast_df is not None:
                    avg_forecast = forecast_df['Predicted_Rate'].mean()
                    trend = "improving" if forecast_df['Predicted_Rate'].iloc[-1] > forecast_df['Predicted_Rate'].iloc[0] else "declining"
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Average Predicted Rate", f"{avg_forecast:.1f}%")
                    with col2:
                        st.metric("Trend", trend.capitalize())
                    with col3:
                        st.metric("Forecast Period", "30 days")
            else:
                st.warning("Not enough data for prediction (minimum 14 days required)")
        else:
            st.warning("Task data not available for predictions")
    
    with tab2:
        st.subheader("Employee Performance Risk Assessment")
        
        comprehensive_data = processor.get_comprehensive_employee_data()
        if comprehensive_data is not None:
            risk_df = AIPredictor.predict_employee_productivity(comprehensive_data)
            
            if risk_df is not None:
                high_risk = len(risk_df[risk_df['Risk_Level'] == 'High Risk'])
                medium_risk = len(risk_df[risk_df['Risk_Level'] == 'Medium Risk'])
                low_risk = len(risk_df[risk_df['Risk_Level'] == 'Low Risk'])
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("High Risk", high_risk, delta=None, delta_color="inverse")
                with col2:
                    st.metric("Medium Risk", medium_risk)
                with col3:
                    st.metric("Low Risk", low_risk, delta=None, delta_color="normal")
                
                st.write("### Risk Assessment Details")
                
                risk_filter = st.multiselect(
                    "Filter by Risk Level",
                    options=['High Risk', 'Medium Risk', 'Low Risk'],
                    default=['High Risk', 'Medium Risk']
                )
                
                filtered_risk = risk_df[risk_df['Risk_Level'].isin(risk_filter)]
                
                st.dataframe(
                    filtered_risk,
                    use_container_width=True,
                    height=400
                )
                
                csv = filtered_risk.to_csv(index=False)
                st.download_button(
                    label="📥 Download Risk Assessment (CSV)",
                    data=csv,
                    file_name=f"risk_assessment_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
    
    with tab3:
        st.subheader("Attendance Trend Predictions")
        
        if processor.attendance_df is not None:
            emp_options = processor.employees_df['EmpID'].tolist() if processor.employees_df is not None else []
            
            col1, col2 = st.columns([2, 1])
            with col1:
                selected_emp = st.selectbox("Select Employee (or leave for organization-wide)", 
                                          ['All Employees'] + emp_options)
            with col2:
                forecast_days = st.slider("Forecast Days", 7, 30, 14)
            
            emp_id = None if selected_emp == 'All Employees' else selected_emp
            
            fig, forecast_df = AIPredictor.predict_attendance_trend(
                processor.attendance_df,
                emp_id=emp_id,
                periods_ahead=forecast_days
            )
            
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("Not enough data for attendance prediction")
        else:
            st.warning("Attendance data not available")

def show_recommendations():
    """Display workforce optimization recommendations"""
    st.header("💡 Workforce Optimization Recommendations")
    
    processor = st.session_state.processor
    comprehensive_data = processor.get_comprehensive_employee_data()
    dept_summary = processor.get_department_summary()
    alerts_df = processor.identify_alerts()
    
    if comprehensive_data is None:
        st.warning("No data available for generating recommendations")
        return
    
    recommendations = WorkforceRecommendations.generate_recommendations(
        comprehensive_data,
        dept_summary,
        alerts_df
    )
    
    if not recommendations:
        st.success("✅ No major issues identified. Workforce is performing well!")
        return
    
    st.write(f"### {len(recommendations)} Recommendations Generated")
    
    priority_filter = st.multiselect(
        "Filter by Priority",
        options=['High', 'Medium', 'Low'],
        default=['High', 'Medium', 'Low']
    )
    
    filtered_recommendations = [r for r in recommendations if r['Priority'] in priority_filter]
    
    for idx, rec in enumerate(filtered_recommendations, 1):
        priority_color = {
            'High': '🔴',
            'Medium': '🟡',
            'Low': '🟢'
        }
        
        with st.expander(f"{priority_color[rec['Priority']]} {rec['Category']} - {rec['Issue']}", expanded=(idx <= 2)):
            col1, col2 = st.columns([1, 3])
            
            with col1:
                st.markdown(f"**Priority:** {rec['Priority']}")
                st.markdown(f"**Category:** {rec['Category']}")
                st.markdown(f"**Impact:** {rec['Expected_Impact']}")
            
            with col2:
                st.markdown(f"**Recommendation:**")
                st.info(rec['Recommendation'])
                
                st.markdown("**Action Items:**")
                for action in rec['Action_Items']:
                    st.markdown(f"- {action}")
    
    st.markdown("---")
    
    st.subheader("📊 Employee-Specific Recommendations")
    
    if processor.employees_df is not None:
        emp_options = processor.employees_df['EmpID'].tolist()
        selected_emp = st.selectbox("Select Employee for Personalized Recommendations", emp_options)
        
        emp_data = comprehensive_data[comprehensive_data['EmpID'] == selected_emp].iloc[0]
        emp_name = emp_data['Name']
        
        st.write(f"### Recommendations for {emp_name} ({selected_emp})")
        
        emp_recommendations = WorkforceRecommendations.generate_employee_specific_recommendations(emp_data)
        
        if emp_recommendations:
            for rec in emp_recommendations:
                status_color = {
                    'Excellent': '🟢',
                    'Needs Improvement': '🔴',
                    'Below Average': '🟡',
                    'Needs Support': '🟡',
                    'Critical': '🔴',
                    'At Risk': '🔴',
                    'Overloaded': '🔴'
                }
                
                st.markdown(f"{status_color.get(rec['status'], '⚪')} **{rec['area']}:** {rec['status']}")
                st.markdown(f"   ↳ *{rec['action']}*")
                st.markdown("")
        else:
            st.success("✅ Employee is performing well with no specific recommendations")

if __name__ == "__main__":
    main()
