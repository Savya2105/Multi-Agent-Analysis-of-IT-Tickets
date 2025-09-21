"""
Comprehensive Streamlit Dashboard for IT Ticket Analysis System
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
import json
from datetime import datetime, timedelta
import os
import sys
from typing import Dict, Any, List

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestration.simple_controller import SimpleController
from memory.shared_memory import SharedMemory

# Page configuration
st.set_page_config(
    page_title="IT Ticket Analysis Dashboard",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #007acc, #0056b3);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .insight-card {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .insight-positive {
        background: #e8f5e8;
        border-left: 5px solid #4caf50;
    }
    
    .insight-warning {
        background: #fff3e0;
        border-left: 5px solid #ff9800;
    }
    
    .insight-negative {
        background: #ffebee;
        border-left: 5px solid #f44336;
    }
    
    .insight-info {
        background: #e3f2fd;
        border-left: 5px solid #2196f3;
    }
</style>
""", unsafe_allow_html=True)

class TicketAnalyticsDashboard:
    """Main dashboard class for IT ticket analytics"""
    
    def __init__(self):
        self.shared_memory = SharedMemory()
        self.controller = SimpleController(max_workers=2)
    
    def load_ticket_data(self, date_range_days: int = 30) -> pd.DataFrame:
        """Load ticket data from the database"""
        try:
            conn = sqlite3.connect(self.shared_memory.db_path)
            
            cutoff_date = datetime.now() - timedelta(days=date_range_days)
            
            query = """
            SELECT t.ticket_id, t.text, t.resolution, t.timestamp, t.status,
                   ar.agent_name, ar.result
            FROM tickets t
            LEFT JOIN agent_results ar ON t.ticket_id = ar.ticket_id
            WHERE t.timestamp >= ?
            ORDER BY t.timestamp DESC
            """
            
            df = pd.read_sql_query(query, conn, params=(cutoff_date,))
            conn.close()
            
            return df
            
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return pd.DataFrame()
    
    def process_ticket_results(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Process ticket data to extract analytics"""
        if df.empty:
            return {}
        
        # Group by ticket and organize results
        tickets = {}
        for _, row in df.iterrows():
            ticket_id = row['ticket_id']
            if ticket_id not in tickets:
                tickets[ticket_id] = {
                    'ticket_id': ticket_id,
                    'text': row['text'],
                    'resolution': row['resolution'],
                    'timestamp': row['timestamp'],
                    'status': row['status'],
                    'agent_results': {}
                }
            
            if row['agent_name'] and row['result']:
                try:
                    tickets[ticket_id]['agent_results'][row['agent_name']] = json.loads(row['result'])
                except json.JSONDecodeError:
                    continue
        
        # Extract metrics
        sentiments = []
        root_causes = []
        quality_scores = []
        sentiment_confidences = []
        
        for ticket in tickets.values():
            results = ticket.get('agent_results', {})
            
            # Sentiment data
            if 'SentimentAgent' in results:
                sentiment_data = results['SentimentAgent']
                sentiments.append(sentiment_data.get('sentiment', 'neutral'))
                sentiment_confidences.append(sentiment_data.get('confidence', 0.5))
            
            # Root cause data
            if 'RootCauseAgent' in results:
                root_cause_data = results['RootCauseAgent']
                root_causes.append(root_cause_data.get('root_cause', 'unknown'))
            
            # Quality data
            if 'SolutionEvaluator' in results:
                quality_data = results['SolutionEvaluator']
                quality_scores.append(quality_data.get('overall_score', 0.5))
        
        return {
            'tickets': list(tickets.values()),
            'total_tickets': len(tickets),
            'sentiments': sentiments,
            'root_causes': root_causes,
            'quality_scores': quality_scores,
            'sentiment_confidences': sentiment_confidences
        }
    
    def render_header(self):
        """Render dashboard header"""
        st.markdown("""
        <div class="main-header">
            <h1>🎫 IT Ticket Analysis Dashboard</h1>
            <p>Real-time insights into ticket sentiment, root causes, and solution quality</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render dashboard sidebar with controls"""
        st.sidebar.header("Dashboard Controls")
        
        # Date range selector
        date_range = st.sidebar.selectbox(
            "Select Time Period",
            options=[7, 14, 30, 60, 90],
            index=2,  # Default to 30 days
            format_func=lambda x: f"Last {x} days"
        )
        
        # Auto-refresh toggle
        auto_refresh = st.sidebar.checkbox("Auto-refresh data", value=False)
        
        # Manual refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            st.cache_data.clear()
            st.rerun()
        
        # Ticket processing section
        st.sidebar.markdown("---")
        st.sidebar.header("Process New Ticket")
        
        with st.sidebar.form("new_ticket_form"):
            ticket_text = st.text_area(
                "Ticket Description", 
                placeholder="Enter ticket description here..."
            )
            resolution = st.text_area(
                "Resolution (optional)",
                placeholder="Enter resolution if available..."
            )
            priority = st.selectbox("Priority", ["Low", "Medium", "High", "Critical"])
            
            submitted = st.form_submit_button("🚀 Process Ticket")
            
            if submitted and ticket_text:
                with st.spinner("Processing ticket..."):
                    self.process_single_ticket(ticket_text, resolution, priority)
        
        # Report generation section
        st.sidebar.markdown("---")
        st.sidebar.header("Generate Report")
        
        if st.sidebar.button("📊 Generate Comprehensive Report"):
            with st.spinner("Generating report..."):
                self.generate_report()
        
        return date_range, auto_refresh
    
    def process_single_ticket(self, text: str, resolution: str = "", priority: str = "Medium"):
        """Process a single ticket through the system"""
        try:
            ticket_id = f"TKT-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            
            ticket_data = {
                "ticket_id": ticket_id,
                "text": text,
                "resolution": resolution,
                "created_at": datetime.now().isoformat(),
                "resolved_at": datetime.now().isoformat() if resolution else "",
                "priority": priority
            }
            
            result = self.controller.process_ticket(ticket_data)
            
            if "error" not in result:
                st.success(f"✅ Ticket {ticket_id} processed successfully!")
                
                # Show results
                with st.expander("Processing Results"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        sentiment = result.get('sentiment', {})
                        st.metric(
                            "Sentiment", 
                            sentiment.get('sentiment', 'N/A'),
                            f"{sentiment.get('confidence', 0):.2f} confidence"
                        )
                    
                    with col2:
                        root_cause = result.get('root_cause', {})
                        st.metric(
                            "Root Cause",
                            root_cause.get('root_cause', 'N/A').replace('_', ' ').title(),
                            f"{root_cause.get('confidence', 0):.2f} confidence"
                        )
                    
                    with col3:
                        quality = result.get('solution_quality', {})
                        st.metric(
                            "Quality Score",
                            f"{quality.get('overall_score', 0):.2f}",
                            "Good" if quality.get('overall_score', 0) > 0.7 else "Needs Improvement"
                        )
                
                st.rerun()
            else:
                st.error(f"❌ Processing failed: {result['error']}")
                
        except Exception as e:
            st.error(f"❌ Error processing ticket: {str(e)}")
    
    def generate_report(self):
        """Generate and display comprehensive report"""
        try:
            report_result = self.controller.generate_report(report_type="comprehensive", date_range=30)
            
            if "error" not in report_result:
                st.success("📊 Report generated successfully!")
                
                # Show report details
                with st.expander("Report Details", expanded=True):
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write("**Generated Files:**")
                        if "html_report" in report_result:
                            st.write(f"📄 HTML Report: `{report_result['html_report']}`")
                        if "pdf_report" in report_result:
                            st.write(f"📄 PDF Report: `{report_result['pdf_report']}`")
                    
                    with col2:
                        analytics = report_result.get('analytics', {})
                        st.metric("Tickets Analyzed", analytics.get('total_tickets', 0))
                        st.metric("Avg Quality", f"{analytics.get('average_quality_score', 0):.2f}")
                
                # Show insights
                insights = report_result.get('insights', {})
                if insights:
                    st.subheader("📋 Key Insights")
                    
                    for finding in insights.get('key_findings', []):
                        st.markdown(f"""
                        <div class="insight-card insight-info">
                            <strong>Finding:</strong> {finding}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    for concern in insights.get('concerns', []):
                        st.markdown(f"""
                        <div class="insight-card insight-negative">
                            <strong>Concern:</strong> {concern}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    for recommendation in insights.get('recommendations', []):
                        st.markdown(f"""
                        <div class="insight-card insight-warning">
                            <strong>Recommendation:</strong> {recommendation}
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.error(f"❌ Report generation failed: {report_result['error']}")
                
        except Exception as e:
            st.error(f"❌ Error generating report: {str(e)}")
    
    def render_metrics_overview(self, analytics: Dict[str, Any]):
        """Render key metrics overview"""
        st.header("📊 Key Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Tickets",
                analytics.get('total_tickets', 0),
                help="Total number of tickets in selected period"
            )
        
        with col2:
            avg_quality = sum(analytics.get('quality_scores', [0])) / len(analytics.get('quality_scores', [1]))
            st.metric(
                "Avg Quality Score",
                f"{avg_quality:.2f}",
                delta=f"{(avg_quality - 0.7):.2f}" if avg_quality > 0.7 else f"{(avg_quality - 0.7):.2f}",
                help="Average solution quality score"
            )
        
        with col3:
            avg_confidence = sum(analytics.get('sentiment_confidences', [0])) / len(analytics.get('sentiment_confidences', [1]))
            st.metric(
                "Sentiment Confidence",
                f"{avg_confidence:.2f}",
                help="Average confidence in sentiment analysis"
            )
        
        with col4:
            positive_sentiment = analytics.get('sentiments', []).count('positive')
            total_tickets = len(analytics.get('sentiments', []))
            positive_ratio = positive_sentiment / total_tickets if total_tickets > 0 else 0
            st.metric(
                "Positive Sentiment",
                f"{positive_ratio:.1%}",
                help="Percentage of tickets with positive sentiment"
            )
    
    def render_sentiment_analysis(self, analytics: Dict[str, Any]):
        """Render sentiment analysis visualizations"""
        st.header("😊 Sentiment Analysis")
        
        sentiments = analytics.get('sentiments', [])
        if not sentiments:
            st.info("No sentiment data available")
            return
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Sentiment distribution pie chart
            sentiment_counts = pd.Series(sentiments).value_counts()
            
            colors = {
                'positive': '#4CAF50',
                'neutral': '#FFC107', 
                'negative': '#F44336'
            }
            
            fig = px.pie(
                values=sentiment_counts.values,
                names=sentiment_counts.index,
                title="Sentiment Distribution",
                color=sentiment_counts.index,
                color_discrete_map=colors
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("Sentiment Breakdown")
            for sentiment in ['positive', 'neutral', 'negative']:
                count = sentiments.count(sentiment)
                percentage = (count / len(sentiments)) * 100 if sentiments else 0
                st.metric(
                    f"{sentiment.title()} Sentiment",
                    f"{count} ({percentage:.1f}%)"
                )
    
    def render_root_cause_analysis(self, analytics: Dict[str, Any]):
        """Render root cause analysis visualizations"""
        st.header("🔍 Root Cause Analysis")
        
        root_causes = analytics.get('root_causes', [])
        if not root_causes:
            st.info("No root cause data available")
            return
        
        # Root cause distribution
        cause_counts = pd.Series(root_causes).value_counts()
        
        fig = px.bar(
            x=cause_counts.index,
            y=cause_counts.values,
            title="Root Cause Distribution",
            labels={'x': 'Root Cause Category', 'y': 'Number of Tickets'},
            color=cause_counts.values,
            color_continuous_scale='viridis'
        )
        fig.update_layout(
            xaxis=dict(tickangle=45),
            height=400,
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Top root causes table
        st.subheader("Top Root Causes")
        cause_df = pd.DataFrame({
            'Root Cause': cause_counts.index[:10],
            'Count': cause_counts.values[:10],
            'Percentage': (cause_counts.values[:10] / len(root_causes) * 100).round(1)
        })
        cause_df['Root Cause'] = cause_df['Root Cause'].str.replace('_', ' ').str.title()
        st.dataframe(cause_df, use_container_width=True)
    
    def render_quality_analysis(self, analytics: Dict[str, Any]):
        """Render solution quality analysis"""
        st.header("⭐ Solution Quality Analysis")
        
        quality_scores = analytics.get('quality_scores', [])
        if not quality_scores:
            st.info("No quality score data available")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Quality score distribution
            quality_categories = []
            for score in quality_scores:
                if score >= 0.8:
                    quality_categories.append('Excellent')
                elif score >= 0.6:
                    quality_categories.append('Good')
                else:
                    quality_categories.append('Needs Improvement')
            
            quality_counts = pd.Series(quality_categories).value_counts()
            
            colors = {
                'Excellent': '#4CAF50',
                'Good': '#FFC107',
                'Needs Improvement': '#F44336'
            }
            
            fig = px.pie(
                values=quality_counts.values,
                names=quality_counts.index,
                title="Quality Score Distribution",
                color=quality_counts.index,
                color_discrete_map=colors
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Quality score histogram
            fig = go.Figure(data=[go.Histogram(
                x=quality_scores,
                nbinsx=20,
                title="Quality Score Distribution",
                marker_color='lightblue'
            )])
            fig.update_layout(
                title="Quality Score Histogram",
                xaxis_title="Quality Score",
                yaxis_title="Frequency",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Quality statistics
        st.subheader("Quality Statistics")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Average Score", f"{sum(quality_scores)/len(quality_scores):.3f}")
        with col2:
            st.metric("Median Score", f"{sorted(quality_scores)[len(quality_scores)//2]:.3f}")
        with col3:
            st.metric("Max Score", f"{max(quality_scores):.3f}")
        with col4:
            st.metric("Min Score", f"{min(quality_scores):.3f}")
    
    def render_ticket_details(self, analytics: Dict[str, Any]):
        """Render detailed ticket information"""
        st.header("🎫 Recent Tickets")
        
        tickets = analytics.get('tickets', [])
        if not tickets:
            st.info("No tickets available")
            return
        
        # Create tickets dataframe
        ticket_data = []
        for ticket in tickets[-20:]:  # Show last 20 tickets
            results = ticket.get('agent_results', {})
            
            sentiment = results.get('SentimentAgent', {}).get('sentiment', 'N/A')
            root_cause = results.get('RootCauseAgent', {}).get('root_cause', 'N/A')
            quality = results.get('SolutionEvaluator', {}).get('overall_score', 0)
            
            ticket_data.append({
                'Ticket ID': ticket['ticket_id'],
                'Description': ticket['text'][:100] + "..." if len(ticket['text']) > 100 else ticket['text'],
                'Sentiment': sentiment,
                'Root Cause': root_cause.replace('_', ' ').title() if root_cause != 'N/A' else 'N/A',
                'Quality Score': f"{quality:.2f}" if isinstance(quality, (int, float)) else 'N/A',
                'Timestamp': pd.to_datetime(ticket['timestamp']).strftime('%Y-%m-%d %H:%M')
            })
        
        df = pd.DataFrame(ticket_data)
        st.dataframe(df, use_container_width=True)
        
        # Ticket detail expander
        selected_ticket = st.selectbox(
            "Select ticket for detailed view:",
            options=[t['ticket_id'] for t in tickets],
            key="ticket_detail_selector"
        )
        
        if selected_ticket:
            ticket_detail = next((t for t in tickets if t['ticket_id'] == selected_ticket), None)
            if ticket_detail:
                with st.expander(f"Details for {selected_ticket}", expanded=True):
                    st.write("**Original Text:**")
                    st.write(ticket_detail['text'])
                    
                    if ticket_detail.get('resolution'):
                        st.write("**Resolution:**")
                        st.write(ticket_detail['resolution'])
                    
                    results = ticket_detail.get('agent_results', {})
                    if results:
                        st.write("**Analysis Results:**")
                        for agent, result in results.items():
                            st.write(f"*{agent}:*")
                            st.json(result)
    
    def run(self):
        """Main dashboard execution"""
        self.render_header()
        
        # Sidebar controls
        date_range, auto_refresh = self.render_sidebar()
        
        # Load and process data
        with st.spinner("Loading ticket data..."):
            df = self.load_ticket_data(date_range)
            analytics = self.process_ticket_results(df)
        
        if not analytics or analytics.get('total_tickets', 0) == 0:
            st.info("No ticket data available. Process some tickets first!")
            st.markdown("""
            ### 🚀 Getting Started
            1. Use the sidebar to process a new ticket
            2. Or run the main script to populate sample data: `python main.py`
            3. Refresh the dashboard to see results
            """)
            return
        
        # Render dashboard sections
        self.render_metrics_overview(analytics)
        
        st.markdown("---")
        
        # Create tabs for different analyses
        tab1, tab2, tab3, tab4 = st.tabs([
            "😊 Sentiment", "🔍 Root Cause", "⭐ Quality", "🎫 Tickets"
        ])
        
        with tab1:
            self.render_sentiment_analysis(analytics)
        
        with tab2:
            self.render_root_cause_analysis(analytics)
        
        with tab3:
            self.render_quality_analysis(analytics)
        
        with tab4:
            self.render_ticket_details(analytics)
        
        # Auto-refresh functionality
        if auto_refresh:
            st.rerun()

# Initialize and run dashboard
if __name__ == "__main__":
    dashboard = TicketAnalyticsDashboard()
    dashboard.run()