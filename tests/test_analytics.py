"""
Tests for NHS Healthcare Analytics Module

This module tests performance metrics calculation and practice analysis
to ensure NHS KPIs are accurately computed.
"""

import os

# Add parent directories to path for imports
import sys

import pandas as pd

from nhs_healthcare_analytics.analytics import (
    analyze_practice_performance,
    calculate_performance_metrics,
)
from nhs_healthcare_analytics.config import NHSGPAnalysisConfig


class TestAnalytics:
    """Test suite for NHS analytics functions."""

    def setup_method(self, tmp_path):
        """Set up test fixtures."""
        self.config = NHSGPAnalysisConfig(output_dir=str(tmp_path))

        # Create sample test data
        self.test_data = pd.DataFrame(
            {
                "appointment_id": [f"APT{i:03d}" for i in range(1, 11)],
                "patient_id": [f"PAT{i:03d}" for i in range(1, 11)],
                "gp_practice_code": ["M85011"] * 5 + ["M85012"] * 5,
                "appointment_date": ["2024-06-01"] * 10,
                "appointment_type": ["Routine"] * 8 + ["Urgent"] * 2,
                "appointment_duration": [15, 20, 25, 30, 15, 20, 25, 30, 45, 60],
                "patient_age_group": ["18-64"] * 6 + ["65+"] * 2 + ["0-17"] * 2,
                "specialty": ["General Practice"] * 10,
                "outcome": ["Completed"] * 8 + ["Did_Not_Attend"] * 2,
                "waiting_time_days": [5, 10, 15, 20, 8, 12, 18, 25, 7, 14],
            }
        )

    def test_calculate_performance_metrics(self):
        """Test performance metrics calculation."""
        metrics = calculate_performance_metrics(self.test_data, self.config)

        # Check that all required metrics are present
        required_metrics = [
            "total_appointments",
            "completion_rate",
            "dna_rate",
            "dna_count",
            "waiting_time_compliance",
            "average_waiting_time",
            "median_waiting_time",
            "total_consultation_hours",
            "average_appointment_duration",
            "age_group_breakdown",
            "appointment_type_breakdown",
            "targets",
            "performance_indicators",
        ]
        for metric in required_metrics:
            assert metric in metrics

        # Check calculated values
        assert metrics["total_appointments"] == 10
        assert metrics["completion_rate"] == 0.8  # 8/10
        assert metrics["dna_rate"] == 0.2  # 2/10
        assert metrics["dna_count"] == 2

        # Check waiting time compliance (target is 14 days)
        within_target = len(self.test_data[self.test_data["waiting_time_days"] <= 14])
        expected_compliance = within_target / 10
        assert metrics["waiting_time_compliance"] == expected_compliance

        # Check that performance indicators are boolean
        assert isinstance(metrics["performance_indicators"]["completion_rate_meets_target"], bool)
        assert isinstance(metrics["performance_indicators"]["dna_rate_meets_target"], bool)
        assert isinstance(metrics["performance_indicators"]["waiting_time_meets_target"], bool)

    def test_analyze_practice_performance(self):
        """Test practice-level performance analysis."""
        practice_df = analyze_practice_performance(self.test_data, self.config)

        # Check structure
        assert isinstance(practice_df, pd.DataFrame)
        assert len(practice_df) == 2  # Two practices in test data

        # Check required columns
        required_columns = [
            "practice_code",
            "total_appointments",
            "completion_rate",
            "dna_rate",
            "waiting_time_compliance",
            "average_waiting_time",
            "average_duration",
            "needs_support",
        ]
        for col in required_columns:
            assert col in practice_df.columns

        # Check that practices are correctly analyzed
        practice_m85011 = practice_df[practice_df["practice_code"] == "M85011"].iloc[0]
        practice_m85012 = practice_df[practice_df["practice_code"] == "M85012"].iloc[0]

        assert practice_m85011["total_appointments"] == 5
        assert practice_m85012["total_appointments"] == 5

        # Check that completion rates are correctly calculated
        assert practice_m85011["completion_rate"] == 1.0  # 5/5 completed
        assert practice_m85012["completion_rate"] == 0.6  # 3/5 completed

        # Check that needs_support flag is boolean-like (pandas may return numpy bool)
        assert practice_m85011["needs_support"] in [True, False]
        assert practice_m85012["needs_support"] in [True, False]

    def test_metrics_with_empty_data(self):
        """Test metrics calculation with empty dataset."""
        empty_data = pd.DataFrame(columns=self.test_data.columns)
        metrics = calculate_performance_metrics(empty_data, self.config)

        assert metrics["total_appointments"] == 0
        assert metrics["completion_rate"] == 0
        assert metrics["dna_rate"] == 0
        assert metrics["dna_count"] == 0

    def test_practice_analysis_with_single_practice(self):
        """Test practice analysis with single practice."""
        single_practice_data = self.test_data[self.test_data["gp_practice_code"] == "M85011"]
        practice_df = analyze_practice_performance(single_practice_data, self.config)

        assert len(practice_df) == 1
        assert practice_df.iloc[0]["practice_code"] == "M85011"

    def test_nhs_target_compliance(self):
        """Test NHS target compliance calculations."""
        metrics = calculate_performance_metrics(self.test_data, self.config)

        # Check that targets are properly referenced
        assert metrics["targets"]["dna_rate_target"] == self.config.target_dna_rate
        assert (
            metrics["targets"]["waiting_time_target_days"] == self.config.target_waiting_time_days
        )

        # Check performance against targets
        dna_meets_target = metrics["dna_rate"] <= self.config.target_dna_rate
        assert metrics["performance_indicators"]["dna_rate_meets_target"] == dna_meets_target

    def test_data_type_consistency(self):
        """Test that all metrics have consistent data types."""
        metrics = calculate_performance_metrics(self.test_data, self.config)

        # Check that rates are floats between 0 and 1
        assert 0 <= metrics["completion_rate"] <= 1
        assert 0 <= metrics["dna_rate"] <= 1
        assert 0 <= metrics["waiting_time_compliance"] <= 1

        # Check that counts are integers
        assert isinstance(metrics["total_appointments"], int)
        assert isinstance(metrics["dna_count"], int)

        # Check that breakdowns are dictionaries
        assert isinstance(metrics["age_group_breakdown"], dict)
        assert isinstance(metrics["appointment_type_breakdown"], dict)

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil

        if os.path.exists(self.config.output_dir):
            shutil.rmtree(self.config.output_dir)
