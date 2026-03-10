import pandas as pd
import xlsxwriter
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime
import plotly.io as pio
import tempfile
import os

class ExportUtils:
    """Utility class for exporting data in various formats"""
    
    @staticmethod
    def create_excel_report(comprehensive_data, dept_summary, alerts_df, monthly_data=None):
        """Create comprehensive Excel report with multiple sheets"""
        output = BytesIO()
        
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        
        # Define formats
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#4472C4',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })
        
        cell_format = workbook.add_format({
            'border': 1,
            'align': 'left',
            'valign': 'vcenter'
        })
        
        number_format = workbook.add_format({
            'border': 1,
            'align': 'right',
            'valign': 'vcenter',
            'num_format': '#,##0.00'
        })
        
        percent_format = workbook.add_format({
            'border': 1,
            'align': 'right',
            'valign': 'vcenter',
            'num_format': '0.00%'
        })
        
        # Sheet 1: Executive Summary
        summary_sheet = workbook.add_worksheet('Executive Summary')
        summary_sheet.set_column('A:A', 30)
        summary_sheet.set_column('B:B', 20)
        
        row = 0
        summary_sheet.write(row, 0, 'Workforce Analytics Report', workbook.add_format({'bold': True, 'font_size': 16}))
        row += 1
        summary_sheet.write(row, 0, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}', cell_format)
        row += 2
        
        # Key metrics
        summary_sheet.write(row, 0, 'Key Metrics', header_format)
        summary_sheet.write(row, 1, 'Value', header_format)
        row += 1
        
        metrics = [
            ('Total Employees', len(comprehensive_data)),
            ('Average Attendance %', comprehensive_data['Attendance_Percentage'].mean()),
            ('Average Productivity %', comprehensive_data['Productivity_Score'].mean()),
            ('Total Tasks Assigned', comprehensive_data['Tasks_Assigned'].sum()),
            ('Total Tasks Completed', comprehensive_data['Tasks_Completed'].sum()),
            ('Employees with Alerts', len(alerts_df) if alerts_df is not None and not alerts_df.empty else 0)
        ]
        
        for metric_name, metric_value in metrics:
            summary_sheet.write(row, 0, metric_name, cell_format)
            if 'Attendance' in metric_name or 'Productivity' in metric_name:
                summary_sheet.write(row, 1, metric_value / 100, percent_format)
            else:
                summary_sheet.write(row, 1, metric_value, number_format)
            row += 1
        
        # Sheet 2: Employee Details
        emp_sheet = workbook.add_worksheet('Employee Details')
        emp_columns = [
            'EmpID', 'Name', 'Department', 'Role', 'DOJ',
            'Attendance_Percentage', 'Productivity_Score',
            'Tasks_Assigned', 'Tasks_Completed', 'Tasks_InProgress', 'Tasks_Delayed'
        ]
        
        for col_num, col_name in enumerate(emp_columns):
            emp_sheet.write(0, col_num, col_name.replace('_', ' '), header_format)
        
        for row_num, row_data in enumerate(comprehensive_data[emp_columns].values, start=1):
            for col_num, cell_value in enumerate(row_data):
                col_name = emp_columns[col_num]
                if col_name in ['Attendance_Percentage', 'Productivity_Score']:
                    emp_sheet.write(row_num, col_num, cell_value / 100, percent_format)
                elif col_name in ['Tasks_Assigned', 'Tasks_Completed', 'Tasks_InProgress', 'Tasks_Delayed']:
                    emp_sheet.write(row_num, col_num, cell_value, number_format)
                else:
                    emp_sheet.write(row_num, col_num, str(cell_value), cell_format)
        
        emp_sheet.autofit()
        
        # Sheet 3: Department Summary
        dept_sheet = workbook.add_worksheet('Department Summary')
        dept_columns = list(dept_summary.columns)
        
        for col_num, col_name in enumerate(dept_columns):
            dept_sheet.write(0, col_num, col_name.replace('_', ' '), header_format)
        
        for row_num, row_data in enumerate(dept_summary.values, start=1):
            for col_num, cell_value in enumerate(row_data):
                col_name = dept_columns[col_num]
                if 'Avg_Attendance' in col_name or 'Avg_Productivity' in col_name:
                    dept_sheet.write(row_num, col_num, cell_value / 100, percent_format)
                elif isinstance(cell_value, (int, float)) and col_name != 'Department':
                    dept_sheet.write(row_num, col_num, cell_value, number_format)
                else:
                    dept_sheet.write(row_num, col_num, str(cell_value), cell_format)
        
        dept_sheet.autofit()
        
        # Sheet 4: Alerts
        if alerts_df is not None and not alerts_df.empty:
            alert_sheet = workbook.add_worksheet('Performance Alerts')
            alert_columns = list(alerts_df.columns)
            
            for col_num, col_name in enumerate(alert_columns):
                alert_sheet.write(0, col_num, col_name.replace('_', ' '), header_format)
            
            for row_num, row_data in enumerate(alerts_df.values, start=1):
                for col_num, cell_value in enumerate(row_data):
                    alert_sheet.write(row_num, col_num, str(cell_value), cell_format)
            
            alert_sheet.autofit()
        
        # Sheet 5: Monthly Data (if available)
        if monthly_data is not None and not monthly_data.empty:
            monthly_sheet = workbook.add_worksheet('Monthly Report')
            monthly_columns = list(monthly_data.columns)
            
            for col_num, col_name in enumerate(monthly_columns):
                monthly_sheet.write(0, col_num, col_name.replace('_', ' '), header_format)
            
            for row_num, row_data in enumerate(monthly_data.values, start=1):
                for col_num, cell_value in enumerate(row_data):
                    col_name = monthly_columns[col_num]
                    if 'Attendance_Rate' in col_name:
                        monthly_sheet.write(row_num, col_num, cell_value / 100, percent_format)
                    elif isinstance(cell_value, (int, float)) and 'Year' not in col_name and 'Month' not in col_name:
                        monthly_sheet.write(row_num, col_num, cell_value, number_format)
                    else:
                        monthly_sheet.write(row_num, col_num, str(cell_value), cell_format)
            
            monthly_sheet.autofit()
        
        workbook.close()
        output.seek(0)
        
        return output.getvalue()
    
    @staticmethod
    def create_pdf_report(comprehensive_data, dept_summary, alerts_df, charts=None):
        """Create comprehensive PDF report with tables and optional charts"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=1  # Center
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2e5090'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Title
        elements.append(Paragraph('Workforce Analytics Report', title_style))
        elements.append(Paragraph(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}', styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Executive Summary
        elements.append(Paragraph('Executive Summary', heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Employees', str(len(comprehensive_data))],
            ['Average Attendance', f"{comprehensive_data['Attendance_Percentage'].mean():.1f}%"],
            ['Average Productivity', f"{comprehensive_data['Productivity_Score'].mean():.1f}%"],
            ['Total Tasks Assigned', str(int(comprehensive_data['Tasks_Assigned'].sum()))],
            ['Total Tasks Completed', str(int(comprehensive_data['Tasks_Completed'].sum()))],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 20))
        
        # Department Summary
        elements.append(Paragraph('Department Performance Summary', heading_style))
        
        dept_data = [['Department', 'Employees', 'Avg Attendance', 'Avg Productivity']]
        for _, row in dept_summary.iterrows():
            dept_data.append([
                str(row['Department']),
                str(int(row['Employee_Count'])),
                f"{row['Avg_Attendance']:.1f}%",
                f"{row['Avg_Productivity']:.1f}%"
            ])
        
        dept_table = Table(dept_data, colWidths=[1.5*inch, 1.2*inch, 1.5*inch, 1.5*inch])
        dept_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(dept_table)
        elements.append(Spacer(1, 20))
        
        # Performance Alerts
        if alerts_df is not None and not alerts_df.empty:
            elements.append(PageBreak())
            elements.append(Paragraph('Performance Alerts', heading_style))
            
            alert_data = [['Employee ID', 'Name', 'Department', 'Issues']]
            for _, row in alerts_df.head(20).iterrows():  # Limit to top 20
                alert_data.append([
                    str(row['EmpID']),
                    str(row['Name'])[:20],  # Truncate long names
                    str(row['Department']),
                    str(row['Alerts'])[:40]  # Truncate long alert text
                ])
            
            alert_table = Table(alert_data, colWidths=[1*inch, 1.8*inch, 1.2*inch, 2.5*inch])
            alert_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightcoral),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(alert_table)
        else:
            elements.append(Paragraph('✓ No critical performance alerts', styles['Normal']))
        
        # Add charts if provided
        if charts and len(charts) > 0:
            elements.append(PageBreak())
            elements.append(Paragraph('Visual Analytics', heading_style))
            
            for chart_name, fig in charts.items():
                try:
                    # Save plotly figure as image
                    img_bytes = pio.to_image(fig, format='png', width=700, height=400)
                    
                    # Create temporary file
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_file:
                        tmp_file.write(img_bytes)
                        tmp_path = tmp_file.name
                    
                    # Add to PDF
                    img = Image(tmp_path, width=6*inch, height=3.4*inch)
                    elements.append(img)
                    elements.append(Spacer(1, 12))
                    
                    # Clean up temporary file
                    os.unlink(tmp_path)
                except Exception as e:
                    elements.append(Paragraph(f'Chart rendering error: {str(e)}', styles['Normal']))
        
        # Build PDF
        doc.build(elements)
        buffer.seek(0)
        
        return buffer.getvalue()
