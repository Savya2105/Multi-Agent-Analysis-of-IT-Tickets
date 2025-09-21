#!/usr/bin/env python3
"""
Enhanced setup script for IT Ticket Sentiment Analysis System
"""
import subprocess
import sys
import os

def install_requirements():
    """Install required packages with error handling"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"])
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    except subprocess.CalledProcessError as e:
        print(f"Installation failed: {e}")
        print("Try running with: pip install --no-build-isolation")
        sys.exit(1)
    
def download_models():
    """Download required NLP models with error handling"""
    try:
        # Download spaCy model with fallback
        try:
            subprocess.check_call([sys.executable, "-m", "spacy", "download", "en_core_web_sm"])
        except subprocess.CalledProcessError:
            print("Direct spaCy download failed, using pip method...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", 
                "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.0/en_core_web_sm-3.7.0-py3-none-any.whl"
            ])
        
        # Pre-download HuggingFace models
        from transformers import pipeline
        print("Downloading sentiment analysis model...")
        pipeline("sentiment-analysis", model="siebert/sentiment-roberta-large-english")
        
    except Exception as e:
        print(f"Model download failed: {e}")
        print("You may need to download models manually later")
        
def create_directories():
    """Create necessary directories"""
    directories = [
        "data/tickets",
        "data/knowledge_base", 
        "models/saved",
        "reports/generated",
        "logs",
        "db"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        
if __name__ == "__main__":
    print("Setting up IT Ticket Sentiment Analysis System...")
    install_requirements()
    download_models()
    create_directories()
    print("Setup complete!")
