# report_generator.py
import os
import datetime
from typing import List, Dict, Any
import sqlite3
from logger import app_logger

# Try to import optional dependencies
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    app_logger.warning("ReportLab not available. PDF reports disabled.")

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    app_logger.warning("Pandas not available. Excel reports disabled.")

class ReportGenerator:
    """Generate reports in PDF and Excel formats"""
    
    def __init__(self, db):
        self.db = db
        os.makedirs('reports', exist_ok=True)
    
    def generate_parking_report_pdf(self, start_date=None, end_date=None, filename=None):
        """Generate parking report in PDF format"""
        if not REPORTLAB_AVAILABLE:
            return False, "PDF generation not available. Install reportlab package."
        
        try:
            if not filename:
                timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'reports/parking_report_{timestamp}.pdf'
            
            # Get data
            query = '''
                SELECT v.number, v.type, v.user, s.name as slot_name, 
                       v.entry_time, v.exit_time, p.amount
                FROM vehicles v
                LEFT JOIN slots s ON v.slot_id = s.id
                LEFT JOIN payments p ON v.number = p.vehicle_number
            '''
            params = []
            
            if start_date and end_date:
                query += ' WHERE v.entry_time BETWEEN ? AND ?'
                params = [start_date, end_date]
            
            query += ' ORDER BY v.entry_time DESC'
            
            self.db.cursor.execute(query, params)
            data = self.db.cursor.fetchall()
            
            # Create PDF
            doc = SimpleDocTemplate(filename, pagesize=A4)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            story.append(Paragraph("Smart Parking Management System - Parking Report", title_style))
            
            # Date range
            if start_date and end_date:
                date_text = f"Report Period: {start_date} to {end_date}"
            else:
                date_text = f"Report Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Paragraph(date_text, styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Summary statistics
            stats = self.db.get_dashboard_stats()
            summary_data = [
                ['Total Slots', str(stats.get('total_slots', 0))],
                ['Currently Occupied', str(stats.get('occupied_slots', 0))],
                ['Currently Free', str(stats.get('free_slots', 0))],
                ['Total Users', str(stats.get('total_users', 0))],
                ['Today\'s Revenue', f"${stats.get('today_revenue', 0):.2f}"]
            ]
            
            summary_table = Table(summary_data, colWidths=[2*inch, 1*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(Paragraph("Summary Statistics", styles['Heading2']))
            story.append(summary_table)
            story.append(Spacer(1, 20))
            
            # Parking records table
            if data:
                # Prepare table data
                table_data = [['Vehicle Number', 'Type', 'User', 'Slot', 'Entry Time', 'Exit Time', 'Amount']]
                for row in data[:50]:  # Limit to 50 records for PDF
                    table_data.append([
                        str(row[0]),
                        str(row[1]),
                        str(row[2]),
                        str(row[3]) if row[3] else 'N/A',
                        str(row[4]),
                        str(row[5]) if row[5] else 'Still Parked',
                        f"${row[6]:.2f}" if row[6] else 'N/A'
                    ])
                
                # Create table
                table = Table(table_data, colWidths=[0.8*inch, 0.6*inch, 0.8*inch, 0.6*inch, 1.2*inch, 1.2*inch, 0.8*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                story.append(Paragraph("Parking Records (Last 50)", styles['Heading2']))
                story.append(table)
            
            # Build PDF
            doc.build(story)
            
            app_logger.info(f"PDF report generated: {filename}")
            return True, filename
            
        except Exception as e:
            app_logger.error(f"Error generating PDF report: {e}")
            return False, str(e)
    
    def generate_payment_report_excel(self, start_date=None, end_date=None, filename=None):
        """Generate payment report in Excel format"""
        if not PANDAS_AVAILABLE:
            return False, "Excel generation not available. Install pandas and openpyxl packages."
        
        try:
            if not filename:
                timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'reports/payment_report_{timestamp}.xlsx'
            
            # Get payment data
            query = '''
                SELECT p.id, p.vehicle_number, p.amount, p.paid_at, p.duration_hours, 
                       p.generated_by, p.payment_method, v.type as vehicle_type, v.user
                FROM payments p
                LEFT JOIN vehicles v ON p.vehicle_number = v.number
            '''
            params = []
            
            if start_date and end_date:
                query += ' WHERE p.paid_at BETWEEN ? AND ?'
                params = [start_date, end_date]
            
            query += ' ORDER BY p.paid_at DESC'
            
            self.db.cursor.execute(query, params)
            payment_data = self.db.cursor.fetchall()
            
            # Get vehicle data
            self.db.cursor.execute('''
                SELECT number, type, user, entry_time, exit_time
                FROM vehicles
                ORDER BY entry_time DESC
            ''')
            vehicle_data = self.db.cursor.fetchall()
            
            # Get slot data
            self.db.cursor.execute('''
                SELECT name, type_allowed, status, hourly_rate
                FROM slots
                ORDER BY name
            ''')
            slot_data = self.db.cursor.fetchall()
            
            # Create DataFrames
            payment_df = pd.DataFrame(payment_data, columns=[
                'Payment ID', 'Vehicle Number', 'Amount', 'Paid At', 'Duration (Hours)',
                'Generated By', 'Payment Method', 'Vehicle Type', 'User'
            ])
            
            vehicle_df = pd.DataFrame(vehicle_data, columns=[
                'Vehicle Number', 'Type', 'User', 'Entry Time', 'Exit Time'
            ])
            
            slot_df = pd.DataFrame(slot_data, columns=[
                'Slot Name', 'Type Allowed', 'Status', 'Hourly Rate'
            ])
            
            # Write to Excel with multiple sheets
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                payment_df.to_excel(writer, sheet_name='Payments', index=False)
                vehicle_df.to_excel(writer, sheet_name='Vehicles', index=False)
                slot_df.to_excel(writer, sheet_name='Slots', index=False)
                
                # Add summary sheet
                stats = self.db.get_dashboard_stats()
                summary_data = {
                    'Metric': ['Total Slots', 'Free Slots', 'Occupied Slots', 'Total Users', 'Today Revenue'],
                    'Value': [
                        stats.get('total_slots', 0),
                        stats.get('free_slots', 0),
                        stats.get('occupied_slots', 0),
                        stats.get('total_users', 0),
                        f"${stats.get('today_revenue', 0):.2f}"
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            app_logger.info(f"Excel report generated: {filename}")
            return True, filename
            
        except Exception as e:
            app_logger.error(f"Error generating Excel report: {e}")
            return False, str(e)
    
    def generate_receipt_pdf(self, vehicle_number, amount, duration, entry_time, exit_time, slot_name):
        """Generate individual receipt in PDF format"""
        if not REPORTLAB_AVAILABLE:
            return False, "PDF generation not available. Install reportlab package."
        
        try:
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'reports/receipt_{vehicle_number}_{timestamp}.pdf'
            
            doc = SimpleDocTemplate(filename, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'ReceiptTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1
            )
            story.append(Paragraph("PARKING RECEIPT", title_style))
            story.append(Spacer(1, 20))
            
            # Receipt details
            receipt_data = [
                ['Vehicle Number:', vehicle_number],
                ['Slot:', slot_name],
                ['Entry Time:', entry_time],
                ['Exit Time:', exit_time],
                ['Duration:', f"{duration:.2f} hours"],
                ['Amount Paid:', f"${amount:.2f}"],
                ['Payment Date:', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
            ]
            
            receipt_table = Table(receipt_data, colWidths=[2*inch, 3*inch])
            receipt_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(receipt_table)
            story.append(Spacer(1, 30))
            
            # Footer
            footer_text = "Thank you for using Smart Parking Management System!"
            story.append(Paragraph(footer_text, styles['Normal']))
            
            doc.build(story)
            
            app_logger.info(f"Receipt generated: {filename}")
            return True, filename
            
        except Exception as e:
            app_logger.error(f"Error generating receipt: {e}")
            return False, str(e)