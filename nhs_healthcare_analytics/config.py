"""
NHS Healthcare Analytics Configuration

This module defines the configuration for the NHS GP appointment analysis pipeline,
including NHS targets, data quality thresholds, and reporting preferences.
"""

from oops_its_a_pipeline import PipelineConfig


class NHSGPAnalysisConfig(PipelineConfig):
    """
    Configuration for NHS GP appointment analysis pipeline.

    This configuration class defines all parameters needed for processing
    NHS GP appointment data according to NHS England standards and targets.
    """

    # Data source configuration
    input_file_path: str = "data/gp_appointments.csv"
    output_dir: str = "data/outputs/"

    # Analysis parameters
    analysis_start_date: str = "2024-01-01"
    analysis_end_date: str = "2024-12-31"

    # NHS performance targets
    target_waiting_time_days: int = 14  # NHS target: 2 weeks for routine appointments
    target_dna_rate: float = 0.05  # Target: <5% did not attend rate
    target_completion_rate: float = 0.85  # Target: >85% completion rate

    # Data quality thresholds
    min_appointment_duration: int = 5  # Minimum realistic appointment duration (minutes)
    max_appointment_duration: int = 120  # Maximum realistic appointment duration (minutes)
    min_waiting_time_days: int = 0  # Minimum waiting time (same-day appointments)
    max_waiting_time_days: int = 365  # Maximum reasonable waiting time

    # Reporting configuration
    include_practice_breakdown: bool = True
    include_age_group_analysis: bool = True
    include_specialty_analysis: bool = True
    generate_executive_summary: bool = True

    # Output file naming - using static filenames for example
    clean_data_filename: str = "clean_gp_appointments.csv"
    metrics_filename: str = "performance_metrics.json"
    practice_analysis_filename: str = "practice_analysis.csv"
    executive_summary_filename: str = "executive_summary.txt"

    # NHS practice configuration
    expected_practice_count: int = 10  # Expected number of practices in analysis
    performance_threshold_percentile: float = 0.25  # Bottom quartile support
