"""
Solution Quality Evaluation Agent
"""
from agents.base_agent import BaseAgent
from sentence_transformers import SentenceTransformer
import numpy as np
from datetime import datetime, timedelta
from google import genai
import os
from typing import Dict, Any, List
import re

class SolutionEvaluatorAgent(BaseAgent):
    """Agent for evaluating IT solution quality"""
    
    def __init__(self, shared_memory):
        super().__init__("SolutionEvaluator", shared_memory)
        self.gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate solution quality"""
        ticket_id = input_data.get("ticket_id")
        ticket_text = input_data.get("text", "")
        resolution_text = input_data.get("resolution", "")
        created_at = input_data.get("created_at")
        resolved_at = input_data.get("resolved_at")
        
        try:
            # Evaluate solution effectiveness
            effectiveness_score = self._evaluate_solution_effectiveness(ticket_text, resolution_text)
            
            # Evaluate response timeliness
            timeliness_score = self._evaluate_timeliness(created_at, resolved_at)
            
            # Analyze semantic similarity between problem and solution
            similarity_score = self._calculate_semantic_similarity(ticket_text, resolution_text)
            
            # Detect customer frustration markers
            frustration_markers = self._detect_frustration_markers(ticket_text)
            
            # Generate overall quality score
            overall_score = self._calculate_overall_score(
                effectiveness_score, timeliness_score, similarity_score, frustration_markers
            )
            
            # Generate improvement suggestions
            suggestions = self._generate_suggestions(
                effectiveness_score, timeliness_score, similarity_score, frustration_markers
            )
            
            result = {
                "overall_score": overall_score,
                "effectiveness_score": effectiveness_score,
                "timeliness_score": timeliness_score,
                "similarity_score": similarity_score,
                "frustration_markers": frustration_markers,
                "suggestions": suggestions,
                "processed_at": str(datetime.now())
            }
            
            self.log_activity("Solution Quality Evaluation Complete", {
                "ticket_id": ticket_id,
                "overall_score": overall_score
            })
            
            self.store_result(ticket_id, result)
            return result
            
        except Exception as e:
            self.logger.error(f"Solution evaluation failed: {e}")
            return {"error": str(e), "overall_score": 0.0}
    
    def _evaluate_solution_effectiveness(self, ticket_text: str, resolution_text: str) -> float:
        """Evaluate how effectively the solution addresses the problem"""
        if not self.gemini_client or not resolution_text:
            return 0.5  # Default score if no LLM or resolution
        
        prompt = f"""
        Evaluate how effectively the following resolution addresses the original problem.
        Rate from 1-5 where 1 is completely ineffective and 5 is perfectly effective.
        
        Original Problem: {ticket_text}
        Resolution: {resolution_text}
        
        Consider:
        - Does the resolution directly address the stated issue?
        - Is the solution technically sound?
        - Is the explanation clear and complete?
        - Are there any gaps or missing steps?
        
        Respond with only a number from 1-5 and a brief explanation.
        Format: Score: X, Explanation: [your explanation]
        """
        
        try:
            response = self.gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"temperature": 0.1}
            )
            
            content = response.text
            score_match = re.search(r'Score:\s*(\d+)', content)
            if score_match:
                score = int(score_match.group(1))
                return min(max(score / 5.0, 0.0), 1.0)  # Normalize to 0-1
            
        except Exception as e:
            self.logger.error(f"Effectiveness evaluation failed: {e}")
        
        return 0.5
    
    def _evaluate_timeliness(self, created_at: str, resolved_at: str) -> float:
        """Evaluate response timeliness"""
        if not created_at or not resolved_at:
            return 0.5
        
        try:
            created = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            resolved = datetime.fromisoformat(resolved_at.replace('Z', '+00:00'))
            
            response_time = (resolved - created).total_seconds() / 3600  # Hours
            
            # Scoring based on response time
            if response_time <= 1:  # Within 1 hour
                return 1.0
            elif response_time <= 4:  # Within 4 hours
                return 0.8
            elif response_time <= 24:  # Within 1 day
                return 0.6
            elif response_time <= 72:  # Within 3 days
                return 0.4
            else:  # More than 3 days
                return 0.2
                
        except Exception as e:
            self.logger.error(f"Timeliness evaluation failed: {e}")
            return 0.5
    
    def _calculate_semantic_similarity(self, ticket_text: str, resolution_text: str) -> float:
        """Calculate semantic similarity between problem and solution"""
        if not ticket_text or not resolution_text:
            return 0.0
        
        try:
            # Generate embeddings
            ticket_embedding = self.embedding_model.encode([ticket_text])
            resolution_embedding = self.embedding_model.encode([resolution_text])
            
            # Calculate cosine similarity
            similarity = np.dot(ticket_embedding[0], resolution_embedding[0]) / (
                np.linalg.norm(ticket_embedding[0]) * np.linalg.norm(resolution_embedding[0])
            )
            
            return float(similarity)
            
        except Exception as e:
            self.logger.error(f"Similarity calculation failed: {e}")
            return 0.0
    
    def _detect_frustration_markers(self, ticket_text: str) -> Dict[str, Any]:
        """Detect customer frustration markers in ticket text"""
        frustration_keywords = [
            "urgent", "asap", "immediately", "frustrated", "angry", "unacceptable",
            "terrible", "awful", "horrible", "worst", "disaster", "emergency",
            "critical", "breaking", "down", "not working", "broken"
        ]
        
        escalation_phrases = [
            "speak to manager", "escalate", "supervisor", "complaint",
            "this is ridiculous", "fed up", "had enough"
        ]
        
        text_lower = ticket_text.lower()
        
        frustration_count = sum(1 for keyword in frustration_keywords if keyword in text_lower)
        escalation_count = sum(1 for phrase in escalation_phrases if phrase in text_lower)
        
        # Detect excessive punctuation (!!!, ???)
        excessive_punctuation = len(re.findall(r'[!?]{2,}', ticket_text))
        
        # Detect ALL CAPS words
        caps_words = len(re.findall(r'\b[A-Z]{3,}\b', ticket_text))
        
        frustration_score = min((frustration_count + escalation_count + excessive_punctuation + caps_words) / 10, 1.0)
        
        return {
            "frustration_score": frustration_score,
            "frustration_keywords": frustration_count,
            "escalation_phrases": escalation_count,
            "excessive_punctuation": excessive_punctuation,
            "caps_words": caps_words,
            "high_priority": frustration_score > 0.7
        }
    
    def _calculate_overall_score(self, effectiveness: float, timeliness: float, 
                               similarity: float, frustration: Dict) -> float:
        """Calculate overall solution quality score"""
        # Weighted average with frustration penalty
        base_score = (effectiveness * 0.5 + timeliness * 0.3 + similarity * 0.2)
        
        # Apply frustration penalty
        frustration_penalty = frustration["frustration_score"] * 0.2
        
        overall_score = max(base_score - frustration_penalty, 0.0)
        
        return round(overall_score, 3)
    
    def _generate_suggestions(self, effectiveness: float, timeliness: float,
                            similarity: float, frustration: Dict) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        if effectiveness < 0.6:
            suggestions.append("Consider providing more detailed resolution steps")
            suggestions.append("Ensure the solution directly addresses the root cause")
        
        if timeliness < 0.6:
            suggestions.append("Improve response time to enhance customer satisfaction")
            suggestions.append("Consider automated acknowledgment for faster initial response")
        
        if similarity < 0.3:
            suggestions.append("Ensure resolution is more closely aligned with the reported issue")
        
        if frustration["high_priority"]:
            suggestions.append("High frustration detected - consider escalation or follow-up")
            suggestions.append("Provide additional customer care for frustrated customers")
        
        if not suggestions:
            suggestions.append("Good solution quality - maintain current standards")
        
        return suggestions
