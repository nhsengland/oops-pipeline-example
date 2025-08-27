"""
NHS Healthcare Analytics Package

A comprehensive healthcare data processing pipeline built with the oops-its-a-pipeline
framework, demonstrating NHS GP appointment analysis and performance monitoring.
"""

__version__ = "0.1.0"
__author__ = "NHS England Data Team"

# Make key classes available at package level
from nhs_healthcare_analytics.config import NHSGPAnalysisConfig
from nhs_healthcare_analytics.data_processing import (
    DataLoadingStage,
    DataCleaningStage,
)
from nhs_healthcare_analytics.analytics import (
    MetricsCalculationStage,
    PracticeAnalysisStage,
)
from nhs_healthcare_analytics.reporting import (
    SummaryGenerationStage,
    ResultsOutputStage,
)

__all__ = [
    "NHSGPAnalysisConfig",
    "DataLoadingStage",
    "DataCleaningStage",
    "MetricsCalculationStage",
    "PracticeAnalysisStage",
    "SummaryGenerationStage",
    "ResultsOutputStage",
]
