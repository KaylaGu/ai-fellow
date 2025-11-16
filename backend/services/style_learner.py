"""
Style learning service - learns user's writing patterns
"""
import chromadb
from chromadb.config import Settings
import os
from typing import List, Dict, Optional
from sentence_transformers import SentenceTransformer
import numpy as np
from collections import Counter
import re
from dotenv import load_dotenv

load_dotenv()


class StyleLearner:
    """Learns and analyzes user's writing style"""
    
    def __init__(self):
        self.chroma_client = None
        self.collection = None
        self.embedding_model = None
        self._ready = False
        self.chroma_path = os.getenv("CHROMA_DB_PATH", "./chroma_db")
        self.embedding_model_name = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    async def initialize(self):
        """Initialize ChromaDB and embedding model"""
        try:
            # Initialize ChromaDB
            self.chroma_client = chromadb.PersistentClient(
                path=self.chroma_path,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.chroma_client.get_or_create_collection(
                name="writing_samples",
                metadata={"hnsw:space": "cosine"}
            )
            
            # Initialize embedding model
            self.embedding_model = SentenceTransformer(self.embedding_model_name)
            
            self._ready = True
            print("Style learner initialized successfully")
        except Exception as e:
            print(f"Error initializing style learner: {e}")
            self._ready = False
    
    def is_ready(self) -> bool:
        """Check if service is ready"""
        return self._ready
    
    async def add_writing_sample(self, text: str, user_id: Optional[int] = None, metadata: Optional[Dict] = None):
        """
        Add a writing sample to learn from
        
        Args:
            text: Writing sample text
            user_id: Optional user ID
            metadata: Optional metadata
        """
        if not self._ready:
            await self.initialize()
        
        try:
            # Generate embedding
            embedding = self.embedding_model.encode(text).tolist()
            
            # Prepare metadata
            sample_metadata = metadata or {}
            if user_id:
                sample_metadata["user_id"] = str(user_id)
            
            # Add to collection
            self.collection.add(
                embeddings=[embedding],
                documents=[text],
                metadatas=[sample_metadata],
                ids=[f"sample_{len(self.collection.get()['ids'])}"]
            )
        except Exception as e:
            print(f"Error adding writing sample: {e}")
    
    async def analyze_style(self, user_id: Optional[int] = None, sample_size: int = 50) -> Dict:
        """
        Analyze user's writing style patterns
        
        Args:
            user_id: Optional user ID to filter samples
            sample_size: Number of samples to analyze
            
        Returns:
            Dictionary with style patterns
        """
        if not self._ready:
            await self.initialize()
        
        try:
            # Get writing samples
            if user_id:
                results = self.collection.get(
                    where={"user_id": str(user_id)},
                    limit=sample_size
                )
            else:
                results = self.collection.get(limit=sample_size)
            
            if not results["documents"]:
                return {
                    "vocabulary": {},
                    "sentence_length": 0,
                    "tone": "neutral",
                    "common_phrases": [],
                    "punctuation_style": {}
                }
            
            texts = results["documents"]
            
            # Analyze vocabulary
            all_words = []
            for text in texts:
                words = re.findall(r'\b\w+\b', text.lower())
                all_words.extend(words)
            
            word_freq = Counter(all_words)
            top_words = dict(word_freq.most_common(20))
            
            # Analyze sentence structure
            sentences = []
            for text in texts:
                sentences.extend(re.split(r'[.!?]+', text))
            
            avg_sentence_length = np.mean([len(s.split()) for s in sentences if s.strip()])
            
            # Analyze punctuation
            punctuation_usage = {
                "exclamation": sum(1 for t in texts if "!" in t) / len(texts) if texts else 0,
                "question": sum(1 for t in texts if "?" in t) / len(texts) if texts else 0,
                "ellipsis": sum(1 for t in texts if "..." in t) / len(texts) if texts else 0,
            }
            
            # Detect tone (simple heuristic)
            tone_indicators = {
                "formal": ["therefore", "furthermore", "consequently", "however"],
                "casual": ["yeah", "okay", "sure", "gonna", "wanna"],
                "technical": ["diagnosis", "treatment", "patient", "clinical", "symptom"]
            }
            
            tone_scores = {}
            for tone, indicators in tone_indicators.items():
                score = sum(1 for word in all_words if word in indicators)
                tone_scores[tone] = score
            
            detected_tone = max(tone_scores.items(), key=lambda x: x[1])[0] if tone_scores else "neutral"
            
            # Find common phrases (bigrams)
            bigrams = []
            for text in texts:
                words = text.lower().split()
                bigrams.extend([f"{words[i]} {words[i+1]}" for i in range(len(words)-1)])
            
            common_phrases = [phrase for phrase, count in Counter(bigrams).most_common(10)]
            
            return {
                "vocabulary": top_words,
                "sentence_length": float(avg_sentence_length),
                "tone": detected_tone,
                "common_phrases": common_phrases,
                "punctuation_style": punctuation_usage,
                "sample_count": len(texts)
            }
        except Exception as e:
            print(f"Error analyzing style: {e}")
            return {
                "vocabulary": {},
                "sentence_length": 0,
                "tone": "neutral",
                "common_phrases": [],
                "punctuation_style": {},
                "sample_count": 0
            }
    
    async def generate_style_guidance(self, user_id: Optional[int] = None) -> str:
        """
        Generate style guidance for AI based on learned patterns
        
        Args:
            user_id: Optional user ID
            
        Returns:
            Style guidance string
        """
        style_analysis = await self.analyze_style(user_id)
        
        guidance_parts = []
        
        if style_analysis["tone"] != "neutral":
            guidance_parts.append(f"Tone: {style_analysis['tone']}")
        
        if style_analysis["sentence_length"] > 0:
            guidance_parts.append(f"Average sentence length: {style_analysis['sentence_length']:.1f} words")
        
        if style_analysis["common_phrases"]:
            guidance_parts.append(f"Common phrases: {', '.join(style_analysis['common_phrases'][:5])}")
        
        if style_analysis.get("punctuation_style", {}).get("exclamation", 0) > 0.1:
            guidance_parts.append("Tends to use exclamation marks")
        
        return "\n".join(guidance_parts) if guidance_parts else "No specific style patterns detected yet."
    
    async def cleanup(self):
        """Cleanup resources"""
        # ChromaDB handles cleanup automatically
        pass

