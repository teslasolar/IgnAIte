"""
FemtoLLM - Lightweight 16-dimensional embedding processor
Provides fast text processing with minimal compute requirements
"""

import time
from java.lang import Math


class FemtoLLM:
    """
    Femto-scale Language Model with 16-dimensional embeddings
    Optimized for SCADA environments with minimal compute
    """

    def __init__(self, hidden_dim=16):
        """
        Initialize FemtoLLM

        Args:
            hidden_dim: Hidden dimension size (default: 16)
        """
        self.h = hidden_dim
        self.vocab = {}
        self.embeddings = {}
        self._init_vocab()

    def _init_vocab(self):
        """Initialize basic vocabulary with simple embeddings"""
        # Common SCADA/industrial terms
        base_words = [
            "start", "stop", "run", "idle", "error", "warning", "ok", "fail",
            "high", "low", "temp", "pressure", "flow", "level", "speed", "power",
            "alarm", "normal", "manual", "auto", "on", "off", "open", "close",
            "sensor", "actuator", "valve", "pump", "motor", "tank", "process", "system"
        ]

        # Generate simple 16d embeddings using hash-based approach
        for i, word in enumerate(base_words):
            self.vocab[word] = i
            # Create deterministic embedding from word hash
            embedding = []
            hash_val = hash(word)
            for j in range(self.h):
                # Use hash to generate pseudo-random but deterministic values
                val = ((hash_val * (j + 1)) % 1000) / 500.0 - 1.0
                embedding.append(val)
            self.embeddings[word] = embedding

    def _tokenize(self, text):
        """Simple whitespace tokenization"""
        return text.lower().split()

    def _embed_word(self, word):
        """Get or generate embedding for word"""
        if word in self.embeddings:
            return self.embeddings[word]

        # Generate new embedding on-the-fly
        embedding = []
        hash_val = hash(word)
        for j in range(self.h):
            val = ((hash_val * (j + 1)) % 1000) / 500.0 - 1.0
            embedding.append(val)

        self.embeddings[word] = embedding
        return embedding

    def _average_embeddings(self, embeddings):
        """Average multiple embeddings"""
        if not embeddings:
            return [0.0] * self.h

        result = [0.0] * self.h
        for emb in embeddings:
            for i in range(self.h):
                result[i] += emb[i]

        for i in range(self.h):
            result[i] /= len(embeddings)

        return result

    def encode(self, text):
        """
        Encode text to 16d embedding

        Args:
            text: Input text

        Returns:
            16-dimensional embedding vector
        """
        tokens = self._tokenize(text)
        embeddings = [self._embed_word(token) for token in tokens]
        return self._average_embeddings(embeddings)

    def similarity(self, text1, text2):
        """
        Calculate cosine similarity between two texts

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score (0-1)
        """
        emb1 = self.encode(text1)
        emb2 = self.encode(text2)

        # Cosine similarity
        dot_product = sum(a * b for a, b in zip(emb1, emb2))

        norm1 = Math.sqrt(sum(a * a for a in emb1))
        norm2 = Math.sqrt(sum(b * b for b in emb2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)

    def classify(self, text):
        """
        Simple classification based on keywords

        Args:
            text: Input text

        Returns:
            Classification result
        """
        text_lower = text.lower()

        # Simple rule-based classification
        if any(word in text_lower for word in ["error", "fail", "alarm", "fault"]):
            return {"category": "ALARM", "severity": "high", "action": "investigate"}
        elif any(word in text_lower for word in ["warning", "high", "low"]):
            return {"category": "WARNING", "severity": "medium", "action": "monitor"}
        elif any(word in text_lower for word in ["ok", "normal", "running", "good"]):
            return {"category": "NORMAL", "severity": "low", "action": "none"}
        else:
            return {"category": "INFO", "severity": "low", "action": "log"}

    def proc(self, text):
        """
        Process text asynchronously

        Args:
            text: Input text

        Returns:
            Processing future
        """
        def _run_async():
            return self._run(text)

        return system.util.invokeAsynchronous(_run_async)

    def _run(self, text):
        """
        Run synchronous processing

        Args:
            text: Input text

        Returns:
            Processed result
        """
        # Encode text
        embedding = self.encode(text)

        # Classify
        classification = self.classify(text)

        # Generate response
        result = {
            "input": text[:50],  # First 50 chars
            "embedding": embedding,
            "classification": classification,
            "timestamp": system.date.now(),
            "processed": True
        }

        # Format as simple string for tag storage
        output = "[LLM:%s] %s | %s" % (
            classification["category"],
            text[:50],
            classification["action"]
        )

        return output

    def process_batch(self, texts):
        """
        Process multiple texts

        Args:
            texts: List of texts

        Returns:
            List of results
        """
        results = []
        for text in texts:
            results.append(self._run(text))
        return results

    def get_stats(self):
        """Get model statistics"""
        return {
            "hidden_dim": self.h,
            "vocab_size": len(self.vocab),
            "embeddings_cached": len(self.embeddings),
            "model": "FemtoLLM-16d"
        }


# Global instance
_femtollm_instance = None


def get_femtollm():
    """Get or create global FemtoLLM instance"""
    global _femtollm_instance
    if _femtollm_instance is None:
        _femtollm_instance = FemtoLLM()
    return _femtollm_instance


def proc(text):
    """Convenience function for processing text"""
    return get_femtollm().proc(text)


def encode(text):
    """Convenience function for encoding text"""
    return get_femtollm().encode(text)
