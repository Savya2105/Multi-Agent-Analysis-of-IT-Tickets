# # """
# # Report Generation Agent for IT Ticket Analysis
# # """
# # from agents.base_agent import BaseAgent
# # import pandas as pd
# # import plotly.graph_objects as go
# # import plotly.express as px
# # from plotly.subplots import make_subplots
# # from reportlab.lib.pagesizes import letter, A4
# # from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
# # from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# # from reportlab.lib.units import inch
# # from reportlab.lib import colors
# # import io
# # import base64
# # from datetime import datetime, timedelta
# # import json
# # from typing import Dict, Any, List
# # from google import genai
# # import os

# # class ReportGenerator(BaseAgent):
# #     """Agent for generating comprehensive reports and visualizations"""
    
# #     def __init__(self, shared_memory):
# #         super().__init__("ReportGenerator", shared_memory)
# #         self.gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
# #         self.styles = getSampleStyleSheet()
        
# #     def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
# #         """Generate comprehensive report"""
# #         report_type = input_data.get("report_type", "summary")
# #         date_range = input_data.get("date_range", 30)  # days
        
# #         try:
# #             # Gather all ticket data
# #             ticket_data = self._gather_ticket_data(date_range)
            
# #             # Generate analytics
# #             analytics = self._generate_analytics(ticket_data)
            
# #             # Create visualizations
# #             charts = self._create_visualizations(analytics)
            
# #             # Generate insights using LLM
# #             insights = self._generate_insights(analytics)
            
# #             # Create reports
# #             html_report = self._create_html_report(analytics, charts, insights)
# #             pdf_report = self._create_pdf_report(analytics, insights)
            
# #             result = {
# #                 "report_type": report_type,
# #                 "date_range": date_range,
# #                 "analytics": analytics,
# #                 "insights": insights,
# #                 "html_report": html_report,
# #                 "pdf_report": pdf_report,
# #                 "charts": charts,
# #                 "generated_at": str(datetime.now())
# #             }
            
# #             self.log_activity("Report Generation Complete", {
# #                 "report_type": report_type,
# #                 "tickets_analyzed": len(ticket_data)
# #             })
            
# #             return result
            
# #         except Exception as e:
# #             self.logger.error(f"Report generation failed: {e}")
# #             return {"error": str(e)}
    
# #     def _gather_ticket_data(self, date_range: int) -> List[Dict]:
# #         """Gather ticket data from shared memory"""
# #         # Query database for tickets and their analysis results
# #         import sqlite3
        
# #         conn = sqlite3.connect(self.shared_memory.db_path)
        
# #         # Get tickets from the specified date range
# #         cutoff_date = datetime.now() - timedelta(days=date_range)
        
# #         query = """
# #         SELECT t.ticket_id, t.text, t.resolution, t.timestamp, t.status,
# #                ar.agent_name, ar.result
# #         FROM tickets t
# #         LEFT JOIN agent_results ar ON t.ticket_id = ar.ticket_id
# #         WHERE t.timestamp >= ?
# #         ORDER BY t.timestamp DESC
# #         """
        
# #         cursor = conn.execute(query, (cutoff_date,))
# #         rows = cursor.fetchall()
        
# #         # Organize data by ticket
# #         tickets = {}
# #         for row in rows:
# #             ticket_id, text, resolution, timestamp, status, agent_name, result = row
            
# #             if ticket_id not in tickets:
# #                 tickets[ticket_id] = {
# #                     "ticket_id": ticket_id,
# #                     "text": text,
# #                     "resolution": resolution,
# #                     "timestamp": timestamp,
# #                     "status": status,
# #                     "agent_results": {}
# #                 }
            
# #             if agent_name and result:
# #                 tickets[ticket_id]["agent_results"][agent_name] = json.loads(result)
        
# #         conn.close()
# #         return list(tickets.values())
    
# #     def _generate_analytics(self, ticket_data: List[Dict]) -> Dict[str, Any]:
# #         """Generate analytics from ticket data"""
# #         if not ticket_data:
# #             return {"error": "No ticket data available"}
        
# #         # Basic statistics
# #         total_tickets = len(ticket_data)
        
# #         # Sentiment analysis
# #         sentiments = []
# #         sentiment_confidence = []
        
# #         # Root cause analysis
# #         root_causes = []
        
# #         # Solution quality scores
# #         quality_scores = []
        
# #         for ticket in ticket_data:
# #             results = ticket.get("agent_results", {})
            
# #             # Extract sentiment data
# #             if "SentimentAgent" in results:
# #                 sentiment_data = results["SentimentAgent"]
# #                 sentiments.append(sentiment_data.get("sentiment", "neutral"))
# #                 sentiment_confidence.append(sentiment_data.get("confidence", 0.5))
            
# #             # Extract root cause data
# #             if "RootCauseAgent" in results:
# #                 root_cause_data = results["RootCauseAgent"]
# #                 root_causes.append(root_cause_data.get("root_cause", "unknown"))
            
# #             # Extract quality scores
# #             if "SolutionEvaluator" in results:
# #                 quality_data = results["SolutionEvaluator"]
# #                 quality_scores.append(quality_data.get("overall_score", 0.5))
        
# #         # Calculate distributions
# #         sentiment_dist = pd.Series(sentiments).value_counts().to_dict()
# #         root_cause_dist = pd.Series(root_causes).value_counts().to_dict()
        
# #         # Calculate averages
# #         avg_sentiment_confidence = sum(sentiment_confidence) / len(sentiment_confidence) if sentiment_confidence else 0
# #         avg_quality_score = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
# #         # Time series data
# #         df = pd.DataFrame(ticket_data)
# #         if not df.empty and 'timestamp' in df.columns:
# #             df['timestamp'] = pd.to_datetime(df['timestamp'])
# #             df['date'] = df['timestamp'].dt.date
# #             daily_counts = df.groupby('date').size().to_dict()
# #             daily_counts = {str(k): v for k, v in daily_counts.items()}  # Convert dates to strings
# #         else:
# #             daily_counts = {}
        
# #         analytics = {
# #             "total_tickets": total_tickets,
# #             "sentiment_distribution": sentiment_dist,
# #             "root_cause_distribution": root_cause_dist,
# #             "average_sentiment_confidence": round(avg_sentiment_confidence, 3),
# #             "average_quality_score": round(avg_quality_score, 3),
# #             "daily_ticket_counts": daily_counts,
# #             "time_period": f"Last {len(daily_counts)} days"
# #         }
        
# #         return analytics
    
# #     def _create_visualizations(self, analytics: Dict[str, Any]) -> Dict[str, str]:
# #         """Create visualization charts"""
# #         charts = {}
        
# #         try:
# #             # Sentiment Distribution Pie Chart
# #             if analytics["sentiment_distribution"]:
# #                 fig_sentiment = px.pie(
# #                     values=list(analytics["sentiment_distribution"].values()),
# #                     names=list(analytics["sentiment_distribution"].keys()),
# #                     title="Customer Sentiment Distribution"
# #                 )
# #                 charts["sentiment_pie"] = fig_sentiment.to_html(include_plotlyjs='cdn')
            
# #             # Root Cause Distribution Bar Chart
# #             if analytics["root_cause_distribution"]:
# #                 fig_root_cause = px.bar(
# #                     x=list(analytics["root_cause_distribution"].keys()),
# #                     y=list(analytics["root_cause_distribution"].values()),
# #                     title="Root Cause Distribution",
# #                     labels={"x": "Root Cause", "y": "Number of Tickets"}
# #                 )
# #                 fig_root_cause.update_layout(xaxis=dict(tickangle=45))
# #                 charts["root_cause_bar"] = fig_root_cause.to_html(include_plotlyjs='cdn')
            
# #             # Daily Ticket Trend
# #             if analytics["daily_ticket_counts"]:
# #                 dates = list(analytics["daily_ticket_counts"].keys())
# #                 counts = list(analytics["daily_ticket_counts"].values())
                
# #                 fig_trend = px.line(
# #                     x=dates, y=counts,
# #                     title="Daily Ticket Volume Trend",
# #                     labels={"x": "Date", "y": "Number of Tickets"}
# #                 )
# #                 charts["daily_trend"] = fig_trend.to_html(include_plotlyjs='cdn')
            
# #             # Quality Score Distribution
# #             fig_quality = go.Figure()
# #             fig_quality.add_trace(go.Indicator(
# #                 mode="gauge+number",
# #                 value=analytics["average_quality_score"],
# #                 domain={'x': [0, 1], 'y': [0, 1]},
# #                 title={'text': "Average Solution Quality Score"},
# #                 gauge={'axis': {'range': [None, 1]},
# #                        'bar': {'color': "darkblue"},
# #                        'steps': [
# #                            {'range': [0, 0.5], 'color': "lightgray"},
# #                            {'range': [0.5, 0.8], 'color': "yellow"},
# #                            {'range': [0.8, 1], 'color': "green"}],
# #                        'threshold': {'line': {'color': "red", 'width': 4},
# #                                    'thickness': 0.75, 'value': 0.9}}))
            
# #             charts["quality_gauge"] = fig_quality.to_html(include_plotlyjs='cdn')
            
# #         except Exception as e:
# #             self.logger.error(f"Visualization creation failed: {e}")
# #             charts["error"] = f"Visualization error: {str(e)}"
        
# #         return charts
    
# #     def _generate_insights(self, analytics: Dict[str, Any]) -> Dict[str, Any]:
# #         """Generate insights using LLM"""
# #         if not self.gemini_client:
# #             return self._generate_basic_insights(analytics)
        
# #         prompt = f"""
# #         Analyze the following IT support ticket analytics and provide insights:
        
# #         Analytics Data:
# #         {json.dumps(analytics, indent=2)}
        
# #         Please provide:
# #         1. Key findings and trends
# #         2. Areas of concern that need attention  
# #         3. Recommendations for improvement
# #         4. Positive aspects to maintain
        
# #         Format your response as JSON with keys: "key_findings", "concerns", "recommendations", "positives"
# #         """
        
# #         try:
# #             resp = self.gemini_client.models.generate_content(
# #                 model="gemini-2.5-flash",
# #                 contents=prompt,
# #                 config={"temperature": 0.1}
# #             )
# #             result = json.loads(resp.text)
# #             return result
            
# #         except Exception as e:
# #             self.logger.error(f"LLM insights generation failed: {e}")
# #             return self._generate_basic_insights(analytics)
    
# #     def _generate_basic_insights(self, analytics: Dict[str, Any]) -> Dict[str, Any]:
# #         """Generate basic insights without LLM"""
# #         insights = {
# #             "key_findings": [],
# #             "concerns": [],
# #             "recommendations": [],
# #             "positives": []
# #         }
        
# #         # Basic analysis
# #         if analytics["average_quality_score"] < 0.6:
# #             insights["concerns"].append("Average solution quality score is below acceptable threshold")
# #             insights["recommendations"].append("Focus on improving solution quality and resolution processes")
# #         else:
# #             insights["positives"].append("Solution quality scores are meeting expectations")
        
# #         # Sentiment analysis
# #         sentiment_dist = analytics.get("sentiment_distribution", {})
# #         negative_ratio = sentiment_dist.get("negative", 0) / analytics["total_tickets"]
        
# #         if negative_ratio > 0.4:
# #             insights["concerns"].append("High proportion of negative sentiment in tickets")
# #             insights["recommendations"].append("Investigate root causes of customer dissatisfaction")
        
# #         # Root cause analysis
# #         root_causes = analytics.get("root_cause_distribution", {})
# #         if root_causes:
# #             top_cause = max(root_causes.items(), key=lambda x: x[1])
# #             insights["key_findings"].append(f"Most common issue type: {top_cause[0]} ({top_cause[1]} tickets)")
        
# #         return insights
    
# #     def _create_html_report(self, analytics: Dict, charts: Dict, insights: Dict) -> str:
# #         """Create HTML report"""
# #         html_template = f"""
# #         <!DOCTYPE html>
# #         <html>
# #         <head>
# #             <title>IT Ticket Analysis Report</title>
# #             <style>
# #                 body {{ font-family: Arial, sans-serif; margin: 40px; }}
# #                 .header {{ background-color: #f4f4f4; padding: 20px; border-radius: 5px; }}
# #                 .section {{ margin: 30px 0; }}
# #                 .chart {{ margin: 20px 0; }}
# #                 .metric {{ display: inline-block; margin: 10px; padding: 15px; background-color: #e8f4f8; border-radius: 5px; }}
# #                 .insight {{ background-color: #f9f9f9; padding: 15px; margin: 10px 0; border-left: 4px solid #007acc; }}
# #             </style>
# #         </head>
# #         <body>
# #             <div class="header">
# #                 <h1>IT Support Ticket Analysis Report</h1>
# #                 <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
# #                 <p>Analysis Period: {analytics.get('time_period', 'N/A')}</p>
# #             </div>
            
# #             <div class="section">
# #                 <h2>Key Metrics</h2>
# #                 <div class="metric">
# #                     <h3>Total Tickets</h3>
# #                     <p>{analytics['total_tickets']}</p>
# #                 </div>
# #                 <div class="metric">
# #                     <h3>Avg Quality Score</h3>
# #                     <p>{analytics['average_quality_score']}</p>
# #                 </div>
# #                 <div class="metric">
# #                     <h3>Avg Sentiment Confidence</h3>
# #                     <p>{analytics['average_sentiment_confidence']}</p>
# #                 </div>
# #             </div>
            
# #             <div class="section">
# #                 <h2>Visualizations</h2>
# #                 <div class="chart">{charts.get('sentiment_pie', '')}</div>
# #                 <div class="chart">{charts.get('root_cause_bar', '')}</div>
# #                 <div class="chart">{charts.get('daily_trend', '')}</div>
# #                 <div class="chart">{charts.get('quality_gauge', '')}</div>
# #             </div>
            
# #             <div class="section">
# #                 <h2>Insights & Recommendations</h2>
# #                 <div class="insight">
# #                     <h3>Key Findings</h3>
# #                     <ul>
# #                         {''.join([f"<li>{finding}</li>" for finding in insights.get('key_findings', [])])}
# #                     </ul>
# #                 </div>
# #                 <div class="insight">
# #                     <h3>Areas of Concern</h3>
# #                     <ul>
# #                         {''.join([f"<li>{concern}</li>" for concern in insights.get('concerns', [])])}
# #                     </ul>
# #                 </div>
# #                 <div class="insight">
# #                     <h3>Recommendations</h3>
# #                     <ul>
# #                         {''.join([f"<li>{rec}</li>" for rec in insights.get('recommendations', [])])}
# #                     </ul>
# #                 </div>
# #             </div>
# #         </body>
# #         </html>
# #         """
        
# #         return html_template
    
# #     def _create_pdf_report(self, analytics: Dict, insights: Dict) -> str:
# #         """Create PDF report using ReportLab"""
# #         try:
# #             # Create PDF document
# #             buffer = io.BytesIO()
# #             doc = SimpleDocTemplate(buffer, pagesize=A4)
# #             story = []
            
# #             # Title
# #             title_style = ParagraphStyle(
# #                 'CustomTitle',
# #                 parent=self.styles['Heading1'],
# #                 fontSize=18,
# #                 spaceAfter=30,
# #                 alignment=1  # Center alignment
# #             )
            
# #             story.append(Paragraph("IT Support Ticket Analysis Report", title_style))
# #             story.append(Spacer(1, 12))
            
# #             # Report metadata
# #             story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.styles['Normal']))
# #             story.append(Paragraph(f"Analysis Period: {analytics.get('time_period', 'N/A')}", self.styles['Normal']))
# #             story.append(Spacer(1, 20))
            
# #             # Key Metrics Section
# #             story.append(Paragraph("Key Metrics", self.styles['Heading2']))
            
# #             metrics_data = [
# #                 ['Metric', 'Value'],
# #                 ['Total Tickets', str(analytics['total_tickets'])],
# #                 ['Average Quality Score', str(analytics['average_quality_score'])],
# #                 ['Average Sentiment Confidence', str(analytics['average_sentiment_confidence'])]
# #             ]
            
# #             metrics_table = Table(metrics_data)
# #             metrics_table.setStyle(TableStyle([
# #                 ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
# #                 ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
# #                 ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
# #                 ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
# #                 ('FONTSIZE', (0, 0), (-1, 0), 14),
# #                 ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
# #                 ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
# #                 ('GRID', (0, 0), (-1, -1), 1, colors.black)
# #             ]))
            
# #             story.append(metrics_table)
# #             story.append(Spacer(1, 20))
            
# #             # Insights Section
# #             story.append(Paragraph("Key Insights", self.styles['Heading2']))
            
# #             for finding in insights.get('key_findings', []):
# #                 story.append(Paragraph(f"• {finding}", self.styles['Normal']))
            
# #             story.append(Spacer(1, 12))
# #             story.append(Paragraph("Recommendations", self.styles['Heading3']))
            
# #             for rec in insights.get('recommendations', []):
# #                 story.append(Paragraph(f"• {rec}", self.styles['Normal']))
            
# #             # Build PDF
# #             doc.build(story)
# #             buffer.seek(0)
            
# #             # Encode as base64 for storage/transmission
# #             pdf_base64 = base64.b64encode(buffer.getvalue()).decode()
            
# #             # Save to file
# #             timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
# #             filename = f"reports/generated/it_ticket_report_{timestamp}.pdf"
            
# #             with open(filename, 'wb') as f:
# #                 f.write(buffer.getvalue())
            
# #             return filename
            
# #         except Exception as e:
# #             self.logger.error(f"PDF generation failed: {e}")
# #             return f"PDF generation error: {str(e)}"


# """
# Enhanced Report Generation Agent for IT Ticket Analysis
# """

# from agents.base_agent import BaseAgent
# import pandas as pd
# import plotly.graph_objects as go
# import plotly.express as px
# from plotly.subplots import make_subplots
# from reportlab.lib.pagesizes import letter, A4
# from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
# from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# from reportlab.lib.units import inch
# from reportlab.lib import colors
# import os
# from datetime import datetime, timedelta
# import json
# from typing import Dict, Any, List
# import sqlite3
# import numpy as np

# class ReportGenerator(BaseAgent):
#     """Enhanced agent for generating comprehensive reports and visualizations"""
    
#     def __init__(self, shared_memory):
#         super().__init__("ReportGenerator", shared_memory)
#         self.styles = getSampleStyleSheet()
        
#         # Ensure reports directory exists
#         os.makedirs("reports/generated", exist_ok=True)
#         os.makedirs("reports/charts", exist_ok=True)
    
#     def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
#         """Generate comprehensive report"""
#         report_type = input_data.get("report_type", "summary")
#         date_range = input_data.get("date_range", 30)  # days
        
#         try:
#             # Gather all ticket data
#             ticket_data = self._gather_ticket_data(date_range)
            
#             if not ticket_data:
#                 self.logger.warning("No ticket data found for report generation")
#                 return {
#                     "error": "No ticket data available",
#                     "report_type": report_type,
#                     "date_range": date_range,
#                     "generated_at": str(datetime.now())
#                 }
            
#             # Generate analytics
#             analytics = self._generate_analytics(ticket_data)
            
#             # Create visualizations
#             charts = self._create_visualizations(analytics)
            
#             # Generate insights
#             insights = self._generate_insights(analytics)
            
#             # Create reports
#             html_report = self._create_html_report(analytics, charts, insights)
#             pdf_report = self._create_pdf_report(analytics, insights)
            
#             result = {
#                 "report_type": report_type,
#                 "date_range": date_range,
#                 "analytics": analytics,
#                 "insights": insights,
#                 "html_report": html_report,
#                 "pdf_report": pdf_report,
#                 "charts": charts,
#                 "ticket_count": len(ticket_data),
#                 "generated_at": str(datetime.now()),
#                 "status": "success"
#             }
            
#             self.log_activity("Report Generation Complete", {
#                 "report_type": report_type,
#                 "tickets_analyzed": len(ticket_data)
#             })
            
#             return result
            
#         except Exception as e:
#             self.logger.error(f"Report generation failed: {e}")
#             return {
#                 "error": str(e),
#                 "report_type": report_type,
#                 "date_range": date_range,
#                 "generated_at": str(datetime.now()),
#                 "status": "failed"
#             }
    
#     def _gather_ticket_data(self, date_range: int) -> List[Dict]:
#         """Gather ticket data from shared memory with better error handling"""
#         try:
#             conn = sqlite3.connect(self.shared_memory.db_path)
            
#             # Get tickets from the specified date range
#             cutoff_date = datetime.now() - timedelta(days=date_range)
            
#             query = """
#             SELECT t.ticket_id, t.text, t.resolution, t.timestamp, t.status,
#                    ar.agent_name, ar.result
#             FROM tickets t
#             LEFT JOIN agent_results ar ON t.ticket_id = ar.ticket_id
#             WHERE t.timestamp >= ?
#             ORDER BY t.timestamp DESC
#             """
            
#             cursor = conn.execute(query, (cutoff_date,))
#             rows = cursor.fetchall()
            
#             # Organize data by ticket
#             tickets = {}
#             for row in rows:
#                 ticket_id, text, resolution, timestamp, status, agent_name, result = row
                
#                 if ticket_id not in tickets:
#                     tickets[ticket_id] = {
#                         "ticket_id": ticket_id,
#                         "text": text,
#                         "resolution": resolution,
#                         "timestamp": timestamp,
#                         "status": status,
#                         "agent_results": {}
#                     }
                
#                 if agent_name and result:
#                     try:
#                         tickets[ticket_id]["agent_results"][agent_name] = json.loads(result)
#                     except json.JSONDecodeError:
#                         self.logger.warning(f"Failed to parse result for {agent_name} on {ticket_id}")
            
#             conn.close()
#             return list(tickets.values())
            
#         except Exception as e:
#             self.logger.error(f"Failed to gather ticket data: {e}")
#             return []
    
#     def _generate_analytics(self, ticket_data: List[Dict]) -> Dict[str, Any]:
#         """Generate comprehensive analytics from ticket data"""
#         if not ticket_data:
#             return {
#                 "error": "No ticket data available",
#                 "total_tickets": 0,
#                 "sentiment_distribution": {},
#                 "root_cause_distribution": {},
#                 "average_sentiment_confidence": 0.0,
#                 "average_quality_score": 0.0,
#                 "daily_ticket_counts": {},
#                 "time_period": f"Last 0 days"
#             }
        
#         # Basic statistics
#         total_tickets = len(ticket_data)
        
#         # Initialize collectors
#         sentiments = []
#         sentiment_confidence = []
#         root_causes = []
#         quality_scores = []
#         resolution_times = []
        
#         for ticket in ticket_data:
#             results = ticket.get("agent_results", {})
            
#             # Extract sentiment data
#             if "SentimentAgent" in results:
#                 sentiment_data = results["SentimentAgent"]
#                 sentiments.append(sentiment_data.get("sentiment", "neutral"))
#                 sentiment_confidence.append(sentiment_data.get("confidence", 0.5))
#             else:
#                 sentiments.append("neutral")
#                 sentiment_confidence.append(0.5)
            
#             # Extract root cause data
#             if "RootCauseAgent" in results:
#                 root_cause_data = results["RootCauseAgent"]
#                 root_causes.append(root_cause_data.get("root_cause", "unknown"))
#             else:
#                 root_causes.append("unknown")
            
#             # Extract quality scores
#             if "SolutionEvaluator" in results:
#                 quality_data = results["SolutionEvaluator"]
#                 quality_scores.append(quality_data.get("overall_score", 0.5))
#             else:
#                 quality_scores.append(0.5)
        
#         # Calculate distributions
#         sentiment_dist = pd.Series(sentiments).value_counts().to_dict()
#         root_cause_dist = pd.Series(root_causes).value_counts().to_dict()
        
#         # Calculate averages
#         avg_sentiment_confidence = np.mean(sentiment_confidence) if sentiment_confidence else 0
#         avg_quality_score = np.mean(quality_scores) if quality_scores else 0
        
#         # Time series data
#         try:
#             df = pd.DataFrame(ticket_data)
#             if not df.empty and 'timestamp' in df.columns:
#                 df['timestamp'] = pd.to_datetime(df['timestamp'])
#                 df['date'] = df['timestamp'].dt.date
#                 daily_counts = df.groupby('date').size().to_dict()
#                 daily_counts = {str(k): v for k, v in daily_counts.items()}
#             else:
#                 daily_counts = {}
#         except Exception as e:
#             self.logger.warning(f"Failed to generate time series data: {e}")
#             daily_counts = {}
        
#         # Additional metrics
#         priority_distribution = {}
#         for ticket in ticket_data:
#             # Extract priority if available (from ticket text analysis)
#             text = ticket.get("text", "").lower()
#             if any(word in text for word in ["urgent", "critical", "emergency"]):
#                 priority = "high"
#             elif any(word in text for word in ["important", "asap"]):
#                 priority = "medium"
#             else:
#                 priority = "low"
            
#             priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
        
#         analytics = {
#             "total_tickets": total_tickets,
#             "sentiment_distribution": sentiment_dist,
#             "root_cause_distribution": root_cause_dist,
#             "priority_distribution": priority_distribution,
#             "average_sentiment_confidence": round(avg_sentiment_confidence, 3),
#             "average_quality_score": round(avg_quality_score, 3),
#             "daily_ticket_counts": daily_counts,
#             "time_period": f"Last {len(daily_counts)} days",
#             "quality_score_distribution": {
#                 "excellent": len([s for s in quality_scores if s >= 0.8]),
#                 "good": len([s for s in quality_scores if 0.6 <= s < 0.8]),
#                 "needs_improvement": len([s for s in quality_scores if s < 0.6])
#             },
#             "metrics": {
#                 "sentiment_confidence_std": round(np.std(sentiment_confidence), 3) if sentiment_confidence else 0,
#                 "quality_score_std": round(np.std(quality_scores), 3) if quality_scores else 0,
#                 "most_common_sentiment": max(sentiment_dist.items(), key=lambda x: x[1])[0] if sentiment_dist else "neutral",
#                 "most_common_root_cause": max(root_cause_dist.items(), key=lambda x: x[1])[0] if root_cause_dist else "unknown"
#             }
#         }
        
#         return analytics
    
#     def _create_visualizations(self, analytics: Dict[str, Any]) -> Dict[str, str]:
#         """Create comprehensive visualization charts"""
#         charts = {}
        
#         try:
#             # 1. Sentiment Distribution Pie Chart
#             if analytics["sentiment_distribution"]:
#                 fig_sentiment = px.pie(
#                     values=list(analytics["sentiment_distribution"].values()),
#                     names=list(analytics["sentiment_distribution"].keys()),
#                     title="Customer Sentiment Distribution",
#                     color_discrete_map={
#                         'positive': '#2E8B57',
#                         'neutral': '#FFD700',
#                         'negative': '#DC143C'
#                     }
#                 )
#                 fig_sentiment.update_traces(textposition='inside', textinfo='percent+label')
#                 charts["sentiment_pie"] = fig_sentiment.to_html(include_plotlyjs='cdn')
            
#             # 2. Root Cause Distribution Bar Chart
#             if analytics["root_cause_distribution"]:
#                 fig_root_cause = px.bar(
#                     x=list(analytics["root_cause_distribution"].keys()),
#                     y=list(analytics["root_cause_distribution"].values()),
#                     title="Root Cause Distribution",
#                     labels={"x": "Root Cause Category", "y": "Number of Tickets"},
#                     color=list(analytics["root_cause_distribution"].values()),
#                     color_continuous_scale="viridis"
#                 )
#                 fig_root_cause.update_layout(
#                     xaxis=dict(tickangle=45),
#                     showlegend=False
#                 )
#                 charts["root_cause_bar"] = fig_root_cause.to_html(include_plotlyjs='cdn')
            
#             # 3. Daily Ticket Trend Line Chart
#             if analytics["daily_ticket_counts"]:
#                 dates = list(analytics["daily_ticket_counts"].keys())
#                 counts = list(analytics["daily_ticket_counts"].values())
                
#                 fig_trend = px.line(
#                     x=dates, y=counts,
#                     title="Daily Ticket Volume Trend",
#                     labels={"x": "Date", "y": "Number of Tickets"},
#                     markers=True
#                 )
#                 fig_trend.update_traces(line_color='#1f77b4', line_width=3)
#                 fig_trend.update_layout(hovermode='x unified')
#                 charts["daily_trend"] = fig_trend.to_html(include_plotlyjs='cdn')
            
#             # 4. Quality Score Gauge
#             fig_quality = go.Figure(go.Indicator(
#                 mode="gauge+number+delta",
#                 value=analytics["average_quality_score"],
#                 domain={'x': [0, 1], 'y': [0, 1]},
#                 title={'text': "Average Solution Quality Score"},
#                 delta={'reference': 0.8, 'increasing': {'color': "green"}, 'decreasing': {'color': "red"}},
#                 gauge={
#                     'axis': {'range': [None, 1]},
#                     'bar': {'color': "darkblue"},
#                     'steps': [
#                         {'range': [0, 0.5], 'color': "lightgray"},
#                         {'range': [0.5, 0.8], 'color': "yellow"},
#                         {'range': [0.8, 1], 'color': "green"}
#                     ],
#                     'threshold': {
#                         'line': {'color': "red", 'width': 4},
#                         'thickness': 0.75,
#                         'value': 0.9
#                     }
#                 }
#             ))
#             fig_quality.update_layout(height=400)
#             charts["quality_gauge"] = fig_quality.to_html(include_plotlyjs='cdn')
            
#             # 5. Priority Distribution
#             if analytics["priority_distribution"]:
#                 fig_priority = px.bar(
#                     x=list(analytics["priority_distribution"].keys()),
#                     y=list(analytics["priority_distribution"].values()),
#                     title="Ticket Priority Distribution",
#                     color=list(analytics["priority_distribution"].keys()),
#                     color_discrete_map={
#                         'high': '#DC143C',
#                         'medium': '#FFD700',
#                         'low': '#2E8B57'
#                     }
#                 )
#                 charts["priority_bar"] = fig_priority.to_html(include_plotlyjs='cdn')
            
#             # 6. Quality Score Distribution
#             quality_dist = analytics["quality_score_distribution"]
#             fig_quality_dist = px.pie(
#                 values=list(quality_dist.values()),
#                 names=list(quality_dist.keys()),
#                 title="Solution Quality Distribution",
#                 color_discrete_map={
#                     'excellent': '#2E8B57',
#                     'good': '#FFD700',
#                     'needs_improvement': '#DC143C'
#                 }
#             )
#             charts["quality_distribution_pie"] = fig_quality_dist.to_html(include_plotlyjs='cdn')
            
#         except Exception as e:
#             self.logger.error(f"Visualization creation failed: {e}")
#             charts["error"] = f"Visualization error: {str(e)}"
        
#         return charts
    
#     def _generate_insights(self, analytics: Dict[str, Any]) -> Dict[str, Any]:
#         """Generate actionable insights from analytics data"""
#         insights = {
#             "key_findings": [],
#             "concerns": [],
#             "recommendations": [],
#             "positives": []
#         }
        
#         # Key findings
#         total_tickets = analytics["total_tickets"]
#         insights["key_findings"].append(f"Analyzed {total_tickets} tickets in the specified period")
        
#         if analytics["metrics"]["most_common_sentiment"] != "neutral":
#             insights["key_findings"].append(
#                 f"Most common customer sentiment: {analytics['metrics']['most_common_sentiment']}"
#             )
        
#         if analytics["metrics"]["most_common_root_cause"] != "unknown":
#             insights["key_findings"].append(
#                 f"Most frequent issue category: {analytics['metrics']['most_common_root_cause']}"
#             )
        
#         # Quality analysis
#         avg_quality = analytics["average_quality_score"]
#         if avg_quality < 0.6:
#             insights["concerns"].append("Average solution quality score is below acceptable threshold (0.6)")
#             insights["recommendations"].append("Focus on improving solution quality and resolution processes")
#         elif avg_quality >= 0.8:
#             insights["positives"].append("Excellent solution quality scores - maintain current standards")
#         else:
#             insights["positives"].append("Solution quality scores are meeting expectations")
        
#         # Sentiment analysis
#         sentiment_dist = analytics["sentiment_distribution"]
#         if sentiment_dist:
#             negative_ratio = sentiment_dist.get("negative", 0) / total_tickets
#             positive_ratio = sentiment_dist.get("positive", 0) / total_tickets
            
#             if negative_ratio > 0.4:
#                 insights["concerns"].append("High proportion of negative sentiment in tickets (>40%)")
#                 insights["recommendations"].append("Investigate root causes of customer dissatisfaction")
#             elif positive_ratio > 0.5:
#                 insights["positives"].append("Majority of tickets show positive customer sentiment")
        
#         # Root cause analysis
#         root_causes = analytics["root_cause_distribution"]
#         if root_causes:
#             unknown_ratio = root_causes.get("unknown", 0) / total_tickets
#             if unknown_ratio > 0.3:
#                 insights["concerns"].append("High proportion of tickets with unknown root causes (>30%)")
#                 insights["recommendations"].append("Improve root cause identification processes")
            
#             # Identify top issues
#             sorted_causes = sorted(root_causes.items(), key=lambda x: x[1], reverse=True)
#             if len(sorted_causes) > 1 and sorted_causes[0][0] != "unknown":
#                 top_cause = sorted_causes[0]
#                 insights["recommendations"].append(
#                     f"Focus on resolving {top_cause[0]} issues ({top_cause[1]} tickets)"
#                 )
        
#         # Confidence analysis
#         avg_sentiment_confidence = analytics["average_sentiment_confidence"]
#         if avg_sentiment_confidence < 0.7:
#             insights["concerns"].append("Low confidence in sentiment analysis results")
#             insights["recommendations"].append("Consider improving sentiment analysis models")
        
#         # Daily volume analysis
#         daily_counts = analytics["daily_ticket_counts"]
#         if daily_counts:
#             counts = list(daily_counts.values())
#             if len(counts) > 1:
#                 recent_avg = np.mean(counts[-3:]) if len(counts) >= 3 else np.mean(counts)
#                 overall_avg = np.mean(counts)
                
#                 if recent_avg > overall_avg * 1.2:
#                     insights["concerns"].append("Recent increase in ticket volume detected")
#                     insights["recommendations"].append("Monitor workload and resource allocation")
#                 elif recent_avg < overall_avg * 0.8:
#                     insights["positives"].append("Recent decrease in ticket volume - good trend")
        
#         return insights
    
#     def _create_html_report(self, analytics: Dict, charts: Dict, insights: Dict) -> str:
#         """Create comprehensive HTML report"""
        
#         # Generate summary statistics
#         total_tickets = analytics["total_tickets"]
#         avg_quality = analytics["average_quality_score"]
#         avg_confidence = analytics["average_sentiment_confidence"]
#         time_period = analytics["time_period"]
        
#         # Build charts HTML
#         charts_html = ""
#         for chart_name, chart_html in charts.items():
#             if chart_name != "error":
#                 charts_html += f'<div class="chart-container">{chart_html}</div>\n'
        
#         # Build insights HTML
#         def build_insights_section(title, items, css_class):
#             if not items:
#                 return ""
#             items_html = "".join([f"<li>{item}</li>" for item in items])
#             return f'''
#             <div class="{css_class}">
#                 <h3>{title}</h3>
#                 <ul>{items_html}</ul>
#             </div>
#             '''
        
#         insights_html = ""
#         insights_html += build_insights_section("Key Findings", insights["key_findings"], "insights-section key-findings")
#         insights_html += build_insights_section("Areas of Concern", insights["concerns"], "insights-section concerns")
#         insights_html += build_insights_section("Recommendations", insights["recommendations"], "insights-section recommendations")
#         insights_html += build_insights_section("Positive Aspects", insights["positives"], "insights-section positives")
        
#         html_template = f"""
#         <!DOCTYPE html>
#         <html lang="en">
#         <head>
#             <meta charset="UTF-8">
#             <meta name="viewport" content="width=device-width, initial-scale=1.0">
#             <title>IT Ticket Analysis Report</title>
#             <style>
#                 body {{
#                     font-family: 'Arial', sans-serif;
#                     margin: 0;
#                     padding: 20px;
#                     background-color: #f5f5f5;
#                     color: #333;
#                 }}
#                 .container {{
#                     max-width: 1200px;
#                     margin: 0 auto;
#                     background: white;
#                     padding: 30px;
#                     border-radius: 10px;
#                     box-shadow: 0 0 20px rgba(0,0,0,0.1);
#                 }}
#                 .header {{
#                     text-align: center;
#                     border-bottom: 3px solid #007acc;
#                     padding-bottom: 20px;
#                     margin-bottom: 30px;
#                 }}
#                 .header h1 {{
#                     color: #007acc;
#                     margin: 0;
#                     font-size: 2.5em;
#                 }}
#                 .header .subtitle {{
#                     color: #666;
#                     margin: 10px 0;
#                 }}
#                 .summary-grid {{
#                     display: grid;
#                     grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
#                     gap: 20px;
#                     margin: 30px 0;
#                 }}
#                 .summary-card {{
#                     background: linear-gradient(135deg, #007acc, #0056b3);
#                     color: white;
#                     padding: 20px;
#                     border-radius: 10px;
#                     text-align: center;
#                     box-shadow: 0 4px 15px rgba(0,122,204,0.3);
#                 }}
#                 .summary-card h3 {{
#                     margin: 0 0 10px 0;
#                     font-size: 1.1em;
#                     opacity: 0.9;
#                 }}
#                 .summary-card .value {{
#                     font-size: 2.5em;
#                     font-weight: bold;
#                     margin: 10px 0;
#                 }}
#                 .chart-container {{
#                     margin: 30px 0;
#                     padding: 20px;
#                     background: #fafafa;
#                     border-radius: 10px;
#                     box-shadow: 0 2px 10px rgba(0,0,0,0.05);
#                 }}
#                 .insights-container {{
#                     margin: 40px 0;
#                 }}
#                 .insights-section {{
#                     margin: 20px 0;
#                     padding: 20px;
#                     border-radius: 10px;
#                 }}
#                 .key-findings {{ background: #e3f2fd; border-left: 5px solid #2196f3; }}
#                 .concerns {{ background: #ffebee; border-left: 5px solid #f44336; }}
#                 .recommendations {{ background: #fff3e0; border-left: 5px solid #ff9800; }}
#                 .positives {{ background: #e8f5e8; border-left: 5px solid #4caf50; }}
#                 .insights-section h3 {{
#                     margin: 0 0 15px 0;
#                     font-size: 1.3em;
#                 }}
#                 .insights-section ul {{
#                     margin: 0;
#                     padding-left: 20px;
#                 }}
#                 .insights-section li {{
#                     margin: 8px 0;
#                     line-height: 1.5;
#                 }}
#                 .footer {{
#                     margin-top: 40px;
#                     padding-top: 20px;
#                     border-top: 1px solid #ddd;
#                     text-align: center;
#                     color: #666;
#                 }}
#             </style>
#         </head>
#         <body>
#             <div class="container">
#                 <div class="header">
#                     <h1>IT Ticket Analysis Report</h1>
#                     <div class="subtitle">Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
#                     <div class="subtitle">Analysis Period: {time_period}</div>
#                 </div>
                
#                 <div class="summary-grid">
#                     <div class="summary-card">
#                         <h3>Total Tickets</h3>
#                         <div class="value">{total_tickets}</div>
#                     </div>
#                     <div class="summary-card">
#                         <h3>Avg Quality Score</h3>
#                         <div class="value">{avg_quality:.2f}</div>
#                     </div>
#                     <div class="summary-card">
#                         <h3>Sentiment Confidence</h3>
#                         <div class="value">{avg_confidence:.2f}</div>
#                     </div>
#                 </div>
                
#                 <div class="charts-section">
#                     <h2>Analytics Dashboard</h2>
#                     {charts_html}
#                 </div>
                
#                 <div class="insights-container">
#                     <h2>Insights & Recommendations</h2>
#                     {insights_html}
#                 </div>
                
#                 <div class="footer">
#                     <p>Report generated by IT Ticket Analysis System | 
#                     <strong>Total Processing Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
#                 </div>
#             </div>
#         </body>
#         </html>
#         """
        
#         # Save HTML report
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         html_filename = f"reports/generated/it_ticket_report_{timestamp}.html"
        
#         with open(html_filename, 'w', encoding='utf-8') as f:
#             f.write(html_template)
        
#         return html_filename
    
#     def _create_pdf_report(self, analytics: Dict, insights: Dict) -> str:
#         """Create PDF report using ReportLab"""
#         try:
#             timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#             pdf_filename = f"reports/generated/it_ticket_report_{timestamp}.pdf"
            
#             doc = SimpleDocTemplate(pdf_filename, pagesize=letter)
#             story = []
            
#             # Title
#             title_style = ParagraphStyle(
#                 'CustomTitle',
#                 parent=self.styles['Heading1'],
#                 fontSize=24,
#                 spaceAfter=30,
#                 textColor=colors.HexColor('#007acc'),
#                 alignment=1  # Center
#             )
            
#             story.append(Paragraph("IT Ticket Analysis Report", title_style))
#             story.append(Spacer(1, 12))
            
#             # Subtitle
#             subtitle_style = ParagraphStyle(
#                 'CustomSubtitle',
#                 parent=self.styles['Normal'],
#                 fontSize=12,
#                 textColor=colors.grey,
#                 alignment=1
#             )
            
#             story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
#             story.append(Paragraph(f"Analysis Period: {analytics.get('time_period', 'N/A')}", subtitle_style))
#             story.append(Spacer(1, 30))
            
#             # Summary Statistics Table
#             story.append(Paragraph("Summary Statistics", self.styles['Heading2']))
            
#             summary_data = [
#                 ['Metric', 'Value'],
#                 ['Total Tickets', str(analytics['total_tickets'])],
#                 ['Average Quality Score', f"{analytics['average_quality_score']:.3f}"],
#                 ['Average Sentiment Confidence', f"{analytics['average_sentiment_confidence']:.3f}"],
#                 ['Time Period', analytics['time_period']]
#             ]
            
#             summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
#             summary_table.setStyle(TableStyle([
#                 ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#007acc')),
#                 ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
#                 ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#                 ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#                 ('FONTSIZE', (0, 0), (-1, 0), 12),
#                 ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
#                 ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
#                 ('GRID', (0, 0), (-1, -1), 1, colors.black)
#             ]))
            
#             story.append(summary_table)
#             story.append(Spacer(1, 20))
            
#             # Insights sections
#             for section_name, section_title in [
#                 ('key_findings', 'Key Findings'),
#                 ('concerns', 'Areas of Concern'),
#                 ('recommendations', 'Recommendations'),
#                 ('positives', 'Positive Aspects')
#             ]:
#                 if insights[section_name]:
#                     story.append(Paragraph(section_title, self.styles['Heading3']))
#                     for item in insights[section_name]:
#                         story.append(Paragraph(f"• {item}", self.styles['Normal']))
#                         story.append(Spacer(1, 6))
#                     story.append(Spacer(1, 15))
            
#             # Build PDF
#             doc.build(story)
#             return pdf_filename
            
#         except Exception as e:
#             self.logger.error(f"PDF generation failed: {e}")
#             return f"PDF generation failed: {str(e)}"

"""
Simple Report Generation Agent - PDF Only, No Batch Processing
"""
from agents.base_agent import BaseAgent
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime, timedelta
import json
from typing import Dict, Any, List
from google import genai
import os

class ReportGenerator(BaseAgent):
    """Agent for generating PDF reports from database tickets - Simple approach"""
    
    def __init__(self, shared_memory):
        super().__init__("ReportGenerator", shared_memory)
        self.gemini_client = self._initialize_gemini()
        self.styles = getSampleStyleSheet()
        
    def _initialize_gemini(self):
        """Initialize Gemini with proper error handling"""
        try:
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                return genai.Client(api_key=api_key)
            else:
                self.logger.warning("GEMINI_API_KEY not found")
                return None
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {e}")
            return None
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate PDF report from database tickets"""
        report_type = input_data.get("report_type", "summary")
        date_range = input_data.get("date_range", 30)  # days
        
        try:
            # Gather ticket data from database
            ticket_data = self._gather_ticket_data(date_range)
            if not ticket_data:
                return {"error": "No ticket data available for analysis"}
            
            # Generate analytics
            analytics = self._generate_analytics(ticket_data)
            
            # Generate insights using LLM
            insights = self._generate_insights(analytics)
            
            # Create PDF report only
            pdf_report = self._create_pdf_report(analytics, insights)
            
            result = {
                "report_type": report_type,
                "date_range": date_range,
                "ticket_count": len(ticket_data),
                "analytics": analytics,
                "insights": insights,
                "pdf_report": pdf_report,
                "generated_at": str(datetime.now())
            }
            
            self.log_activity("Report Generation Complete", {
                "report_type": report_type,
                "tickets_analyzed": len(ticket_data)
            })
            
            return result
            
        except Exception as e:
            self.logger.error(f"Report generation failed: {e}")
            return {"error": str(e)}
    
    def _gather_ticket_data(self, date_range: int) -> List[Dict]:
        """Gather ticket data from shared memory database"""
        import sqlite3
        conn = sqlite3.connect(self.shared_memory.db_path)
        
        cutoff_date = datetime.now() - timedelta(days=date_range)
        query = """
        SELECT t.ticket_id, t.text, t.resolution, t.timestamp, t.status,
               ar.agent_name, ar.result
        FROM tickets t
        LEFT JOIN agent_results ar ON t.ticket_id = ar.ticket_id
        WHERE t.timestamp >= ?
        ORDER BY t.timestamp DESC
        """
        
        cursor = conn.execute(query, (cutoff_date,))
        rows = cursor.fetchall()
        
        # Organize data by ticket
        tickets = {}
        for row in rows:
            ticket_id, text, resolution, timestamp, status, agent_name, result = row
            if ticket_id not in tickets:
                tickets[ticket_id] = {
                    "ticket_id": ticket_id,
                    "text": text,
                    "resolution": resolution,
                    "timestamp": timestamp,
                    "status": status,
                    "agent_results": {}
                }
            if agent_name and result:
                tickets[ticket_id]["agent_results"][agent_name] = json.loads(result)
        
        conn.close()
        return list(tickets.values())
    
    def _generate_analytics(self, ticket_data: List[Dict]) -> Dict[str, Any]:
        """Generate analytics from ticket data"""
        if not ticket_data:
            return {"error": "No ticket data available"}
        
        total_tickets = len(ticket_data)
        
        # Extract data for analysis
        sentiments = []
        sentiment_confidence = []
        root_causes = []
        quality_scores = []
        
        for ticket in ticket_data:
            results = ticket.get("agent_results", {})
            
            # Extract sentiment data
            if "SentimentAgent" in results:
                sentiment_data = results["SentimentAgent"]
                sentiments.append(sentiment_data.get("sentiment", "neutral"))
                sentiment_confidence.append(sentiment_data.get("confidence", 0.5))
            
            # Extract root cause data
            if "RootCauseAgent" in results:
                root_cause_data = results["RootCauseAgent"]
                root_causes.append(root_cause_data.get("root_cause", "unknown"))
            
            # Extract quality scores
            if "SolutionEvaluator" in results:
                quality_data = results["SolutionEvaluator"]
                quality_scores.append(quality_data.get("overall_score", 0.5))
        
        # Calculate distributions
        sentiment_dist = pd.Series(sentiments).value_counts().to_dict() if sentiments else {}
        root_cause_dist = pd.Series(root_causes).value_counts().to_dict() if root_causes else {}
        
        # Calculate averages
        avg_sentiment_confidence = sum(sentiment_confidence) / len(sentiment_confidence) if sentiment_confidence else 0
        avg_quality_score = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        # Time series data
        df = pd.DataFrame(ticket_data)
        if not df.empty and 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['date'] = df['timestamp'].dt.date
            daily_counts = df.groupby('date').size().to_dict()
            daily_counts = {str(k): v for k, v in daily_counts.items()}  # Convert dates to strings
        else:
            daily_counts = {}
        
        analytics = {
            "total_tickets": total_tickets,
            "sentiment_distribution": sentiment_dist,
            "root_cause_distribution": root_cause_dist,
            "average_sentiment_confidence": round(avg_sentiment_confidence, 3),
            "average_quality_score": round(avg_quality_score, 3),
            "daily_ticket_counts": daily_counts,
            "time_period": f"Last {len(daily_counts)} days" if daily_counts else f"Last {date_range} days"
        }
        
        return analytics
    
    def _generate_insights(self, analytics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights using LLM or basic analysis"""
        if not self.gemini_client:
            return self._generate_basic_insights(analytics)
        
        prompt = f"""
        Analyze the following IT support ticket analytics and provide insights:
        
        Analytics Data:
        {json.dumps(analytics, indent=2)}
        
        Please provide:
        1. Key findings and trends
        2. Areas of concern that need attention
        3. Recommendations for improvement
        4. Positive aspects to maintain
        
        Format your response as JSON with keys: "key_findings", "concerns", "recommendations", "positives"
        """
        
        try:
            resp = self.gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"temperature": 0.1}
            )
            result = json.loads(resp.text)
            return result
        except Exception as e:
            self.logger.error(f"LLM insights generation failed: {e}")
            return self._generate_basic_insights(analytics)
    
    def _generate_basic_insights(self, analytics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate basic insights without LLM"""
        insights = {
            "key_findings": [],
            "concerns": [],
            "recommendations": [],
            "positives": []
        }
        
        # Basic analysis
        insights["key_findings"].append(f"Analyzed {analytics['total_tickets']} tickets in the specified period")
        
        if analytics["average_quality_score"] < 0.6:
            insights["concerns"].append("Average solution quality score is below acceptable threshold")
            insights["recommendations"].append("Focus on improving solution quality and resolution processes")
        else:
            insights["positives"].append("Excellent solution quality scores - maintain current standards")
        
        # Sentiment analysis
        sentiment_dist = analytics.get("sentiment_distribution", {})
        total_tickets = analytics["total_tickets"]
        if total_tickets > 0 and sentiment_dist:
            # Find most common sentiment
            top_sentiment = max(sentiment_dist.items(), key=lambda x: x[1])
            insights["key_findings"].append(f"Most common customer sentiment: {top_sentiment[0]}")
            
            negative_ratio = sentiment_dist.get("negative", 0) / total_tickets
            if negative_ratio > 0.4:
                insights["concerns"].append(f"High proportion of negative sentiment in tickets (>{negative_ratio:.0%})")
                insights["recommendations"].append("Investigate root causes of customer dissatisfaction")
        
        # Root cause analysis
        root_causes = analytics.get("root_cause_distribution", {})
        if root_causes:
            unknown_ratio = root_causes.get("unknown", 0) / total_tickets
            if unknown_ratio > 0.3:
                insights["concerns"].append(f"High proportion of tickets with unknown root causes (>{unknown_ratio:.0%})")
                insights["recommendations"].append("Improve root cause identification processes")
            
            # Top cause
            top_cause = max(root_causes.items(), key=lambda x: x[1])
            if top_cause[0] != "unknown":
                insights["key_findings"].append(f"Most common issue type: {top_cause[0]} ({top_cause[1]} tickets)")
        
        return insights
    
    def _create_pdf_report(self, analytics: Dict, insights: Dict) -> str:
        """Create PDF report"""
        try:
            # Create reports directory
            os.makedirs("reports/generated", exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            pdf_filename = f"reports/generated/it_ticket_report_{timestamp}.pdf"
            
            doc = SimpleDocTemplate(pdf_filename, pagesize=letter)
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=16,
                textColor=colors.darkblue,
                spaceAfter=20
            )
            
            story.append(Paragraph("IT Ticket Analysis Report", title_style))
            story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.styles['Normal']))
            story.append(Paragraph(f"Analysis Period: {analytics.get('time_period', 'N/A')}", self.styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Summary Statistics Table
            story.append(Paragraph("Summary Statistics", self.styles['Heading2']))
            
            summary_data = [
                ['Metric', 'Value'],
                ['Total Tickets', str(analytics['total_tickets'])],
                ['Average Quality Score', str(analytics['average_quality_score'])],
                ['Average Sentiment Confidence', str(analytics['average_sentiment_confidence'])],
                ['Time Period', analytics.get('time_period', 'N/A')]
            ]
            
            summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(summary_table)
            story.append(Spacer(1, 20))
            
            # Insights sections
            for section_title, section_key in [
                ("Key Findings", "key_findings"),
                ("Areas of Concern", "concerns"),
                ("Recommendations", "recommendations"),
                ("Positive Aspects", "positives")
            ]:
                story.append(Paragraph(section_title, self.styles['Heading3']))
                items = insights.get(section_key, [])
                for item in items:
                    story.append(Paragraph(f"• {item}", self.styles['Normal']))
                story.append(Spacer(1, 10))
            
            doc.build(story)
            return pdf_filename
            
        except Exception as e:
            self.logger.error(f"PDF creation failed: {e}")
            return f"PDF creation failed: {str(e)}"