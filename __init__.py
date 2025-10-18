"""
AXA I Supervisor Package
AI Decision Validation and Monitoring System
"""

from .axa_supervisor import AXAISupervisor, DecisionStatus, BiasType, ValidationResult, BiasDetectionResult, LegalityResult, DecisionRecord

__version__ = "1.0.0"
__author__ = "AXA I Supervisor Team"
__description__ = "AI Decision Validation and Monitoring System"

__all__ = [
    "AXAISupervisor",
    "DecisionStatus", 
    "BiasType",
    "ValidationResult",
    "BiasDetectionResult", 
    "LegalityResult",
    "DecisionRecord"
]
