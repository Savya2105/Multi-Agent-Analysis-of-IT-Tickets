# """
# Simple Python Controller for Agent Orchestration
# """
# from typing import Dict, Any, List
# import asyncio
# import concurrent.futures
# import logging
# from datetime import datetime
# from agents.sentiment_agent import SentimentAgent
# from agents.root_cause_agent import RootCauseAgent
# from agents.solution_evaluator import SolutionEvaluatorAgent
# from agents.report_generator import ReportGenerator
# from memory.shared_memory import SharedMemory

# class SimpleController:
#     """Simple orchestration controller for IT ticket analysis"""
    
#     def __init__(self, openai_api_key: str = None, max_workers: int = 4):
#         self.shared_memory = SharedMemory()
#         self.max_workers = max_workers
#         self.logger = self._setup_logger()
        
#         # Initialize agents
#         self.agents = {
#             "sentiment": SentimentAgent(self.shared_memory),
#             "root_cause": RootCauseAgent(self.shared_memory),
#             "quality": SolutionEvaluatorAgent(self.shared_memory),
#             "report": ReportGenerator(self.shared_memory)
#         }
        
#     def _setup_logger(self) -> logging.Logger:
#         """Setup logging"""
#         logger = logging.getLogger("SimpleController")
#         logger.setLevel(logging.INFO)
        
#         if not logger.handlers:
#             handler = logging.FileHandler("logs/controller.log")
#             formatter = logging.Formatter(
#                 '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
#             )
#             handler.setFormatter(formatter)
#             logger.addHandler(handler)
            
#         return logger
    
#     def process_ticket(self, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
#         """Process a single ticket sequentially"""
#         ticket_id = ticket_data["ticket_id"]
        
#         try:
#             # Store ticket in shared memory
#             self.shared_memory.store_ticket(
#                 ticket_id,
#                 ticket_data["text"],
#                 ticket_data.get("resolution", "")
#             )
            
#             # Step 1: Sentiment Analysis
#             self.logger.info(f"Processing ticket {ticket_id} - Sentiment Analysis")
#             sentiment_result = self.agents["sentiment"].process({
#                 "ticket_id": ticket_id,
#                 "text": ticket_data["text"]
#             })
            
#             # Step 2: Root Cause Analysis
#             self.logger.info(f"Processing ticket {ticket_id} - Root Cause Analysis")
#             root_cause_result = self.agents["root_cause"].process({
#                 "ticket_id": ticket_id,
#                 "text": ticket_data["text"],
#                 "sentiment": sentiment_result.get("sentiment", "neutral")
#             })
            
#             # Step 3: Solution Quality Evaluation
#             self.logger.info(f"Processing ticket {ticket_id} - Quality Evaluation")
#             quality_result = self.agents["quality"].process({
#                 "ticket_id": ticket_id,
#                 "text": ticket_data["text"],
#                 "resolution": ticket_data.get("resolution", ""),
#                 "created_at": ticket_data.get("created_at", ""),
#                 "resolved_at": ticket_data.get("resolved_at", "")
#             })
            
#             # Compile results
#             result = {
#                 "ticket_id": ticket_id,
#                 "sentiment": sentiment_result,
#                 "root_cause": root_cause_result,
#                 "solution_quality": quality_result,
#                 "processed_at": str(datetime.now()),
#                 "status": "completed"
#             }
            
#             self.logger.info(f"Ticket {ticket_id} processing completed successfully")
#             return result
            
#         except Exception as e:
#             self.logger.error(f"Error processing ticket {ticket_id}: {str(e)}")
#             return {
#                 "ticket_id": ticket_id,
#                 "error": str(e),
#                 "status": "failed",
#                 "processed_at": str(datetime.now())
#             }
    
#     def process_batch(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
#         """Process multiple tickets in parallel"""
#         results = []
        
#         with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
#             # Submit all tickets for processing
#             future_to_ticket = {
#                 executor.submit(self.process_ticket, ticket): ticket 
#                 for ticket in tickets
#             }
            
#             # Collect results as they complete
#             for future in concurrent.futures.as_completed(future_to_ticket):
#                 ticket = future_to_ticket[future]
#                 try:
#                     result = future.result()
#                     results.append(result)
#                 except Exception as e:
#                     self.logger.error(f"Error in batch processing: {str(e)}")
#                     results.append({
#                         "ticket_id": ticket.get("ticket_id", "unknown"),
#                         "error": str(e),
#                         "status": "failed"
#                     })
        
#         return results
    
#     def generate_report(self, report_type: str = "summary", date_range: int = 30) -> Dict[str, Any]:
#         """Generate comprehensive report"""
#         self.logger.info(f"Generating {report_type} report for last {date_range} days")
        
#         try:
#             report_result = self.agents["report"].process({
#                 "report_type": report_type,
#                 "date_range": date_range
#             })
            
#             self.logger.info("Report generation completed successfully")
#             return report_result
            
#         except Exception as e:
#             self.logger.error(f"Report generation failed: {str(e)}")
#             return {"error": str(e), "status": "failed"}

"""
Simple Python Controller for Agent Orchestration - Updated for Simple Report Generator
"""

from typing import Dict, Any, List
import asyncio
import concurrent.futures
import logging
from datetime import datetime

from agents.sentiment_agent import SentimentAgent
from agents.root_cause_agent import RootCauseAgent
from agents.solution_evaluator import SolutionEvaluatorAgent
from agents.report_generator import ReportGenerator
from memory.shared_memory import SharedMemory

class SimpleController:
    """Simple orchestration controller for IT ticket analysis"""
    
    def __init__(self, openai_api_key: str = None, max_workers: int = 4):
        self.shared_memory = SharedMemory()
        self.max_workers = max_workers
        self.logger = self._setup_logger()
        
        # Initialize agents - now using simple report generator
        self.agents = {
            "sentiment": SentimentAgent(self.shared_memory),
            "root_cause": RootCauseAgent(self.shared_memory),
            "quality": SolutionEvaluatorAgent(self.shared_memory),
            "report": ReportGenerator(self.shared_memory)  # Simple, no-batch version
        }
    
    def _setup_logger(self) -> logging.Logger:
        """Setup logging"""
        logger = logging.getLogger("SimpleController")
        logger.setLevel(logging.INFO)
        if not logger.handlers:
            import os
            os.makedirs("logs", exist_ok=True)
            handler = logging.FileHandler("logs/controller.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        return logger
    
    def process_ticket(self, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single ticket sequentially"""
        ticket_id = ticket_data["ticket_id"]
        
        try:
            # Store ticket in shared memory
            self.shared_memory.store_ticket(
                ticket_id,
                ticket_data["text"],
                ticket_data.get("resolution", "")
            )
            
            # Step 1: Sentiment Analysis
            self.logger.info(f"Processing ticket {ticket_id} - Sentiment Analysis")
            sentiment_result = self.agents["sentiment"].process({
                "ticket_id": ticket_id,
                "text": ticket_data["text"]
            })
            
            # Step 2: Root Cause Analysis  
            self.logger.info(f"Processing ticket {ticket_id} - Root Cause Analysis")
            root_cause_result = self.agents["root_cause"].process({
                "ticket_id": ticket_id,
                "text": ticket_data["text"],
                "sentiment": sentiment_result.get("sentiment", "neutral")
            })
            
            # Step 3: Solution Quality Evaluation
            self.logger.info(f"Processing ticket {ticket_id} - Quality Evaluation")
            quality_result = self.agents["quality"].process({
                "ticket_id": ticket_id,
                "text": ticket_data["text"],
                "resolution": ticket_data.get("resolution", ""),
                "created_at": ticket_data.get("created_at", ""),
                "resolved_at": ticket_data.get("resolved_at", "")
            })
            
            # Compile results
            result = {
                "ticket_id": ticket_id,
                "sentiment": sentiment_result,
                "root_cause": root_cause_result,
                "solution_quality": quality_result,
                "processed_at": str(datetime.now()),
                "status": "completed"
            }
            
            self.logger.info(f"Ticket {ticket_id} processing completed successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing ticket {ticket_id}: {str(e)}")
            return {
                "ticket_id": ticket_id,
                "error": str(e),
                "status": "failed",
                "processed_at": str(datetime.now())
            }
    
    def generate_report(self, report_type: str = "summary", date_range: int = 30) -> Dict[str, Any]:
        """Generate PDF report using simple approach - no batch processing"""
        self.logger.info(f"Generating {report_type} report for last {date_range} days")
        
        try:
            # Simple call to report agent - it will query the DB for tickets in date range
            report_result = self.agents["report"].process({
                "report_type": report_type,
                "date_range": date_range
            })
            
            self.logger.info("Report generation completed successfully")
            return report_result
            
        except Exception as e:
            self.logger.error(f"Report generation failed: {str(e)}")
            return {"error": str(e), "status": "failed"}
    
    # Optional: Keep the batch processing if you want it, but commented out as per your request
    # def process_batch(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    #     """Process multiple tickets in parallel"""
    #     results = []
    #     with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
    #         # Submit all tickets for processing
    #         future_to_ticket = {
    #             executor.submit(self.process_ticket, ticket): ticket
    #             for ticket in tickets
    #         }
    #         
    #         # Collect results as they complete
    #         for future in concurrent.futures.as_completed(future_to_ticket):
    #             ticket = future_to_ticket[future]
    #             try:
    #                 result = future.result()
    #                 results.append(result)
    #             except Exception as e:
    #                 self.logger.error(f"Error in batch processing: {str(e)}")
    #                 results.append({
    #                     "ticket_id": ticket.get("ticket_id", "unknown"),
    #                     "error": str(e),
    #                     "status": "failed"
    #                 })
    #     
    #     return results