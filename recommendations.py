import pandas as pd
import numpy as np

class WorkforceRecommendations:
    """Class to generate workforce optimization recommendations"""
    
    @staticmethod
    def generate_recommendations(comprehensive_data, dept_summary, alerts_df):
        """
        Generate actionable recommendations for workforce optimization
        
        Returns:
        - List of recommendation dictionaries
        """
        recommendations = []
        
        if comprehensive_data is None or comprehensive_data.empty:
            return recommendations
        
        avg_attendance = comprehensive_data['Attendance_Percentage'].mean()
        avg_productivity = comprehensive_data['Productivity_Score'].mean()
        
        if avg_attendance < 85:
            recommendations.append({
                'Category': 'Attendance Management',
                'Priority': 'High',
                'Issue': f'Organization-wide attendance is below target at {avg_attendance:.1f}%',
                'Recommendation': 'Implement attendance improvement program. Consider flexible work arrangements, review leave policies, and identify root causes of absenteeism.',
                'Expected_Impact': 'Increase attendance by 5-10%',
                'Action_Items': [
                    'Conduct employee surveys to understand attendance barriers',
                    'Review and update leave policies',
                    'Implement recognition program for good attendance',
                    'Offer flexible work arrangements where feasible'
                ]
            })
        
        if avg_productivity < 70:
            recommendations.append({
                'Category': 'Productivity Enhancement',
                'Priority': 'High',
                'Issue': f'Average productivity score is {avg_productivity:.1f}%, below industry standards',
                'Recommendation': 'Launch productivity improvement initiative focusing on training, tools, and process optimization.',
                'Expected_Impact': 'Increase productivity by 10-15%',
                'Action_Items': [
                    'Provide skills training and professional development',
                    'Review and streamline work processes',
                    'Invest in productivity tools and automation',
                    'Set clear goals and expectations'
                ]
            })
        
        low_performers = comprehensive_data[
            (comprehensive_data['Productivity_Score'] < 60) | 
            (comprehensive_data['Attendance_Percentage'] < 80)
        ]
        
        if len(low_performers) > 0:
            percentage = len(low_performers) / len(comprehensive_data) * 100
            recommendations.append({
                'Category': 'Employee Performance',
                'Priority': 'High',
                'Issue': f'{len(low_performers)} employees ({percentage:.1f}%) need performance support',
                'Recommendation': 'Implement targeted performance improvement plans with regular coaching and feedback.',
                'Expected_Impact': 'Improve individual performance by 20-30%',
                'Action_Items': [
                    'Schedule one-on-one meetings with underperforming employees',
                    'Create personalized improvement plans',
                    'Assign mentors or coaches',
                    'Provide additional training and resources',
                    'Set up monthly progress reviews'
                ]
            })
        
        if dept_summary is not None and not dept_summary.empty:
            low_performing_depts = dept_summary[
                dept_summary['Avg_Productivity'] < 70
            ]
            
            if not low_performing_depts.empty:
                dept_names = ', '.join(low_performing_depts['Department'].tolist())
                recommendations.append({
                    'Category': 'Department Optimization',
                    'Priority': 'Medium',
                    'Issue': f'Departments with low productivity: {dept_names}',
                    'Recommendation': 'Conduct department-specific analysis and implement targeted interventions.',
                    'Expected_Impact': 'Align department performance with organizational standards',
                    'Action_Items': [
                        'Analyze department workflows and bottlenecks',
                        'Review team composition and workload distribution',
                        'Provide department-specific training',
                        'Consider resource reallocation'
                    ]
                })
        
        high_task_load = comprehensive_data[comprehensive_data['Tasks_InProgress'] > 15]
        
        if len(high_task_load) > 0:
            recommendations.append({
                'Category': 'Workload Balancing',
                'Priority': 'Medium',
                'Issue': f'{len(high_task_load)} employees have excessive task load (>15 tasks in progress)',
                'Recommendation': 'Rebalance workload distribution to prevent burnout and improve efficiency.',
                'Expected_Impact': 'Reduce task completion time by 15-20%',
                'Action_Items': [
                    'Review current task assignments',
                    'Redistribute tasks more evenly across team members',
                    'Implement task prioritization framework',
                    'Consider hiring or temporary support for overloaded departments'
                ]
            })
        
        delayed_tasks = comprehensive_data['Tasks_Delayed'].sum()
        if delayed_tasks > 20:
            recommendations.append({
                'Category': 'Task Management',
                'Priority': 'Medium',
                'Issue': f'{int(delayed_tasks)} tasks are currently delayed',
                'Recommendation': 'Improve task management processes and address blockers.',
                'Expected_Impact': 'Reduce delayed tasks by 40-50%',
                'Action_Items': [
                    'Identify common causes of task delays',
                    'Implement project management tools',
                    'Establish clear deadlines and checkpoints',
                    'Remove organizational blockers',
                    'Improve cross-team communication'
                ]
            })
        
        top_performers = comprehensive_data[
            (comprehensive_data['Productivity_Score'] > 85) & 
            (comprehensive_data['Attendance_Percentage'] > 95)
        ]
        
        if len(top_performers) > 0:
            recommendations.append({
                'Category': 'Talent Retention',
                'Priority': 'High',
                'Issue': f'{len(top_performers)} high-performing employees identified',
                'Recommendation': 'Implement retention strategies to keep top talent engaged and motivated.',
                'Expected_Impact': 'Reduce turnover of high performers by 30-40%',
                'Action_Items': [
                    'Recognize and reward top performers',
                    'Provide career development opportunities',
                    'Offer competitive compensation',
                    'Create challenging assignments',
                    'Establish succession planning'
                ]
            })
        
        if dept_summary is not None and not dept_summary.empty:
            dept_variance = dept_summary['Avg_Productivity'].std()
            if dept_variance > 15:
                recommendations.append({
                    'Category': 'Organizational Alignment',
                    'Priority': 'Low',
                    'Issue': 'Significant performance variance across departments',
                    'Recommendation': 'Standardize best practices and facilitate knowledge sharing across departments.',
                    'Expected_Impact': 'Reduce performance variance by 20-30%',
                    'Action_Items': [
                        'Organize cross-departmental knowledge sharing sessions',
                        'Document and share best practices',
                        'Create internal communities of practice',
                        'Implement consistent performance standards'
                    ]
                })
        
        recommendations.sort(key=lambda x: {'High': 3, 'Medium': 2, 'Low': 1}[x['Priority']], reverse=True)
        
        return recommendations
    
    @staticmethod
    def generate_employee_specific_recommendations(emp_data):
        """
        Generate personalized recommendations for a specific employee
        """
        recommendations = []
        
        attendance = emp_data.get('Attendance_Percentage', 100)
        productivity = emp_data.get('Productivity_Score', 100)
        delayed_tasks = emp_data.get('Tasks_Delayed', 0)
        in_progress = emp_data.get('Tasks_InProgress', 0)
        
        if attendance < 80:
            recommendations.append({
                'area': 'Attendance',
                'status': 'Needs Improvement',
                'action': 'Schedule meeting to discuss attendance issues and provide support'
            })
        elif attendance < 90:
            recommendations.append({
                'area': 'Attendance',
                'status': 'Below Average',
                'action': 'Monitor attendance and offer flexible work options if needed'
            })
        
        if productivity < 60:
            recommendations.append({
                'area': 'Productivity',
                'status': 'Critical',
                'action': 'Implement performance improvement plan with weekly check-ins'
            })
        elif productivity < 75:
            recommendations.append({
                'area': 'Productivity',
                'status': 'Needs Support',
                'action': 'Provide additional training and mentoring'
            })
        
        if delayed_tasks > 3:
            recommendations.append({
                'area': 'Task Completion',
                'status': 'At Risk',
                'action': 'Help prioritize tasks and remove blockers'
            })
        
        if in_progress > 15:
            recommendations.append({
                'area': 'Workload',
                'status': 'Overloaded',
                'action': 'Reduce task assignments and redistribute work'
            })
        
        if attendance > 95 and productivity > 85:
            recommendations.append({
                'area': 'Recognition',
                'status': 'Excellent',
                'action': 'Recognize outstanding performance and discuss career growth'
            })
        
        return recommendations
