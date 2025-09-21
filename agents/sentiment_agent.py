"""
Sentiment Analysis Agent using HuggingFace Transformers
"""
from agents.base_agent import BaseAgent
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
from typing import Dict, Any, List
import numpy as np
from datetime import datetime


class SentimentAgent(BaseAgent):
    """Agent for analyzing customer sentiment in IT tickets"""
    
    def __init__(self, shared_memory, model_name: str = "j-hartmann/sentiment-roberta-large-english-3-classes"):
        super().__init__("SentimentAgent", shared_memory)
        self.model_name = model_name
        self.sentiment_pipeline = self._load_model()
        
    def _load_model(self):
        """Load sentiment analysis model"""
        try:
            pipeline_model = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                return_all_scores=True
            )
            self.logger.info(f"Loaded sentiment model: {self.model_name}")
            return pipeline_model
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            # Fallback to default model
            return pipeline("sentiment-analysis", return_all_scores=True)
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze sentiment of ticket text"""
        ticket_id = input_data.get("ticket_id")
        ticket_text = input_data.get("text", "")
        
        if not ticket_text:
            return {"error": "No ticket text provided"}
        
        try:
            # Analyze sentiment
            results = self.sentiment_pipeline(ticket_text)[0]
            
            # Process results to get highest confidence prediction
            sentiment_scores = {result['label']: result['score'] for result in results}
            
            # Get primary sentiment
            primary_sentiment = max(sentiment_scores.items(), key=lambda x: x[1])
            
            # Calculate confidence metrics
            confidence_score = primary_sentiment[1]
            sentiment_label = self._normalize_sentiment_label(primary_sentiment[0])
            
            # Store historical data for learning
            self._store_sentiment_example(ticket_text, sentiment_label, confidence_score)
            
            result = {
                "sentiment": sentiment_label,
                "confidence": float(confidence_score),
                "all_scores": sentiment_scores,
                "processed_at": str(datetime.now())
            }
            
            self.log_activity("Sentiment Analysis Complete", {
                "ticket_id": ticket_id,
                "sentiment": sentiment_label,
                "confidence": confidence_score
            })
            
            self.store_result(ticket_id, result)
            return result
            
        except Exception as e:
            self.logger.error(f"Sentiment analysis failed: {e}")
            return {"error": str(e), "sentiment": "unknown", "confidence": 0.0}
    
    def _normalize_sentiment_label(self, label: str) -> str:
        """Normalize sentiment labels to standard format"""
        label_mapping = {
            "POSITIVE": "positive",
            "NEGATIVE": "negative", 
            "NEUTRAL": "neutral",
            "LABEL_0": "negative",
            "LABEL_1": "positive"
        }
        return label_mapping.get(label.upper(), label.lower())
    
    def _store_sentiment_example(self, text: str, sentiment: str, confidence: float):
        """Store sentiment example for future learning"""
        if confidence > 0.8:  # Only store high-confidence examples
            self.shared_memory.kb_collection.upsert(
                documents=[text],
                metadatas=[{
                    "type": "sentiment_example",
                    "sentiment": sentiment,
                    "confidence": confidence
                }],
                ids=[f"sentiment_{hash(text)}"]
            )
    
    def get_historical_sentiment_patterns(self, text: str, n_results: int = 3) -> Dict:
        """Get similar sentiment patterns from history"""
        results = self.shared_memory.similarity_search(
            text, 
            collection_name="knowledge_base", 
            n_results=n_results
        )
        
        sentiment_patterns = []
        if results and 'metadatas' in results:
            for metadata in results['metadatas'][0]:
                if metadata.get('type') == 'sentiment_example':
                    sentiment_patterns.append({
                        'sentiment': metadata.get('sentiment'),
                        'confidence': metadata.get('confidence')
                    })
        
        return {"historical_patterns": sentiment_patterns}
