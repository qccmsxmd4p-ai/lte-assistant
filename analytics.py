"""Advanced analytics module for LTE Assistant."""

import json
from datetime import datetime
from collections import Counter
from typing import Dict, List, Any


class Analytics:
    """Track and analyze user interactions with the LTE Assistant."""

    def __init__(self):
        self.queries = []
        self.feedback = {}
        self.topic_stats = Counter()
        self.session_start = datetime.now()

    def log_query(self, query: str, response_type: str, entities: dict):
        """Log a user query with metadata."""
        self.queries.append({
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "response_type": response_type,
            "entities": entities
        })

        # Update topic statistics
        if entities.get("element_specifique"):
            self.topic_stats[entities["element_specifique"]["type"]] += 1
        for key in ["architecture", "interfaces", "frequences", "techniques_acces", "concepts"]:
            if entities.get(key):
                self.topic_stats[key] += 1

    def log_feedback(self, query_index: int, is_positive: bool):
        """Log user feedback for a specific query."""
        self.feedback[query_index] = {
            "positive": is_positive,
            "timestamp": datetime.now().isoformat()
        }

    def get_query_count(self) -> int:
        """Get total number of queries."""
        return len(self.queries)

    def get_feedback_stats(self) -> Dict[str, int]:
        """Get feedback statistics."""
        positive = sum(1 for f in self.feedback.values() if f["positive"])
        negative = len(self.feedback) - positive
        return {
            "positive": positive,
            "negative": negative,
            "total": len(self.feedback),
            "satisfaction_rate": (positive / len(self.feedback) * 100) if self.feedback else 0
        }

    def get_popular_topics(self, limit: int = 5) -> List[tuple]:
        """Get most popular topics."""
        return self.topic_stats.most_common(limit)

    def get_recent_queries(self, limit: int = 10) -> List[str]:
        """Get most recent queries."""
        return [q["query"] for q in self.queries[-limit:]]

    def export_analytics(self) -> Dict[str, Any]:
        """Export all analytics data."""
        return {
            "session_duration": str(datetime.now() - self.session_start),
            "total_queries": self.get_query_count(),
            "feedback_stats": self.get_feedback_stats(),
            "popular_topics": dict(self.get_popular_topics(10)),
            "queries": self.queries,
            "feedback": self.feedback
        }
