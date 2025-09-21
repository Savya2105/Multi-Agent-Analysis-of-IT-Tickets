# """
# LangGraph-based Agent Orchestration System
# """
# from typing import Dict, Any, List, TypedDict, Annotated
# from langgraph.graph import StateGraph, END
# from langgraph.prebuilt import ToolNode
# import operator
# from agents.sentiment_agent import SentimentAgent
# from agents.root_cause_agent import RootCauseAgent  
# from agents.solution_evaluator import SolutionEvaluatorAgent
# from agents.report_generator import ReportGenerator
# from memory.shared_memory import SharedMemory

# class TicketAnalysisState(TypedDict):
#     """State for ticket analysis workflow"""
#     ticket_id: str
#     ticket_text: str
#     resolution_text: str
#     created_at: str
#     resolved_at: str
#     sentiment_result: Dict[str, Any]
#     root_cause_result: Dict[str, Any]
#     quality_result: Dict[str, Any]
#     messages: Annotated[List[Dict], operator.add]
#     next_agent: str
#     error: str

# class LangGraphOrchestrator:
#     """LangGraph-based orchestration for IT ticket analysis"""
    
#     def __init__(self, openai_api_key: str = None):
#         self.shared_memory = SharedMemory()
#         self.agents = self._initialize_agents(openai_api_key)
#         self.workflow = self._build_workflow()
        
#     def _initialize_agents(self, openai_api_key: str):
#         """Initialize all agents"""
#         return {
#             "sentiment": SentimentAgent(self.shared_memory),
#             "root_cause": RootCauseAgent(self.shared_memory, openai_api_key),
#             "quality": SolutionEvaluatorAgent(self.shared_memory, openai_api_key),
#             "report": ReportGenerator(self.shared_memory, openai_api_key)
#         }
    
#     def _build_workflow(self) -> StateGraph:
#         """Build the LangGraph workflow"""
#         workflow = StateGraph(TicketAnalysisState)
        
#         # Add nodes for each agent
#         workflow.add_node("sentiment_analysis", self._sentiment_node)
#         workflow.add_node("root_cause_analysis", self._root_cause_node)
#         workflow.add_node("quality_evaluation", self._quality_node)
#         workflow.add_node("report_generation", self._report_node)
        
#         # Define the workflow edges
#         workflow.set_entry_point("sentiment_analysis")
#         workflow.add_edge("sentiment_analysis", "root_cause_analysis")
#         workflow.add_edge("root_cause_analysis", "quality_evaluation")  
#         workflow.add_edge("quality_evaluation", END)
        
#         # Conditional edge for report generation
#         workflow.add_conditional_edges(
#             "quality_evaluation",
#             self._should_generate_report,
#             {
#                 "generate_report": "report_generation",
#                 "end": END
#             }
#         )
#         workflow.add_edge("report_generation", END)
        
#         return workflow.compile()
    
#     def _sentiment_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
#         """Process sentiment analysis"""
#         try:
#             input_data = {
#                 "ticket_id": state["ticket_id"],
#                 "text": state["ticket_text"]
#             }
            
#             result = self.agents["sentiment"].process(input_data)
            
#             state["sentiment_result"] = result
#             state["messages"].append({
#                 "agent": "sentiment",
#                 "status": "completed",
#                 "result": result
#             })
            
#         except Exception as e:
#             state["error"] = f"Sentiment analysis failed: {str(e)}"
#             state["sentiment_result"] = {"error": str(e), "sentiment": "unknown", "confidence": 0.0}
#             state["messages"].append({
#                 "agent": "sentiment",
#                 "status": "failed",
#                 "error": str(e)
#             })
#             return state
            
#         return state
    
#     def _root_cause_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
#         """Process root cause analysis"""
#         try:
#             input_data = {
#                 "ticket_id": state["ticket_id"],
#                 "text": state["ticket_text"],
#                 "sentiment": state["sentiment_result"].get("sentiment", "neutral")
#             }
            
#             result = self.agents["root_cause"].process(input_data)
            
#             state["root_cause_result"] = result
#             state["messages"].append({
#                 "agent": "root_cause", 
#                 "status": "completed",
#                 "result": result
#             })
            
#         except Exception as e:
#             state["error"] = f"Root cause analysis failed: {str(e)}"
#             state["root_cause_result"] = {"error": str(e), "root_cause": "unknown", "confidence": 0.0}
#             state["messages"].append({
#                 "agent": "root_cause",
#                 "status": "failed",
#                 "error": str(e)
#             })
#             return state
    
#     def _quality_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
#         """Process quality evaluation"""
#         try:
#             input_data = {
#                 "ticket_id": state["ticket_id"],
#                 "text": state["ticket_text"],
#                 "resolution": state["resolution_text"],
#                 "created_at": state["created_at"],
#                 "resolved_at": state["resolved_at"]
#             }
            
#             result = self.agents["quality"].process(input_data)
            
#             state["quality_result"] = result
#             state["messages"].append({
#                 "agent": "quality",
#                 "status": "completed", 
#                 "result": result
#             })
            
#         except Exception as e:
#             state["error"] = f"Quality evaluation failed: {str(e)}"
#             state["quality_result"] = {"error": str(e), "overall_score": 0.0}
#             state["messages"].append({
#                 "agent": "quality",
#                 "status": "failed",
#                 "error": str(e)
#             })
#             return state
    
#     def _report_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
#         """Generate report"""
#         try:
#             input_data = {
#                 "report_type": "ticket_analysis",
#                 "date_range": 30
#             }
            
#             result = self.agents["report"].process(input_data)
            
#             state["messages"].append({
#                 "agent": "report",
#                 "status": "completed",
#                 "result": result
#             })
            
#         except Exception as e:
#             state["error"] = f"Report generation failed: {str(e)}"
            
#         return state
    
#     def _should_generate_report(self, state: TicketAnalysisState) -> str:
#         """Determine if report should be generated"""
#         # Generate report every 10th ticket or on request
#         if state["ticket_id"].endswith("0") or state.get("generate_report", False):
#             return "generate_report"
#         return "end"
    
#     def process_ticket(self, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
#         """Process a single ticket through the workflow"""
#         initial_state = TicketAnalysisState(
#             ticket_id=ticket_data["ticket_id"],
#             ticket_text=ticket_data["text"],
#             resolution_text=ticket_data.get("resolution", ""),
#             created_at=ticket_data.get("created_at", ""),
#             resolved_at=ticket_data.get("resolved_at", ""),
#             sentiment_result={},
#             root_cause_result={},
#             quality_result={},
#             messages=[],
#             next_agent="sentiment",
#             error=""
#         )
        
#         # Store ticket in shared memory
#         self.shared_memory.store_ticket(
#             ticket_data["ticket_id"],
#             ticket_data["text"],
#             ticket_data.get("resolution", "")
#         )
        
#         # Run the workflow
#         final_state = self.workflow.invoke(initial_state)
        
#         return {
#             "ticket_id": final_state["ticket_id"],
#             "sentiment": final_state["sentiment_result"],
#             "root_cause": final_state["root_cause_result"],
#             "quality": final_state["quality_result"],
#             "messages": final_state["messages"],
#             "error": final_state.get("error", "")
#         }
    
#     def process_batch(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
#         """Process multiple tickets"""
#         results = []
        
#         for ticket in tickets:
#             result = self.process_ticket(ticket)
#             results.append(result)
            
#         return results
"""
Fixed LangGraph Orchestrator for IT Ticket Analysis
"""

from typing import Dict, Any, List, TypedDict, Annotated, Optional
import operator
import logging
from datetime import datetime

from agents.sentiment_agent import SentimentAgent
from agents.root_cause_agent import RootCauseAgent
from agents.solution_evaluator import SolutionEvaluatorAgent
from agents.report_generator import ReportGenerator
from memory.shared_memory import SharedMemory

class TicketAnalysisState(TypedDict):
    """State for ticket analysis workflow"""
    ticket_id: str
    ticket_text: str
    resolution_text: str
    created_at: str
    resolved_at: str
    sentiment_result: Dict[str, Any]
    root_cause_result: Dict[str, Any]
    quality_result: Dict[str, Any]
    messages: Annotated[List[Dict], operator.add]
    next_agent: str
    error: str
    completed_agents: List[str]
    workflow_status: str

class LangGraphOrchestrator:
    """Enhanced LangGraph-based orchestration for IT ticket analysis"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        self.shared_memory = SharedMemory()
        self.agents = self._initialize_agents(openai_api_key)
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Setup logging for the orchestrator"""
        logger = logging.getLogger("LangGraphOrchestrator")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            import os
            os.makedirs("logs", exist_ok=True)
            handler = logging.FileHandler("logs/orchestrator.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _initialize_agents(self, openai_api_key: Optional[str]):
        """Initialize all agents with proper error handling"""
        try:
            agents = {
                "sentiment": SentimentAgent(self.shared_memory),
                "root_cause": RootCauseAgent(self.shared_memory),
                "quality": SolutionEvaluatorAgent(self.shared_memory),
                "report": ReportGenerator(self.shared_memory)
            }
            return agents
        except Exception as e:
            print(f"Warning: Failed to initialize some agents: {e}")
            # Return minimal working agents
            return {
                "sentiment": SentimentAgent(self.shared_memory),
                "root_cause": RootCauseAgent(self.shared_memory),
                "quality": SolutionEvaluatorAgent(self.shared_memory),
            }
    
    def _sentiment_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
        """Process sentiment analysis with enhanced error handling"""
        self.logger.info(f"Processing sentiment analysis for ticket {state['ticket_id']}")
        
        try:
            input_data = {
                "ticket_id": state["ticket_id"],
                "text": state["ticket_text"]
            }
            
            result = self.agents["sentiment"].process(input_data)
            
            # Ensure result has required fields
            if not isinstance(result, dict):
                result = {"error": "Invalid result format", "sentiment": "unknown", "confidence": 0.0}
            
            state["sentiment_result"] = result
            state["completed_agents"].append("sentiment")
            
            if "error" not in result:
                state["messages"].append({
                    "agent": "sentiment",
                    "status": "completed",
                    "result": {
                        "sentiment": result.get("sentiment", "unknown"),
                        "confidence": result.get("confidence", 0.0)
                    }
                })
                self.logger.info(f"Sentiment analysis completed for {state['ticket_id']}")
            else:
                state["messages"].append({
                    "agent": "sentiment", 
                    "status": "failed",
                    "error": result["error"]
                })
                self.logger.error(f"Sentiment analysis failed for {state['ticket_id']}: {result['error']}")
                
        except Exception as e:
            error_msg = f"Sentiment analysis exception: {str(e)}"
            self.logger.error(error_msg)
            
            state["sentiment_result"] = {"error": error_msg, "sentiment": "unknown", "confidence": 0.0}
            state["messages"].append({
                "agent": "sentiment",
                "status": "failed", 
                "error": error_msg
            })
        
        return state
    
    def _root_cause_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
        """Process root cause analysis with enhanced error handling"""
        self.logger.info(f"Processing root cause analysis for ticket {state['ticket_id']}")
        
        try:
            # Get sentiment from previous step
            sentiment = "neutral"
            if state["sentiment_result"] and "sentiment" in state["sentiment_result"]:
                sentiment = state["sentiment_result"]["sentiment"]
            
            input_data = {
                "ticket_id": state["ticket_id"],
                "text": state["ticket_text"],
                "sentiment": sentiment
            }
            
            result = self.agents["root_cause"].process(input_data)
            
            # Ensure result has required fields
            if not isinstance(result, dict):
                result = {"error": "Invalid result format", "root_cause": "unknown", "confidence": 0.0}
            
            state["root_cause_result"] = result
            state["completed_agents"].append("root_cause")
            
            if "error" not in result:
                state["messages"].append({
                    "agent": "root_cause",
                    "status": "completed",
                    "result": {
                        "root_cause": result.get("root_cause", "unknown"),
                        "confidence": result.get("confidence", 0.0)
                    }
                })
                self.logger.info(f"Root cause analysis completed for {state['ticket_id']}")
            else:
                state["messages"].append({
                    "agent": "root_cause",
                    "status": "failed",
                    "error": result["error"]
                })
                self.logger.error(f"Root cause analysis failed for {state['ticket_id']}: {result['error']}")
                
        except Exception as e:
            error_msg = f"Root cause analysis exception: {str(e)}"
            self.logger.error(error_msg)
            
            state["root_cause_result"] = {"error": error_msg, "root_cause": "unknown", "confidence": 0.0}
            state["messages"].append({
                "agent": "root_cause",
                "status": "failed",
                "error": error_msg
            })
        
        return state
    
    def _quality_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
        """Process quality evaluation with enhanced error handling"""
        self.logger.info(f"Processing quality evaluation for ticket {state['ticket_id']}")
        
        try:
            input_data = {
                "ticket_id": state["ticket_id"],
                "text": state["ticket_text"],
                "resolution": state["resolution_text"],
                "created_at": state["created_at"],
                "resolved_at": state["resolved_at"]
            }
            
            result = self.agents["quality"].process(input_data)
            
            # Ensure result has required fields
            if not isinstance(result, dict):
                result = {"error": "Invalid result format", "overall_score": 0.0}
            
            state["quality_result"] = result
            state["completed_agents"].append("quality")
            
            if "error" not in result:
                state["messages"].append({
                    "agent": "quality",
                    "status": "completed", 
                    "result": {
                        "overall_score": result.get("overall_score", 0.0),
                        "suggestions": result.get("suggestions", [])
                    }
                })
                self.logger.info(f"Quality evaluation completed for {state['ticket_id']}")
            else:
                state["messages"].append({
                    "agent": "quality",
                    "status": "failed",
                    "error": result["error"] 
                })
                self.logger.error(f"Quality evaluation failed for {state['ticket_id']}: {result['error']}")
                
        except Exception as e:
            error_msg = f"Quality evaluation exception: {str(e)}"
            self.logger.error(error_msg)
            
            state["quality_result"] = {"error": error_msg, "overall_score": 0.0}
            state["messages"].append({
                "agent": "quality",
                "status": "failed",
                "error": error_msg
            })
        
        return state
    
    def _report_node(self, state: TicketAnalysisState) -> TicketAnalysisState:
        """Generate report with enhanced error handling"""
        self.logger.info("Processing report generation")
        
        try:
            if "report" in self.agents:
                input_data = {
                    "report_type": "ticket_analysis",
                    "date_range": 30
                }
                
                result = self.agents["report"].process(input_data)
                
                state["messages"].append({
                    "agent": "report",
                    "status": "completed" if "error" not in result else "failed",
                    "result": result
                })
                self.logger.info("Report generation completed")
            else:
                state["messages"].append({
                    "agent": "report",
                    "status": "skipped",
                    "reason": "Report agent not available"
                })
                
        except Exception as e:
            error_msg = f"Report generation exception: {str(e)}"
            self.logger.error(error_msg)
            
            state["messages"].append({
                "agent": "report",
                "status": "failed",
                "error": error_msg
            })
        
        return state
    
    def _should_generate_report(self, state: TicketAnalysisState) -> str:
        """Determine if report should be generated"""
        # Generate report for every 10th ticket or on request
        if state["ticket_id"].endswith("0") or state.get("generate_report", False):
            return "generate_report"
        return "end"
    
    def process_ticket(self, ticket_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a single ticket through the workflow with sequential execution"""
        self.logger.info(f"Starting workflow for ticket {ticket_data.get('ticket_id', 'unknown')}")
        
        # Initialize state
        initial_state = TicketAnalysisState(
            ticket_id=ticket_data["ticket_id"],
            ticket_text=ticket_data["text"],
            resolution_text=ticket_data.get("resolution", ""),
            created_at=ticket_data.get("created_at", ""),
            resolved_at=ticket_data.get("resolved_at", ""),
            sentiment_result={},
            root_cause_result={},
            quality_result={},
            messages=[],
            next_agent="sentiment",
            error="",
            completed_agents=[],
            workflow_status="running"
        )
        
        # Store ticket in shared memory
        try:
            self.shared_memory.store_ticket(
                ticket_data["ticket_id"],
                ticket_data["text"],
                ticket_data.get("resolution", "")
            )
        except Exception as e:
            self.logger.error(f"Failed to store ticket in shared memory: {e}")
        
        # Execute workflow sequentially
        state = initial_state
        
        # Step 1: Sentiment Analysis
        state = self._sentiment_node(state)
        
        # Step 2: Root Cause Analysis  
        state = self._root_cause_node(state)
        
        # Step 3: Quality Evaluation
        state = self._quality_node(state)
        
        # Step 4: Report Generation (conditional)
        if self._should_generate_report(state) == "generate_report":
            state = self._report_node(state)
        
        # Update final state
        state["workflow_status"] = "completed"
        
        # Build final result
        final_result = {
            "ticket_id": state["ticket_id"],
            "sentiment": state["sentiment_result"],
            "root_cause": state["root_cause_result"], 
            "quality": state["quality_result"],
            "messages": state["messages"],
            "completed_agents": state["completed_agents"],
            "workflow_status": state["workflow_status"],
            "processed_at": str(datetime.now()),
            "status": "completed" if not state.get("error") else "failed"
        }
        
        if state.get("error"):
            final_result["error"] = state["error"]
        
        self.logger.info(f"Workflow completed for ticket {ticket_data['ticket_id']} with status {final_result['status']}")
        
        return final_result
    
    def process_batch(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process multiple tickets sequentially"""
        self.logger.info(f"Starting batch processing of {len(tickets)} tickets")
        
        results = []
        for i, ticket in enumerate(tickets, 1):
            self.logger.info(f"Processing batch ticket {i}/{len(tickets)}: {ticket.get('ticket_id', 'unknown')}")
            try:
                result = self.process_ticket(ticket)
                results.append(result)
            except Exception as e:
                error_result = {
                    "ticket_id": ticket.get("ticket_id", "unknown"),
                    "error": str(e),
                    "status": "failed",
                    "processed_at": str(datetime.now()),
                    "messages": [{"agent": "orchestrator", "status": "failed", "error": str(e)}]
                }
                results.append(error_result)
                self.logger.error(f"Failed to process ticket {ticket.get('ticket_id', 'unknown')}: {e}")
        
        self.logger.info(f"Batch processing completed: {len(results)} tickets processed")
        return results
    
    def generate_report(self, report_type: str = "summary", date_range: int = 30) -> Dict[str, Any]:
        """Generate a comprehensive report"""
        self.logger.info(f"Generating {report_type} report for last {date_range} days")
        
        try:
            if "report" in self.agents:
                return self.agents["report"].process({
                    "report_type": report_type,
                    "date_range": date_range
                })
            else:
                return {
                    "error": "Report agent not available",
                    "report_type": report_type,
                    "date_range": date_range,
                    "generated_at": str(datetime.now())
                }
        except Exception as e:
            self.logger.error(f"Report generation failed: {e}")
            return {
                "error": str(e),
                "report_type": report_type,
                "date_range": date_range,
                "generated_at": str(datetime.now())
            }