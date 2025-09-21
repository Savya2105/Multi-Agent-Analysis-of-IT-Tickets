# """
# Root Cause Identification Agent using RAG and NLP
# """
# from agents.base_agent import BaseAgent
# from transformers import pipeline
# import spacy
# from bertopic import BERTopic
# import os
# from google import genai
# from typing import Dict, Any, List
# import re
# from datetime import datetime
# import json


# class RootCauseAgent(BaseAgent):
#     """Agent for identifying root causes in IT tickets"""
    
#     def __init__(self, shared_memory):
#         super().__init__("RootCauseAgent", shared_memory)
#         self.gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
#         self.nlp = self._load_spacy_model()
#         self.ner_pipeline = pipeline("ner", model="dbmdz/bert-large-cased-finetuned-conll03-english")
#         self.topic_model = None
#         self._load_root_cause_kb()
        
#     def _load_spacy_model(self):
#         """Load spaCy model for NER"""
#         try:
#             return spacy.load("en_core_web_sm")
#         except OSError:
#             self.logger.warning("spaCy model not found, using basic NER")
#             return None
    
#     def _load_root_cause_kb(self):
#         """Load existing root cause knowledge base"""
#         self.root_cause_categories = {
#             "network_issue": ["network", "connectivity", "timeout", "dns", "firewall", "proxy"],
#             "software_bug": ["error", "bug", "crash", "exception", "failure", "malfunction"],
#             "access_request": ["access", "permission", "login", "password", "authentication", "authorization"],
#             "hardware_failure": ["hardware", "disk", "memory", "cpu", "server", "device"],
#             "configuration_issue": ["config", "setting", "parameter", "environment", "deployment"],
#             "user_error": ["user", "mistake", "incorrect", "wrong", "misuse"],
#             "performance_issue": ["slow", "performance", "lag", "delay", "response time"],
#             "integration_issue": ["integration", "api", "service", "third-party", "external"]
#         }
    
#     def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
#         """Identify root cause from ticket description"""
#         ticket_id = input_data.get("ticket_id")
#         ticket_text = input_data.get("text", "")
#         sentiment = input_data.get("sentiment", "neutral")
        
#         if not ticket_text:
#             return {"error": "No ticket text provided"}
        
#         try:
#             # Extract entities and keywords
#             entities = self._extract_entities(ticket_text)
#             keywords = self._extract_keywords(ticket_text)
            
#             # Perform RAG lookup for similar issues
#             similar_issues = self._rag_lookup(ticket_text)
            
#             # Use LLM for advanced root cause analysis
#             llm_analysis = self._llm_root_cause_analysis(ticket_text, sentiment, entities)
            
#             # Pattern matching with existing categories
#             pattern_match = self._pattern_matching(ticket_text, keywords)
            
#             # Combine all analyses
#             root_cause = self._combine_analyses(llm_analysis, pattern_match, similar_issues)
            
#             # Store new knowledge
#             self._store_root_cause_knowledge(ticket_text, root_cause)
            
#             result = {
#                 "root_cause": root_cause["category"],
#                 "confidence": root_cause["confidence"],
#                 "reasoning": root_cause["reasoning"],
#                 "entities": entities,
#                 "keywords": keywords,
#                 "similar_issues": similar_issues,
#                 "processed_at": str(datetime.now())
#             }
            
#             self.log_activity("Root Cause Analysis Complete", {
#                 "ticket_id": ticket_id,
#                 "root_cause": root_cause["category"],
#                 "confidence": root_cause["confidence"]
#             })
            
#             self.store_result(ticket_id, result)
#             return result
            
#         except Exception as e:
#             self.logger.error(f"Root cause analysis failed: {e}")
#             return {"error": str(e), "root_cause": "unknown", "confidence": 0.0}
    
#     def _extract_entities(self, text: str) -> List[Dict]:
#         """Extract named entities from text"""
#         entities = []
        
#         if self.nlp:
#             doc = self.nlp(text)
#             for ent in doc.ents:
#                 entities.append({
#                     "text": ent.text,
#                     "label": ent.label_,
#                     "start": ent.start_char,
#                     "end": ent.end_char
#                 })
#         else:
#             # Fallback to transformers NER
#             ner_results = self.ner_pipeline(text)
#             for result in ner_results:
#                 entities.append({
#                     "text": result["word"],
#                     "label": result["entity"],
#                     "confidence": result["score"]
#                 })
        
#         return entities
    
#     def _extract_keywords(self, text: str) -> List[str]:
#         """Extract keywords relevant to IT issues"""
#         # Simple keyword extraction - can be enhanced with TF-IDF
#         tech_keywords = []
#         text_lower = text.lower()
        
#         for category, keywords in self.root_cause_categories.items():
#             for keyword in keywords:
#                 if keyword in text_lower:
#                     tech_keywords.append(keyword)
        
#         return list(set(tech_keywords))
    
#     def _rag_lookup(self, text: str) -> List[Dict]:
#         """Perform RAG lookup for similar issues"""
#         similar_results = self.shared_memory.similarity_search(
#             text,
#             collection_name="knowledge_base",
#             n_results=5
#         )
        
#         similar_issues = []
#         if similar_results and 'documents' in similar_results:
#             for i, doc in enumerate(similar_results['documents'][0]):
#                 metadata = similar_results['metadatas'][0][i] if 'metadatas' in similar_results else {}
#                 similar_issues.append({
#                     "text": doc,
#                     "metadata": metadata,
#                     "distance": similar_results.get('distances', [[0]])[0][i]
#                 })
        
#         return similar_issues
    
#     def _llm_root_cause_analysis(self, text: str, sentiment: str, entities: List[Dict]) -> Dict:
#         """Use LLM for advanced root cause analysis"""
#         if not self.gemini_client:
#             return {"category": "unknown", "confidence": 0.5, "reasoning": "LLM not available"}
        
#         prompt = f"""
#         Analyze the following IT support ticket and identify the most likely root cause.
        
#         Ticket: {text}
#         Customer Sentiment: {sentiment}
#         Extracted Entities: {entities}
        
#         Possible root cause categories:
#         - network_issue
#         - software_bug  
#         - access_request
#         - hardware_failure
#         - configuration_issue
#         - user_error
#         - performance_issue
#         - integration_issue
        
#         Return ONLY valid JSON in this exact format with no additional text or markdown:
#         {{
#         "category": "category_name",
#         "confidence": 0.8,
#         "reasoning": "explanation of why this category was chosen"
#         }}
#         """
        
#         try:
#             resp = self.gemini_client.models.generate_content(
#                 model="gemini-2.5-flash",
#                 contents=prompt,
#                 config={"temperature": 0.1}
#             )
#             result = json.loads(resp.text)
#             return result
            
            
#         except Exception as e:
#             self.logger.error(f"LLM analysis failed: {e}")
#             return {"category": "unknown", "confidence": 0.3, "reasoning": f"LLM error: {e}"}
    
#     def _pattern_matching(self, text: str, keywords: List[str]) -> Dict:
#         """Pattern matching with existing root cause categories"""
#         text_lower = text.lower()
#         category_scores = {}
        
#         for category, category_keywords in self.root_cause_categories.items():
#             score = 0
#             matched_keywords = []
            
#             for keyword in category_keywords:
#                 if keyword in text_lower:
#                     score += 1
#                     matched_keywords.append(keyword)
            
#             if score > 0:
#                 category_scores[category] = {
#                     "score": score,
#                     "matched_keywords": matched_keywords
#                 }
        
#         if category_scores:
#             best_category = max(category_scores.items(), key=lambda x: x[1]["score"])
#             return {
#                 "category": best_category[0],
#                 "confidence": min(best_category[1]["score"] / 5, 1.0),
#                 "reasoning": f"Matched keywords: {best_category[1]['matched_keywords']}"
#             }
        
#         return {"category": "unknown", "confidence": 0.2, "reasoning": "No pattern matches found"}
    
#     def _combine_analyses(self, llm_analysis: Dict, pattern_match: Dict, similar_issues: List[Dict]) -> Dict:
#         """Combine different analysis results"""
#         # Weight the different analysis methods
#         llm_weight = 0.5
#         pattern_weight = 0.3
#         similarity_weight = 0.2
        
#         # If LLM analysis has high confidence, prefer it
#         if llm_analysis["confidence"] > 0.7:
#             return llm_analysis
        
#         # Otherwise, combine scores
#         if pattern_match["confidence"] > llm_analysis["confidence"]:
#             return pattern_match
        
#         return llm_analysis
    
#     def _store_root_cause_knowledge(self, text: str, root_cause: Dict):
#         """Store new root cause knowledge"""
#         if root_cause["confidence"] > 0.6:
#             self.shared_memory.kb_collection.upsert(
#                 documents=[text],
#                 metadatas=[{
#                     "type": "root_cause",
#                     "category": root_cause["category"],
#                     "confidence": root_cause["confidence"],
#                     "reasoning": root_cause["reasoning"]
#                 }],
#                 ids=[f"rootcause_{hash(text)}"]
#             )
"""
Enhanced Root Cause Identification Agent with Better Fallbacks
"""

from agents.base_agent import BaseAgent
from transformers import pipeline
import spacy
import os
from google import genai
from typing import Dict, Any, List
import re
from datetime import datetime
import json
import time

class RootCauseAgent(BaseAgent):
    """Enhanced agent for identifying root causes in IT tickets"""

    def __init__(self, shared_memory):
        super().__init__("RootCauseAgent", shared_memory)
        self.gemini_client = self._initialize_gemini()
        self.nlp = self._load_spacy_model()
        self.ner_pipeline = pipeline("ner", model="dbmdz/bert-large-cased-finetuned-conll03-english")
        self._load_enhanced_root_cause_kb()

    def _initialize_gemini(self):
        """Initialize Gemini with proper error handling"""
        try:
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                return genai.Client(api_key=api_key)
            else:
                self.logger.warning("GEMINI_API_KEY not found, using fallback methods only")
                return None
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini: {e}")
            return None

    def _load_enhanced_root_cause_kb(self):
        """Enhanced knowledge base with more comprehensive keywords"""
        self.root_cause_categories = {
            "network_issue": {
                "keywords": ["network", "connectivity", "timeout", "dns", "firewall", "proxy", 
                           "internet", "connection", "ping", "latency", "bandwidth", "wifi", 
                           "ethernet", "router", "switch", "vpn", "ssl", "certificate"],
                "patterns": [r"can'?t connect", r"connection.*timeout", r"network.*down", 
                           r"internet.*not.*working", r"can'?t access.*website"],
                "confidence_boost": 0.8
            },
            "software_bug": {
                "keywords": ["error", "bug", "crash", "exception", "failure", "malfunction",
                           "freeze", "hang", "stop", "quit", "unexpected", "corrupt",
                           "broken", "not working", "issue", "problem", "freezing", "keeps"],
                "patterns": [r"software.*crash", r"application.*freeze", r"error.*message",
                           r"blue screen", r"exception.*occurred", r"keeps.*freezing"],
                "confidence_boost": 0.7
            },
            "access_request": {
                "keywords": ["access", "permission", "login", "password", "authentication", 
                           "authorization", "user", "account", "reset", "unlock", "locked",
                           "credentials", "signin", "sign in", "request"],
                "patterns": [r"can'?t.*log.*in", r"password.*reset", r"access.*denied",
                           r"need.*permission", r"account.*locked", r"request.*access"],
                "confidence_boost": 0.9
            },
            "hardware_failure": {
                "keywords": ["hardware", "disk", "memory", "cpu", "server", "device",
                           "computer", "laptop", "monitor", "keyboard", "mouse", "printer",
                           "scanner", "hard drive", "ram", "motherboard", "paper", "jam"],
                "patterns": [r"hardware.*fail", r"disk.*error", r"memory.*error",
                           r"computer.*won'?t.*start", r"printer.*not.*working", r"paper.*jam"],
                "confidence_boost": 0.8
            },
            "configuration_issue": {
                "keywords": ["config", "setting", "parameter", "environment", "deployment",
                           "setup", "installation", "configure", "install", "upgrade",
                           "update", "patch", "version", "software"],
                "patterns": [r"configuration.*error", r"setup.*problem", r"installation.*fail",
                           r"upgrade.*issue", r"settings.*wrong", r"new.*software"],
                "confidence_boost": 0.7
            },
            "user_error": {
                "keywords": ["user", "mistake", "incorrect", "wrong", "misuse", "help",
                           "how to", "tutorial", "guide", "instruction", "learn", "steps",
                           "process", "connect", "find", "credentials"],
                "patterns": [r"how.*do.*i", r"need.*help.*with", r"don'?t.*know.*how",
                           r"tutorial.*for", r"instructions.*for", r"what.*process",
                           r"how.*connect", r"find.*network"],
                "confidence_boost": 0.6
            },
            "performance_issue": {
                "keywords": ["slow", "performance", "lag", "delay", "response time",
                           "speed", "fast", "optimize", "efficiency", "bottleneck"],
                "patterns": [r"running.*slow", r"performance.*poor", r"takes.*long.*time",
                           r"response.*slow", r"lag.*issue"],
                "confidence_boost": 0.7
            },
            "integration_issue": {
                "keywords": ["integration", "api", "service", "third-party", "external",
                           "sync", "synchronization", "webhook", "endpoint", "interface",
                           "database", "management", "plugin"],
                "patterns": [r"api.*not.*working", r"integration.*fail", r"service.*down",
                           r"sync.*problem", r"third.*party.*issue", r"database.*access",
                           r"management.*software", r"install.*plugin"],
                "confidence_boost": 0.8
            }
        }

    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced root cause identification with better fallbacks"""
        ticket_id = input_data.get("ticket_id")
        ticket_text = input_data.get("text", "")
        sentiment = input_data.get("sentiment", "neutral")

        if not ticket_text:
            return {"error": "No ticket text provided"}

        try:
            # Extract entities and keywords
            entities = self._extract_entities(ticket_text)
            keywords = self._extract_keywords(ticket_text)

            # Enhanced pattern matching (primary method)
            pattern_result = self._enhanced_pattern_matching(ticket_text)
            
            # RAG lookup for similar issues
            similar_issues = self._rag_lookup(ticket_text)
            
            # Try LLM analysis with better error handling
            llm_result = self._safe_llm_analysis(ticket_text, sentiment, entities)

            # Intelligent combination of results
            final_result = self._intelligent_combine_analyses(
                pattern_result, llm_result, similar_issues, keywords
            )

            # Store successful analysis
            if final_result["confidence"] > 0.5:
                self._store_root_cause_knowledge(ticket_text, final_result)

            result = {
                "root_cause": final_result["category"],
                "confidence": final_result["confidence"],
                "reasoning": final_result["reasoning"],
                "entities": entities,
                "keywords": keywords,
                "similar_issues": similar_issues[:3],  # Limit for response size
                "analysis_methods_used": final_result.get("methods_used", []),
                "processed_at": str(datetime.now())
            }

            self.log_activity("Root Cause Analysis Complete", {
                "ticket_id": ticket_id,
                "root_cause": final_result["category"],
                "confidence": final_result["confidence"],
                "methods": final_result.get("methods_used", [])
            })

            self.store_result(ticket_id, result)
            return result

        except Exception as e:
            self.logger.error(f"Root cause analysis failed: {e}")
            # Even in error, try to provide something useful
            fallback = self._emergency_fallback(ticket_text)
            return {
                "error": str(e),
                "root_cause": fallback["category"],
                "confidence": fallback["confidence"],
                "reasoning": f"Emergency fallback used due to error: {str(e)}"
            }

    def _enhanced_pattern_matching(self, text: str) -> Dict:
        """Enhanced pattern matching with better scoring"""
        text_lower = text.lower()
        category_scores = {}

        for category, config in self.root_cause_categories.items():
            score = 0
            matched_items = []
            
            # Keyword matching
            for keyword in config["keywords"]:
                if keyword in text_lower:
                    score += 1
                    matched_items.append(f"keyword: {keyword}")
            
            # Pattern matching
            for pattern in config["patterns"]:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    score += 2  # Patterns are more specific, worth more
                    matched_items.append(f"pattern: {pattern}")
            
            if score > 0:
                # Apply confidence boost
                base_confidence = min(score / 8, 1.0)  # Normalize to max 8 points
                boosted_confidence = min(base_confidence * config["confidence_boost"], 1.0)
                
                category_scores[category] = {
                    "score": score,
                    "confidence": boosted_confidence,
                    "matched_items": matched_items
                }

        if category_scores:
            best_category = max(category_scores.items(), key=lambda x: x[1]["confidence"])
            return {
                "category": best_category[0],
                "confidence": best_category[1]["confidence"],
                "reasoning": f"Pattern analysis - matched: {', '.join(best_category[1]['matched_items'][:3])}",
                "methods_used": ["enhanced_pattern_matching"]
            }
        
        return {
            "category": "configuration_issue",  # More likely default than "unknown"
            "confidence": 0.4,
            "reasoning": "No specific patterns matched - defaulting to configuration issue",
            "methods_used": ["default_fallback"]
        }

    def _safe_llm_analysis(self, text: str, sentiment: str, entities: List[Dict]) -> Dict:
        """LLM analysis with better error handling and rate limiting"""
        if not self.gemini_client:
            return {"category": None, "confidence": 0.0, "reasoning": "LLM not available"}

        # Simple rate limiting
        time.sleep(0.5)  # Small delay between requests

        prompt = f"""
Analyze this IT support ticket and identify the root cause category.

Ticket: {text}
Customer Sentiment: {sentiment}

Choose ONE category from: network_issue, software_bug, access_request, hardware_failure, configuration_issue, user_error, performance_issue, integration_issue

Return only valid JSON:
{{
    "category": "category_name",
    "confidence": 0.8,
    "reasoning": "brief explanation"
}}
"""

        try:
            resp = self.gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config={"temperature": 0.1, "max_output_tokens": 200}
            )
            
            if resp.text and resp.text.strip():
                # Clean the response
                cleaned_text = resp.text.strip()
                if cleaned_text.startswith('```json'):
                    cleaned_text = cleaned_text[7:-3].strip()
                elif cleaned_text.startswith('```'):
                    cleaned_text = cleaned_text[3:-3].strip()
                
                result = json.loads(cleaned_text)
                result["methods_used"] = ["llm_analysis"]
                return result
            else:
                self.logger.warning("Empty response from Gemini API")
                return {"category": None, "confidence": 0.0, "reasoning": "Empty LLM response"}

        except json.JSONDecodeError as e:
            self.logger.error(f"JSON parsing failed: {e} - Response: {resp.text[:200] if 'resp' in locals() else 'No response'}")
            return {"category": None, "confidence": 0.0, "reasoning": f"JSON parsing error: {e}"}
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                self.logger.warning("API rate limit exceeded, using fallback")
                return {"category": None, "confidence": 0.0, "reasoning": "API rate limit exceeded"}
            else:
                self.logger.error(f"LLM analysis failed: {e}")
                return {"category": None, "confidence": 0.0, "reasoning": f"LLM error: {e}"}

    def _intelligent_combine_analyses(self, pattern_result: Dict, llm_result: Dict, 
                                    similar_issues: List[Dict], keywords: List[str]) -> Dict:
        """Intelligently combine different analysis results"""
        
        # If LLM worked and has high confidence, prefer it
        if llm_result.get("category") and llm_result.get("confidence", 0) > 0.7:
            return llm_result
        
        # If pattern matching has reasonable confidence, use it
        if pattern_result.get("confidence", 0) > 0.6:
            return pattern_result
        
        # If LLM worked but has lower confidence, combine with pattern matching
        if llm_result.get("category") and pattern_result.get("category") == llm_result.get("category"):
            # Both methods agree, increase confidence
            combined_confidence = min(
                (pattern_result.get("confidence", 0) + llm_result.get("confidence", 0)) / 1.5,
                1.0
            )
            return {
                "category": pattern_result["category"],
                "confidence": combined_confidence,
                "reasoning": f"Both pattern matching and LLM analysis agree: {pattern_result['category']}",
                "methods_used": ["enhanced_pattern_matching", "llm_analysis"]
            }
        
        # Use the result with higher confidence
        if pattern_result.get("confidence", 0) >= llm_result.get("confidence", 0):
            return pattern_result
        else:
            return llm_result if llm_result.get("category") else pattern_result

    def _emergency_fallback(self, text: str) -> Dict:
        """Emergency fallback for critical errors"""
        text_lower = text.lower()
        
        # Simple keyword-based emergency classification
        if any(word in text_lower for word in ["password", "login", "access", "permission", "request"]):
            return {"category": "access_request", "confidence": 0.5}
        elif any(word in text_lower for word in ["network", "connection", "internet", "timeout"]):
            return {"category": "network_issue", "confidence": 0.5}
        elif any(word in text_lower for word in ["slow", "performance", "lag"]):
            return {"category": "performance_issue", "confidence": 0.5}
        elif any(word in text_lower for word in ["error", "crash", "bug", "broken", "freeze", "freezing"]):
            return {"category": "software_bug", "confidence": 0.5}
        elif any(word in text_lower for word in ["printer", "paper", "jam", "hardware"]):
            return {"category": "hardware_failure", "confidence": 0.5}
        elif any(word in text_lower for word in ["how", "help", "tutorial", "guide", "steps"]):
            return {"category": "user_error", "confidence": 0.5}
        else:
            return {"category": "configuration_issue", "confidence": 0.4}

    def _extract_entities(self, text: str) -> List[Dict]:
        """Extract named entities from text"""
        entities = []
        if self.nlp:
            doc = self.nlp(text)
            for ent in doc.ents:
                entities.append({
                    "text": ent.text,
                    "label": ent.label_,
                    "start": ent.start_char,
                    "end": ent.end_char
                })
        else:
            try:
                ner_results = self.ner_pipeline(text)
                for result in ner_results:
                    entities.append({
                        "text": result["word"],
                        "label": result["entity"],
                        "confidence": result["score"]
                    })
            except Exception as e:
                self.logger.warning(f"NER extraction failed: {e}")
        return entities

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords relevant to IT issues"""
        tech_keywords = []
        text_lower = text.lower()
        
        for category, config in self.root_cause_categories.items():
            for keyword in config["keywords"]:
                if keyword in text_lower:
                    tech_keywords.append(keyword)
        
        return list(set(tech_keywords))

    def _rag_lookup(self, text: str) -> List[Dict]:
        """RAG lookup with better error handling"""
        try:
            similar_results = self.shared_memory.similarity_search(
                text,
                collection_name="knowledge_base",
                n_results=5
            )
            
            similar_issues = []
            if similar_results and 'documents' in similar_results:
                for i, doc in enumerate(similar_results['documents'][0]):
                    metadata = similar_results['metadatas'][0][i] if 'metadatas' in similar_results else {}
                    distance = similar_results.get('distances', [[1.0]])[0][i] if 'distances' in similar_results else 1.0
                    
                    similar_issues.append({
                        "text": doc[:200],  # Limit text length
                        "metadata": metadata,
                        "similarity": 1.0 - distance  # Convert distance to similarity
                    })
            
            return similar_issues
        except Exception as e:
            self.logger.warning(f"RAG lookup failed: {e}")
            return []

    def _store_root_cause_knowledge(self, text: str, root_cause: Dict):
        """Store new root cause knowledge with better error handling"""
        try:
            if root_cause["confidence"] > 0.5:
                self.shared_memory.kb_collection.upsert(
                    documents=[text],
                    metadatas=[{
                        "type": "root_cause",
                        "category": root_cause["category"],
                        "confidence": root_cause["confidence"],
                        "reasoning": root_cause["reasoning"]
                    }],
                    ids=[f"rootcause_{hash(text)}"]
                )
        except Exception as e:
            self.logger.warning(f"Failed to store knowledge: {e}")

    def _load_spacy_model(self):
        """Load spaCy model with fallback"""
        try:
            return spacy.load("en_core_web_sm")
        except OSError:
            self.logger.warning("spaCy model not found, using basic NER")
            return None