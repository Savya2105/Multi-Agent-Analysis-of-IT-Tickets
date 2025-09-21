"""
Shared Memory System using ChromaDB and SQLite
"""
import chromadb
import sqlite3
import json
import pandas as pd
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

class SharedMemory:
    """Shared memory system for agent communication"""
    
    def __init__(self, db_path: str = "db/shared_memory.db"):
        self.db_path = db_path
        self.chroma_client = chromadb.PersistentClient(path="db/chroma_data")
        self.init_database()
        self.init_vector_store()
        
    def init_database(self):
        """Initialize SQLite database for structured data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tickets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                text TEXT,
                resolution TEXT,
                timestamp DATETIME,
                status TEXT
            )
        ''')
        
        # Agent results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS agent_results (
                id TEXT PRIMARY KEY,
                agent_name TEXT,
                ticket_id TEXT,
                result TEXT,
                timestamp DATETIME,
                FOREIGN KEY (ticket_id) REFERENCES tickets (ticket_id)
            )
        ''')
        
        # Knowledge base table for root causes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id TEXT PRIMARY KEY,
                pattern TEXT,
                root_cause TEXT,
                confidence REAL,
                created_at DATETIME
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def init_vector_store(self):
        """Initialize ChromaDB collections"""
        try:
            self.ticket_collection = self.chroma_client.get_collection("tickets")
        except:
            self.ticket_collection = self.chroma_client.create_collection(
                name="tickets",
                metadata={"hnsw:space": "cosine"}
            )
            
        try:
            self.kb_collection = self.chroma_client.get_collection("knowledge_base")
        except:
            self.kb_collection = self.chroma_client.create_collection(
                name="knowledge_base",
                metadata={"hnsw:space": "cosine"}
            )
    
    def store_ticket(self, ticket_id: str, text: str, resolution: str = ""):
        """Store ticket in database and vector store"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO tickets 
            (ticket_id, text, resolution, timestamp, status) 
            VALUES (?, ?, ?, ?, ?)
        ''', (ticket_id, text, resolution, datetime.now(), "active"))
        
        conn.commit()
        conn.close()
        
        # Store in vector database
        self.ticket_collection.upsert(
            documents=[text],
            metadatas=[{"ticket_id": ticket_id, "type": "ticket"}],
            ids=[ticket_id]
        )
    
    def store_result(self, agent_name: str, ticket_id: str, result: Dict[str, Any]):
        """Store agent result"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        result_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO agent_results 
            (id, agent_name, ticket_id, result, timestamp) 
            VALUES (?, ?, ?, ?, ?)
        ''', (result_id, agent_name, ticket_id, json.dumps(result), datetime.now()))
        
        conn.commit()
        conn.close()
    
    def get_ticket_results(self, ticket_id: str) -> Dict[str, Any]:
        """Get all agent results for a ticket"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT agent_name, result FROM agent_results 
            WHERE ticket_id = ?
        ''', (ticket_id,))
        
        results = {}
        for row in cursor.fetchall():
            agent_name, result_json = row
            results[agent_name] = json.loads(result_json)
            
        conn.close()
        return results
    
    def similarity_search(self, query: str, collection_name: str = "knowledge_base", n_results: int = 5) -> List[Dict]:
        """Perform similarity search in vector store"""
        collection = self.kb_collection if collection_name == "knowledge_base" else self.ticket_collection
        
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        return results
