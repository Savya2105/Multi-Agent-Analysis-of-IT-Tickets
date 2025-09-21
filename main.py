# """
# Main execution script for IT Ticket Analysis System
# """
# import os
# import json
# from datetime import datetime, timedelta
# from orchestration.simple_controller import SimpleController
# from orchestration.langgraph_orchestrator import LangGraphOrchestrator

# def main():
#     """Main execution function"""
#     print("🎫 IT Ticket Analysis System - Complete Implementation")
#     print("=" * 60)
    
#     # Sample ticket data
    
#     sample_tickets = [
#     {
#         "ticket_id": "TKT-2025-001",
#         "text": "My laptop keeps freezing when I try to run the new software. This is extremely urgent as I have a presentation tomorrow!",
#         "resolution": "Updated graphics drivers and increased virtual memory allocation. Tested software - now running smoothly.",
#         "created_at": (datetime.now() - timedelta(hours=12)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=2)).isoformat(),
#         "priority": "High"
#     },
#     {
#         "ticket_id": "TKT-2025-002",
#         "text": "Cannot access the company database. Getting connection timeout errors.",
#         "resolution": "Identified network connectivity issue. Reset network adapter and updated firewall rules.",
#         "created_at": (datetime.now() - timedelta(hours=8)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=1)).isoformat(),
#         "priority": "Critical"
#     },
#     {
#         "ticket_id": "TKT-2025-003",
#         "text": "Printer is not working. Paper keeps jamming and print quality is terrible.",
#         "resolution": "Cleaned printer heads, replaced toner cartridge, and adjusted paper settings.",
#         "created_at": (datetime.now() - timedelta(hours=6)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=3)).isoformat(),
#         "priority": "Medium"
#     },
#     {
#         "ticket_id": "TKT-2025-004",
#         "text": "I need to reset my password for the company email account. Could you please provide the steps to do this?",
#         "resolution": "Sent password reset instructions via secure email. User successfully reset password and confirmed access restored.",
#         "created_at": (datetime.now() - timedelta(hours=12)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=2)).isoformat(),
#         "priority": "Low"
#     },
#     {
#         "ticket_id": "TKT-2025-005",
#         "text": "How do I connect to the guest WiFi network? I'm having trouble finding the network credentials.",
#         "resolution": "Provided guest network credentials and connection instructions. User connected successfully to guest WiFi.",
#         "created_at": (datetime.now() - timedelta(hours=10)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=3)).isoformat(),
#         "priority": "Low"
#     },
#     {
#         "ticket_id": "TKT-2025-006",
#         "text": "I would like to request access to the project management software for the new client project. What's the process for this?",
#         "resolution": "Processed access request through IT approval workflow. User granted access to project management software with appropriate permissions.",
#         "created_at": (datetime.now() - timedelta(hours=8)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=1)).isoformat(),
#         "priority": "Medium"
#     },
#     {
#         "ticket_id": "TKT-2025-007",
#         "text": "Thank you for the quick fix on my computer last week! The new software is working perfectly. Could you help me install the additional plugin we discussed?",
#         "resolution": "Installed requested plugin and provided brief training on new features. User expressed satisfaction with enhanced functionality.",
#         "created_at": (datetime.now() - timedelta(hours=6)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=4)).isoformat(),
#         "priority": "Low"
#     },
#     {
#         "ticket_id": "TKT-2025-008",
#         "text": "The team is really impressed with the new server performance! We're interested in upgrading our storage capacity. Can you provide options?",
#         "resolution": "Presented storage upgrade options with cost analysis. Scheduled meeting to discuss implementation timeline and requirements.",
#         "created_at": (datetime.now() - timedelta(hours=4)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=5)).isoformat(),
#         "priority": "Medium"
#     },
#     {
#         "ticket_id": "TKT-2025-009",
#         "text": "Great work on the network upgrade! Everything is running smoothly. I'd like to schedule training for my team on the new features.",
#         "resolution": "Scheduled comprehensive training session for team. Provided training materials and user guides for new network features.",
#         "created_at": (datetime.now() - timedelta(hours=2)).isoformat(),
#         "resolved_at": (datetime.now() - timedelta(hours=6)).isoformat(),
#         "priority": "Low"
#     }
# ]

    
#     # Initialize controller
#     print("\n1. Initializing Simple Controller...")
#     controller = SimpleController(
#         openai_api_key=os.getenv("OPENAI_API_KEY"),  # Set via environment variable
#         max_workers=4
#     )
    
#     print("✅ Controller initialized successfully!")
    
#     # Process individual tickets
#     print("\n2. Processing individual tickets...")
#     results = []
    
#     for ticket in sample_tickets:
#         print(f"   Processing {ticket['ticket_id']}...")
#         result = controller.process_ticket(ticket)
#         results.append(result)
        
#         if "error" not in result:
#             print(f"   ✅ {ticket['ticket_id']} processed successfully")
#             print(f"      Sentiment: {result.get('sentiment', {}).get('sentiment', 'N/A')}")
#             print(f"      Root Cause: {result.get('root_cause', {}).get('root_cause', 'N/A')}")
#             print(f"      Quality Score: {result.get('solution_quality', {}).get('overall_score', 'N/A')}")
#         else:
#             print(f"   ❌ {ticket['ticket_id']} failed: {result['error']}")
    
#     # Process batch
#     print("\n3. Testing batch processing...")
#     batch_results = controller.process_batch(sample_tickets[:9])
#     print(f"   ✅ Batch processing completed: {len(batch_results)} tickets processed")
    
#     # Generate report
#     print("\n4. Generating comprehensive report...")
#     report_result = controller.generate_report(report_type="summary", date_range=7)
    
#     if "error" not in report_result:
#         print("   ✅ Report generated successfully!")
#         if "pdf_report" in report_result and isinstance(report_result["pdf_report"], str):
#             print(f"   📄 PDF saved to: {report_result['pdf_report']}")
#     else:
#         print(f"   ❌ Report generation failed: {report_result['error']}")
    
#     # Display summary
#     print("\n" + "=" * 60)
#     print("📊 PROCESSING SUMMARY")
#     print("=" * 60)
    
#     successful_tickets = sum(1 for r in results if r.get("status") == "completed")
#     failed_tickets = len(results) - successful_tickets
    
#     print(f"Total Tickets Processed: {len(results)}")
#     print(f"Successful: {successful_tickets}")
#     print(f"Failed: {failed_tickets}")
    
#     if successful_tickets > 0:
#         # Calculate averages
#         sentiment_scores = [
#             r.get('sentiment', {}).get('confidence', 0) 
#             for r in results if r.get('sentiment')
#         ]
#         quality_scores = [
#             r.get('solution_quality', {}).get('overall_score', 0)
#             for r in results if r.get('solution_quality')
#         ]
        
#         avg_sentiment_confidence = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0
#         avg_quality_score = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
#         print(f"Average Sentiment Confidence: {avg_sentiment_confidence:.3f}")
#         print(f"Average Solution Quality: {avg_quality_score:.3f}")
        
#         # Display sentiment distribution
#         sentiments = [r.get('sentiment', {}).get('sentiment', 'unknown') for r in results if r.get('sentiment')]
#         sentiment_counts = {}
#         for sentiment in sentiments:
#             sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
#         print("\nSentiment Distribution:")
#         for sentiment, count in sentiment_counts.items():
#             print(f"  {sentiment.capitalize()}: {count}")
    
#     print("\n🎉 Analysis complete! Check the generated reports and logs for detailed results.")

# # def demo_langgraph():
# #     """Demo LangGraph orchestration"""
# #     print("\n" + "=" * 60)
# #     print("🔄 LANGGRAPH ORCHESTRATION DEMO")
# #     print("=" * 60)
    
# #     # Initialize LangGraph orchestrator
# #     orchestrator = LangGraphOrchestrator(openai_api_key=os.getenv("OPENAI_API_KEY"))
    
# #     # Sample ticket for LangGraph demo
# #     demo_ticket = {
# #         "ticket_id": "TKT-LG-001",
# #         "text": "The server is down and all users are unable to access their files. This is a critical issue affecting the entire office!",
# #         "resolution": "Identified failed hard drive in RAID array. Replaced drive and rebuilt array. All services restored.",
# #         "created_at": (datetime.now() - timedelta(hours=4)).isoformat(),
# #         "resolved_at": (datetime.now() - timedelta(minutes=30)).isoformat()
# #     }
    
# #     print(f"Processing ticket {demo_ticket['ticket_id']} with LangGraph...")
# #     try:
# #         result = orchestrator.process_ticket(demo_ticket)
# #         if "error" not in result:
# #             print("✅ LangGraph processing completed successfully!")
# #             print("\nWorkflow execution summary:")
# #             for message in result.get("messages", []):
# #                 print(f"  - {message['agent']}: {message['status']}")
# #         else:
# #             print(f"❌ LangGraph processing failed: {result['error']}")
# #     except Exception as e:
# #         print(f"❌ LangGraph processing failed: {str(e)}")
# #         import traceback
# #         traceback.print_exc()

# if __name__ == "__main__":
#     # Run main demo
#     main()
    
#     # if os.getenv("OPENAI_API_KEY"):
#     #     demo_langgraph()
#     # else:
#     #     print("\n💡 Set OPENAI_API_KEY environment variable to test LangGraph orchestration")


"""
Fixed Main Execution Script for IT Ticket Analysis System
"""

import os
import json
import logging
from datetime import datetime, timedelta
from orchestration.simple_controller import SimpleController

# Setup directories and logging
def setup_environment():
    """Setup necessary directories and logging"""
    directories = ["logs", "db", "reports", "reports/generated", "reports/charts"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    # Setup basic logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def create_sample_tickets():
    """Create comprehensive sample ticket data"""
    base_time = datetime.now()
    
    return [
        {
            "ticket_id": "TKT-2025-001",
            "text": "My laptop keeps freezing when I try to run the new software. This is extremely urgent as I have a presentation tomorrow!",
            "resolution": "Updated graphics drivers and increased virtual memory allocation. Tested software - now running smoothly.",
            "created_at": (base_time - timedelta(hours=12)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=2)).isoformat(),
            "priority": "High",
            "category": "Software"
        },
        {
            "ticket_id": "TKT-2025-002",
            "text": "Cannot access the company database. Getting connection timeout errors.",
            "resolution": "Identified network connectivity issue. Reset network adapter and updated firewall rules.",
            "created_at": (base_time - timedelta(hours=8)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=1)).isoformat(),
            "priority": "Critical",
            "category": "Network"
        },
        {
            "ticket_id": "TKT-2025-003",
            "text": "Printer is not working. Paper keeps jamming and print quality is terrible.",
            "resolution": "Cleaned printer heads, replaced toner cartridge, and adjusted paper settings.",
            "created_at": (base_time - timedelta(hours=6)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=3)).isoformat(),
            "priority": "Medium",
            "category": "Hardware"
        },
        {
            "ticket_id": "TKT-2025-004",
            "text": "I need to reset my password for the company email account. Could you please provide the steps to do this?",
            "resolution": "Sent password reset instructions via secure email. User successfully reset password and confirmed access restored.",
            "created_at": (base_time - timedelta(hours=12)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=2)).isoformat(),
            "priority": "Low",
            "category": "Access"
        },
        {
            "ticket_id": "TKT-2025-005",
            "text": "How do I connect to the guest WiFi network? I'm having trouble finding the network credentials.",
            "resolution": "Provided guest network credentials and connection instructions. User connected successfully to guest WiFi.",
            "created_at": (base_time - timedelta(hours=10)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=3)).isoformat(),
            "priority": "Low",
            "category": "Network"
        },
        {
            "ticket_id": "TKT-2025-006",
            "text": "I would like to request access to the project management software for the new client project. What's the process for this?",
            "resolution": "Processed access request through IT approval workflow. User granted access to project management software with appropriate permissions.",
            "created_at": (base_time - timedelta(hours=8)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=1)).isoformat(),
            "priority": "Medium",
            "category": "Access"
        },
        {
            "ticket_id": "TKT-2025-007",
            "text": "Thank you for the quick fix on my computer last week! The new software is working perfectly. Could you help me install the additional plugin we discussed?",
            "resolution": "Installed requested plugin and provided brief training on new features. User expressed satisfaction with enhanced functionality.",
            "created_at": (base_time - timedelta(hours=6)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=4)).isoformat(),
            "priority": "Low",
            "category": "Software"
        },
        {
            "ticket_id": "TKT-2025-008",
            "text": "The team is really impressed with the new server performance! We're interested in upgrading our storage capacity. Can you provide options?",
            "resolution": "Presented storage upgrade options with cost analysis. Scheduled meeting to discuss implementation timeline and requirements.",
            "created_at": (base_time - timedelta(hours=4)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=1)).isoformat(),
            "priority": "Medium",
            "category": "Hardware"
        },
        {
            "ticket_id": "TKT-2025-009",
            "text": "Great work on the network upgrade! Everything is running smoothly. I'd like to schedule training for my team on the new features.",
            "resolution": "Scheduled comprehensive training session for team. Provided training materials and user guides for new network features.",
            "created_at": (base_time - timedelta(hours=2)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=1)).isoformat(),
            "priority": "Low",
            "category": "Network"
        },
        {
            "ticket_id": "TKT-2025-010",
            "text": "My computer is running extremely slow and applications keep crashing. This is affecting my productivity significantly!",
            "resolution": "Performed system cleanup, updated drivers, and optimized startup programs. System performance restored to normal levels.",
            "created_at": (base_time - timedelta(hours=14)).isoformat(),
            "resolved_at": (base_time - timedelta(hours=3)).isoformat(),
            "priority": "High",
            "category": "Performance"
        }
    ]

def display_processing_results(results):
    """Display formatted processing results"""
    print("\n" + "="*80)
    print("📊 DETAILED PROCESSING RESULTS")
    print("="*80)
    
    successful_tickets = [r for r in results if r.get("status") == "completed"]
    failed_tickets = [r for r in results if r.get("status") == "failed"]
    
    print(f"✅ Successfully processed: {len(successful_tickets)} tickets")
    print(f"❌ Failed: {len(failed_tickets)} tickets")
    print(f"📈 Success rate: {len(successful_tickets)/len(results)*100:.1f}%")
    
    if successful_tickets:
        print("\n📋 INDIVIDUAL TICKET RESULTS:")
        print("-" * 80)
        
        for result in successful_tickets:
            ticket_id = result.get("ticket_id", "Unknown")
            sentiment = result.get("sentiment", {})
            root_cause = result.get("root_cause", {})
            quality = result.get("solution_quality", {})
            
            print(f"🎫 {ticket_id}:")
            print(f"   📊 Sentiment: {sentiment.get('sentiment', 'N/A')} "
                  f"(confidence: {sentiment.get('confidence', 0):.2f})")
            print(f"   🔍 Root Cause: {root_cause.get('root_cause', 'N/A')} "
                  f"(confidence: {root_cause.get('confidence', 0):.2f})")
            print(f"   ⭐ Quality Score: {quality.get('overall_score', 0):.2f}")
            
            # Show suggestions if available
            suggestions = quality.get('suggestions', [])
            if suggestions:
                print(f"   💡 Suggestions: {suggestions[0]}")
            print()
    
    if failed_tickets:
        print("\n❌ FAILED TICKETS:")
        print("-" * 40)
        for result in failed_tickets:
            print(f"🎫 {result.get('ticket_id', 'Unknown')}: {result.get('error', 'Unknown error')}")

def calculate_summary_statistics(results):
    """Calculate and display summary statistics"""
    successful_results = [r for r in results if r.get("status") == "completed"]
    
    if not successful_results:
        print("⚠️ No successful results to analyze")
        return
    
    # Extract metrics
    sentiment_scores = []
    quality_scores = []
    sentiments = []
    root_causes = []
    
    for result in successful_results:
        sentiment = result.get('sentiment', {})
        if 'confidence' in sentiment:
            sentiment_scores.append(sentiment['confidence'])
        if 'sentiment' in sentiment:
            sentiments.append(sentiment['sentiment'])
            
        quality = result.get('solution_quality', {})
        if 'overall_score' in quality:
            quality_scores.append(quality['overall_score'])
            
        root_cause = result.get('root_cause', {})
        if 'root_cause' in root_cause:
            root_causes.append(root_cause['root_cause'])
    
    print("\n📈 SUMMARY STATISTICS:")
    print("-" * 50)
    
    if sentiment_scores:
        avg_sentiment_confidence = sum(sentiment_scores) / len(sentiment_scores)
        print(f"📊 Average Sentiment Confidence: {avg_sentiment_confidence:.3f}")
    
    if quality_scores:
        avg_quality_score = sum(quality_scores) / len(quality_scores)
        print(f"⭐ Average Solution Quality: {avg_quality_score:.3f}")
    
    # Sentiment distribution
    if sentiments:
        sentiment_counts = {}
        for sentiment in sentiments:
            sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
        
        print("\n📊 Sentiment Distribution:")
        for sentiment, count in sentiment_counts.items():
            percentage = (count / len(sentiments)) * 100
            print(f"   {sentiment.capitalize()}: {count} ({percentage:.1f}%)")
    
    # Root cause distribution
    if root_causes:
        cause_counts = {}
        for cause in root_causes:
            cause_counts[cause] = cause_counts.get(cause, 0) + 1
        
        print("\n🔍 Root Cause Distribution:")
        for cause, count in sorted(cause_counts.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(root_causes)) * 100
            print(f"   {cause.replace('_', ' ').title()}: {count} ({percentage:.1f}%)")

def main():
    """Enhanced main execution function"""
    print("🎫 IT Ticket Analysis System - Enhanced Implementation")
    print("=" * 80)
    
    # Setup environment
    setup_environment()
    
    # Create sample tickets
    sample_tickets = create_sample_tickets()
    print(f"📊 Created {len(sample_tickets)} sample tickets for analysis")
    
    try:
        # Initialize controller with better error handling
        print("\n1️⃣ Initializing Simple Controller...")
        controller = SimpleController(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            max_workers=4
        )
        print("✅ Controller initialized successfully!")
        
        # Process individual tickets
        print(f"\n2️⃣ Processing {len(sample_tickets)} tickets...")
        results = []
        
        for i, ticket in enumerate(sample_tickets, 1):
            print(f"   Processing ticket {i}/{len(sample_tickets)}: {ticket['ticket_id']}")
            try:
                result = controller.process_ticket(ticket)
                results.append(result)
                
                if "error" not in result:
                    print(f"   ✅ Completed successfully")
                else:
                    print(f"   ❌ Failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"   ❌ Exception occurred: {str(e)}")
                results.append({
                    "ticket_id": ticket.get("ticket_id", "unknown"),
                    "error": str(e),
                    "status": "failed"
                })
        
        # Display detailed results
        display_processing_results(results)
        calculate_summary_statistics(results)
        
        # Test batch processing
        # print(f"\n3️⃣ Testing batch processing...")
        # try:
        #     batch_results = controller.process_batch(sample_tickets[:5])  # Process first 5
        #     print(f"✅ Batch processing completed: {len(batch_results)} tickets processed")
        # except Exception as e:
        #     print(f"❌ Batch processing failed: {str(e)}")
        
        # Generate comprehensive report
        print(f"\n4️⃣ Generating comprehensive report...")
        try:
            report_result = controller.generate_report(report_type="comprehensive", date_range=7)
            
            if "error" not in report_result:
                print("✅ Report generated successfully!")
                print(f"   📊 Tickets analyzed: {report_result.get('ticket_count', 0)}")
                
                if "html_report" in report_result:
                    print(f"   🌐 HTML report: {report_result['html_report']}")
                
                if "pdf_report" in report_result:
                    print(f"   📄 PDF report: {report_result['pdf_report']}")
                
                # Display key insights
                insights = report_result.get('insights', {})
                if insights:
                    print("\n🔍 KEY INSIGHTS:")
                    for finding in insights.get('key_findings', [])[:3]:
                        print(f"   • {finding}")
                
            else:
                print(f"❌ Report generation failed: {report_result['error']}")
                
        except Exception as e:
            print(f"❌ Report generation exception: {str(e)}")
        
        print(f"\n🎉 Analysis complete! Check the reports and logs directories for detailed results.")
        
        # Display file locations
        print("\n📂 Generated Files:")
        if os.path.exists("reports/generated"):
            files = os.listdir("reports/generated")
            if files:
                for file in sorted(files)[-3:]:  # Show last 3 files
                    print(f"   📄 reports/generated/{file}")
            else:
                print("   ℹ️ No report files generated yet")
        
        print(f"\n💡 To view the Streamlit dashboard, run:")
        print(f"   streamlit run streamlit_dashboard.py")
        
    except Exception as e:
        print(f"\n❌ Critical error in main execution: {str(e)}")
        import traceback
        print("Full traceback:")
        traceback.print_exc()
    
    return results if 'results' in locals() else []

if __name__ == "__main__":
    # Run the enhanced main function
    processing_results = main()
    
    # Additional demo functionality
    if processing_results:
        print(f"\n" + "="*80)
        print("🚀 SYSTEM READY FOR DASHBOARD")
        print("="*80)
        print(f"✅ {len(processing_results)} tickets processed and stored")
        print(f"📊 Database populated with analysis results")
        print(f"📈 Reports generated and ready for viewing")
        print(f"🎯 Launch the Streamlit dashboard to explore results interactively!")