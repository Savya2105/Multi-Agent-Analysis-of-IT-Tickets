"""
Base Agent Class for IT Ticket Analysis System
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List
import logging
from datetime import datetime
import json

class BaseAgent(ABC):
    """Abstract base class for all agents in the system"""
    
    def __init__(self, agent_name: str, shared_memory: 'SharedMemory'):
        self.agent_name = agent_name
        self.shared_memory = shared_memory
        self.logger = self._setup_logger()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup logging for the agent"""
        logger = logging.getLogger(f"Agent.{self.agent_name}")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.FileHandler(f"logs/{self.agent_name}.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and return results"""
        pass
    
    def log_activity(self, activity: str, data: Dict[str, Any]):
        """Log agent activity"""
        self.logger.info(f"{activity}: {json.dumps(data, indent=2)}")
        
    def store_result(self, ticket_id: str, result: Dict[str, Any]):
        """Store result in shared memory"""
        self.shared_memory.store_result(self.agent_name, ticket_id, result)
