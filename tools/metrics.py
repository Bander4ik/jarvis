"""
Jarvis AI Agent - Tool Usage Metrics
===================================
Tracks execution statistics for tools.
"""

from dataclasses import dataclass
from typing import Dict
import time

@dataclass
class ToolMetric:
    calls: int = 0
    errors: int = 0
    total_time: float = 0.0
    avg_time: float = 0.0

class MetricsCollector:
    def __init__(self):
        self.metrics: Dict[str, ToolMetric] = {}
    
    def record_call(self, tool_name: str, duration: float, success: bool):
        if tool_name not in self.metrics:
            self.metrics[tool_name] = ToolMetric()
        
        m = self.metrics[tool_name]
        m.calls += 1
        m.total_time += duration
        m.avg_time = m.total_time / m.calls
        
        if not success:
            m.errors += 1
    
    def get_stats(self) -> dict:
        return {
            name: {
                "calls": m.calls,
                "errors": m.errors,
                "success_rate": (m.calls - m.errors) / m.calls if m.calls > 0 else 0,
                "avg_time_ms": m.avg_time * 1000
            }
            for name, m in self.metrics.items()
        }

# Global metrics collector
metrics = MetricsCollector()
