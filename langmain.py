"""
Emoji-Free LangGraph Main Script for IT Ticket Analysis System
Compatible with all terminals and encoding systems
"""

import os
import json
from datetime import datetime, timedelta

def main():
    """Main execution function with LangGraph orchestration only"""
    print("IT Ticket Analysis System - LangGraph Orchestration")
    print("=" * 60)

    # Sample ticket data
    sample_tickets = [
        {
            "ticket_id": "TKT-LG-001",
            "text": "My laptop keeps freezing when I try to run the new software. This is extremely urgent as I have a presentation tomorrow!",
            "resolution": "Updated graphics drivers and increased virtual memory allocation. Tested software - now running smoothly.",
            "created_at": (datetime.now() - timedelta(hours=12)).isoformat(),
            "resolved_at": (datetime.now() - timedelta(hours=2)).isoformat(),
            "priority": "High"
        },
        {
            "ticket_id": "TKT-LG-002", 
            "text": "Cannot access the company database. Getting connection timeout errors.",
            "resolution": "Identified network connectivity issue. Reset network adapter and updated firewall rules.",
            "created_at": (datetime.now() - timedelta(hours=8)).isoformat(),
            "resolved_at": (datetime.now() - timedelta(hours=1)).isoformat(),
            "priority": "Critical"
        },
        {
            "ticket_id": "TKT-LG-003",
            "text": "Printer is not working. Paper keeps jamming and print quality is terrible.",
            "resolution": "Cleaned printer heads, replaced toner cartridge, and adjusted paper settings.",
            "created_at": (datetime.now() - timedelta(hours=6)).isoformat(),
            "resolved_at": (datetime.now() - timedelta(hours=3)).isoformat(),
            "priority": "Medium"
        },
        {
            "ticket_id": "TKT-LG-004",
            "text": "I need access to the project management software for the new client project.",
            "resolution": "Processed access request through IT approval workflow. User granted access with appropriate permissions.",
            "created_at": (datetime.now() - timedelta(hours=4)).isoformat(),
            "resolved_at": (datetime.now() - timedelta(hours=1)).isoformat(),
            "priority": "Medium"
        },
        {
            "ticket_id": "TKT-LG-005",
            "text": "Thank you for fixing my computer last week! Could you help me install the additional plugin we discussed?",
            "resolution": "Installed requested plugin and provided brief training on new features. User expressed satisfaction.",
            "created_at": (datetime.now() - timedelta(hours=3)).isoformat(),
            "resolved_at": (datetime.now() - timedelta(hours=1)).isoformat(),
            "priority": "Low"
        }
    ]

    try:
        # Import LangGraph orchestrator
        print("\n[STEP 1] Initializing LangGraph Orchestrator...")
        from orchestration.langgraph_orchestrator import LangGraphOrchestrator
        
        orchestrator = LangGraphOrchestrator(openai_api_key=os.getenv("OPENAI_API_KEY"))
        print("[SUCCESS] LangGraph orchestrator initialized successfully!")

        # Process individual tickets
        print(f"\n[STEP 2] Processing {len(sample_tickets)} tickets individually...")
        print("-" * 50)
        
        individual_results = []
        for i, ticket in enumerate(sample_tickets, 1):
            print(f"\n[TICKET {i}/{len(sample_tickets)}] Processing: {ticket['ticket_id']}")
            print(f"  Issue: {ticket['text'][:60]}...")
            
            try:
                result = orchestrator.process_ticket(ticket)
                individual_results.append(result)
                
                if result.get("status") == "completed":
                    print(f"  [SUCCESS] Processing completed successfully!")
                    
                    # Display key results
                    sentiment = result.get("sentiment", {})
                    root_cause = result.get("root_cause", {})
                    quality = result.get("quality", {})
                    
                    print(f"  Sentiment: {sentiment.get('sentiment', 'N/A')} (confidence: {sentiment.get('confidence', 0):.2f})")
                    print(f"  Root Cause: {root_cause.get('root_cause', 'N/A')} (confidence: {root_cause.get('confidence', 0):.2f})")
                    print(f"  Quality Score: {quality.get('overall_score', 0):.2f}")
                    
                    # Show workflow steps
                    print(f"  Workflow Steps:")
                    for message in result.get("messages", []):
                        status_text = "COMPLETED" if message['status'] == "completed" else "FAILED"
                        print(f"    [+] {message['agent']}: {status_text}")
                        
                else:
                    print(f"  [ERROR] Processing failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"  [EXCEPTION] Error during processing: {str(e)}")
                individual_results.append({
                    "ticket_id": ticket["ticket_id"],
                    "status": "failed",
                    "error": str(e)
                })

        # Process batch
        print(f"\n[STEP 3] Testing batch processing...")
        print("-" * 50)
        
        try:
            batch_results = orchestrator.process_batch(sample_tickets)
            print(f"[SUCCESS] Batch processing completed: {len(batch_results)} tickets processed")

            # Display batch summary
            successful = sum(1 for r in batch_results if r.get("status") == "completed")
            failed = len(batch_results) - successful
            
            print(f"\n[SUMMARY] Batch Processing Results:")
            print(f"  Successful: {successful}/{len(batch_results)}")
            print(f"  Failed: {failed}/{len(batch_results)}")
            
            if successful > 0:
                # Calculate averages for successful tickets
                sentiment_scores = []
                quality_scores = []
                
                for result in batch_results:
                    if result.get("status") == "completed":
                        sentiment = result.get("sentiment", {})
                        quality = result.get("quality", {})
                        
                        if sentiment.get("confidence"):
                            sentiment_scores.append(sentiment["confidence"])
                        if quality.get("overall_score"):
                            quality_scores.append(quality["overall_score"])
                
                if sentiment_scores:
                    avg_sentiment_confidence = sum(sentiment_scores) / len(sentiment_scores)
                    print(f"  Average Sentiment Confidence: {avg_sentiment_confidence:.3f}")
                
                if quality_scores:
                    avg_quality_score = sum(quality_scores) / len(quality_scores)
                    print(f"  Average Quality Score: {avg_quality_score:.3f}")
                
                # Sentiment distribution
                sentiments = []
                for result in batch_results:
                    if result.get("status") == "completed":
                        sentiment = result.get("sentiment", {}).get("sentiment")
                        if sentiment:
                            sentiments.append(sentiment)
                
                if sentiments:
                    sentiment_counts = {}
                    for sentiment in sentiments:
                        sentiment_counts[sentiment] = sentiment_counts.get(sentiment, 0) + 1
                    
                    print(f"\n[ANALYSIS] Sentiment Distribution:")
                    for sentiment, count in sentiment_counts.items():
                        print(f"    {sentiment.capitalize()}: {count}")

            # Display detailed results for each ticket
            print(f"\n[STEP 4] Detailed Results:")
            print("-" * 50)
            
            for result in batch_results:
                ticket_id = result.get("ticket_id", "Unknown")
                status = result.get("status", "unknown")
                status_text = "[SUCCESS]" if status == "completed" else "[FAILED]"
                
                print(f"\n{status_text} {ticket_id}:")
                
                if status == "completed":
                    # Show detailed analysis
                    sentiment = result.get("sentiment", {})
                    root_cause = result.get("root_cause", {})
                    quality = result.get("quality", {})
                    
                    print(f"  Analysis Results:")
                    print(f"    Sentiment: {sentiment.get('sentiment', 'N/A')} ({sentiment.get('confidence', 0):.2f})")
                    print(f"    Root Cause: {root_cause.get('root_cause', 'N/A')} ({root_cause.get('confidence', 0):.2f})")
                    print(f"    Overall Quality: {quality.get('overall_score', 0):.2f}")
                    
                    # Show first suggestion if available
                    suggestions = quality.get("suggestions", [])
                    if suggestions:
                        print(f"  Top Suggestion: {suggestions[0]}")
                            
                else:
                    print(f"  Error: {result.get('error', 'Unknown error')}")

        except Exception as e:
            print(f"[ERROR] Batch processing failed: {str(e)}")

        # Final summary
        print(f"\n" + "=" * 60)
        print("LANGGRAPH ORCHESTRATION COMPLETE")
        print("=" * 60)
        
        if 'batch_results' in locals():
            print(f"Total tickets processed: {len(batch_results)}")
            print(f"Successful: {successful}")
            print(f"Failed: {failed}")
            
            if successful > 0 and 'avg_sentiment_confidence' in locals():
                print(f"\nSystem Performance:")
                if sentiment_scores:
                    print(f"  Average Sentiment Confidence: {avg_sentiment_confidence:.1%}")
                if quality_scores:
                    print(f"  Average Solution Quality: {avg_quality_score:.1%}")
        
        print(f"\nCheck the logs/ directory for detailed agent logs")
        print(f"Check the db/ directory for stored ticket data and analysis results")
        
    except ImportError as e:
        print(f"[ERROR] Import failed: {e}")
        print("Make sure to install required packages:")
        print("  pip install transformers torch")
        print("  pip install sentence-transformers spacy chromadb")
        print("  pip install plotly pandas reportlab google-generativeai")
        print("  python -m spacy download en_core_web_sm")
        
    except Exception as e:
        print(f"[ERROR] LangGraph orchestration failed: {str(e)}")
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()
        
        print(f"\nTroubleshooting tips:")
        print(f"  1. Set GEMINI_API_KEY environment variable")
        print(f"  2. Ensure all dependencies are installed")
        print(f"  3. Check that logs/ and db/ directories exist")
        print(f"  4. Verify that all agent files are in the agents/ directory")

def test_system_setup():
    """Test system setup and requirements"""
    print("Testing System Setup")
    print("=" * 30)
    
    # Test directory structure
    print("1. Checking directories...")
    required_dirs = ["agents", "orchestration", "memory"]
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"  [OK] {directory}/ exists")
        else:
            print(f"  [MISSING] {directory}/ not found")
    
    # Test environment variables
    print("\n2. Checking environment...")
    if os.getenv("GEMINI_API_KEY"):
        print("  [OK] GEMINI_API_KEY is set")
    else:
        print("  [WARNING] GEMINI_API_KEY not set")
    
    # Test imports
    print("\n3. Testing imports...")
    try:
        from agents.sentiment_agent import SentimentAgent
        print("  [OK] SentimentAgent")
    except ImportError as e:
        print(f"  [ERROR] SentimentAgent: {e}")
    
    try:
        from orchestration.langgraph_orchestrator import LangGraphOrchestrator
        print("  [OK] LangGraphOrchestrator")
    except ImportError as e:
        print(f"  [ERROR] LangGraphOrchestrator: {e}")
    
    print("\nSetup test complete!")

if __name__ == "__main__":
    # Test system first
    test_system_setup()
    print("\n" + "="*60)
    
    # Run main demo
    main()