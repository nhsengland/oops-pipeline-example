"""
Tests for NHS Healthcare Reporting Module

This module tests executive summary generation and report formatting
to ensure NHS management reports meet quality standards.
"""

import os

# Add parent directories to path for imports
import sys

import pandas as pd



from nhs_healthcare_analytics.config import NHSGPAnalysisConfig
from nhs_healthcare_analytics.reporting import (
    generate_executive_summary,
    save_executive_summary,
    save_results,
)


class TestReporting:
    """Test suite for NHS reporting functions."""

    def setup_method(self, tmp_path):
        """Set up test fixtures."""
        self.config = NHSGPAnalysisConfig(output_dir=str(tmp_path))

        # Create sample metrics data
        self.sample_metrics = {
            "total_appointments": 1000,
            "completion_rate": 0.85,
            "dna_rate": 0.05,
            "dna_count": 50,
            "waiting_time_compliance": 0.75,
            "average_waiting_time": 12.5,
            "median_waiting_time": 8.0,
            "total_consultation_hours": 250.0,
            "average_appointment_duration": 15.0,
            "age_group_breakdown": {"18-64": 600, "65+": 300, "0-17": 100},
            "appointment_type_breakdown": {"Routine": 700, "Urgent": 200, "Emergency": 100},
        }

        # Create sample practice analysis data
        self.sample_practice_analysis = pd.DataFrame(
            {
                "practice_code": ["M85011", "M85012", "M85013"],
                "total_appointments": [300, 350, 350],
                "completion_rate": [0.90, 0.85, 0.80],
                "dna_rate": [0.03, 0.05, 0.08],
                "waiting_time_compliance": [0.80, 0.75, 0.70],
                "average_waiting_time": [10.0, 12.0, 15.0],
                "average_duration": [15.0, 18.0, 20.0],
                "needs_support": [False, False, True],
            }
        )

    def test_generate_executive_summary(self):
        """Test executive summary generation."""
        summary = generate_executive_summary(
            self.sample_metrics, self.sample_practice_analysis, self.config
        )

        # Check that summary is a string
        assert isinstance(summary, str)
        assert len(summary) > 0

        # Check that key metrics are included
        assert "1,000" in summary  # Total appointments
        assert "85.0%" in summary  # Completion rate
        assert "5.0%" in summary  # DNA rate
        assert "75.0%" in summary  # Waiting time compliance

        # Check that practice information is included
        assert "3" in summary  # Total practices
        assert "1" in summary  # Practices needing support
        assert "M85011" in summary  # Best practice
        assert "M85013" in summary  # Worst DNA practice

    def test_executive_summary_content_structure(self):
        """Test that executive summary has proper structure."""
        summary = generate_executive_summary(
            self.sample_metrics, self.sample_practice_analysis, self.config
        )

        # Check for required sections
        assert "NHS GP APPOINTMENT ANALYSIS - EXECUTIVE SUMMARY" in summary
        assert "KEY PERFORMANCE INDICATORS" in summary
        assert "WAITING TIMES" in summary
        assert "DNA RATE" in summary
        assert "CAPACITY UTILIZATION" in summary
        assert "APPOINTMENT BREAKDOWN" in summary
        assert "PRACTICE PERFORMANCE" in summary
        assert "RECOMMENDATIONS" in summary

        # Check for NHS compliance indicators
        assert "NHS Target" in summary
        assert "ON TARGET" in summary or "BELOW TARGET" in summary

    def test_save_executive_summary(self):
        """Test saving executive summary to file."""
        summary = "Test executive summary content"
        file_path = save_executive_summary(summary, self.config)

        # Check that file was created
        assert os.path.exists(file_path)

        # Check file content
        with open(file_path, "r") as f:
            content = f.read()
        assert content == summary

    def test_save_results_integration(self):
        """Test saving all results together."""
        # Create sample data
        clean_data = pd.DataFrame(
            {
                "appointment_id": ["APT001", "APT002"],
                "outcome": ["Completed", "Did_Not_Attend"],
            }
        )

        executive_summary = "Test summary"

        output_files = save_results(
            clean_data,
            self.sample_metrics,
            self.sample_practice_analysis,
            executive_summary,
            self.config,
        )

        # Check that all expected files are returned
        expected_files = [
            "clean_data_file",
            "metrics_file",
            "practice_analysis_file",
            "executive_summary_file",
        ]
        for file_type in expected_files:
            assert file_type in output_files
            assert os.path.exists(output_files[file_type])

    def test_summary_with_different_performance_levels(self):
        """Test summary generation with different performance scenarios."""
        # Test with poor performance
        poor_metrics = self.sample_metrics.copy()
        poor_metrics.update(
            {
                "completion_rate": 0.70,
                "dna_rate": 0.15,
                "waiting_time_compliance": 0.50,
            }
        )

        poor_practice_analysis = self.sample_practice_analysis.copy()
        poor_practice_analysis["needs_support"] = [True, True, True]

        summary = generate_executive_summary(poor_metrics, poor_practice_analysis, self.config)

        # Should indicate poor performance
        assert "BELOW TARGET" in summary or "ABOVE TARGET" in summary
        assert "URGENT" in summary

    def test_summary_with_excellent_performance(self):
        """Test summary generation with excellent performance."""
        excellent_metrics = self.sample_metrics.copy()
        excellent_metrics.update(
            {
                "completion_rate": 0.95,
                "dna_rate": 0.02,
                "waiting_time_compliance": 0.90,
            }
        )

        excellent_practice_analysis = self.sample_practice_analysis.copy()
        excellent_practice_analysis["needs_support"] = [False, False, False]

        summary = generate_executive_summary(
            excellent_metrics, excellent_practice_analysis, self.config
        )

        # Should indicate good performance
        assert "ON TARGET" in summary
        assert "EXCELLENT" in summary or "GOOD" in summary

    def test_summary_formatting_and_readability(self):
        """Test that summary is properly formatted for management."""
        summary = generate_executive_summary(
            self.sample_metrics, self.sample_practice_analysis, self.config
        )

        # Check for proper formatting
        assert "=" in summary  # Section dividers
        assert "•" in summary  # Bullet points
        assert "📊" in summary or "🏥" in summary  # Emojis for readability

        # Check that numbers are properly formatted
        assert "1,000" in summary  # Thousands separator
        assert "%" in summary  # Percentage signs

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil

        if os.path.exists(self.config.output_dir):
            shutil.rmtree(self.config.output_dir)
