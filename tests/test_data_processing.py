"""
Tests for NHS Healthcare Data Processing Module

This module tests data generation, validation, and cleaning functions
to ensure NHS data quality standards are maintained.
"""

import os

# Add parent directories to path for imports
import sys
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import pytest



from nhs_healthcare_analytics.config import NHSGPAnalysisConfig
from nhs_healthcare_analytics.data_processing import (
    generate_sample_gp_data,
    load_gp_data,
    validate_and_clean_data,
)


class TestDataProcessing:
    """Test suite for NHS data processing functions."""

    def setup_method(self, tmp_path):
        """Set up test fixtures."""
        self.config = NHSGPAnalysisConfig(output_dir=str(tmp_path))

    def test_generate_sample_gp_data(self):
        """Test sample GP data generation."""
        df = generate_sample_gp_data(self.config)

        # Check basic structure
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

        # Check required columns exist
        required_columns = [
            "appointment_id",
            "patient_id",
            "gp_practice_code",
            "appointment_date",
            "appointment_type",
            "appointment_duration",
            "patient_age_group",
            "specialty",
            "outcome",
            "waiting_time_days",
        ]
        for col in required_columns:
            assert col in df.columns

        # Check data types and ranges
        assert df["appointment_duration"].min() >= self.config.min_appointment_duration
        assert df["appointment_duration"].max() <= self.config.max_appointment_duration
        assert df["waiting_time_days"].min() >= 0
        assert df["waiting_time_days"].max() <= self.config.max_waiting_time_days

        # Check NHS practice code format
        assert all(df["gp_practice_code"].str.match(r"M\d{5}"))

        # Check appointment outcomes are valid
        valid_outcomes = ["Completed", "Cancelled", "Did_Not_Attend", "Rescheduled"]
        assert all(df["outcome"].isin(valid_outcomes))

    def test_validate_and_clean_data(self):
        """Test data validation and cleaning."""
        # Create test data with some invalid records
        test_data = pd.DataFrame(
            {
                "appointment_id": ["APT001", "APT002", "APT003", "APT002"],  # Duplicate
                "patient_id": ["PAT001", "PAT002", "PAT003", "PAT004"],
                "gp_practice_code": ["M85011", "M85012", "M85013", "M85014"],
                "appointment_date": ["2024-06-01", "2024-06-02", "2024-06-03", "2024-06-04"],
                "appointment_type": ["Routine", "Urgent", "Emergency", "Routine"],
                "appointment_duration": [15, 250, 30, 20],  # 250 is invalid
                "patient_age_group": ["18-64", "65+", "0-17", "18-64"],
                "specialty": ["General Practice", "Practice Nursing", "Mental Health", None],
                "outcome": ["completed", "Cancelled", "did_not_attend", "Completed"],
                "waiting_time_days": [5, 10, 15, 400],  # 400 is invalid
            }
        )

        cleaned_df = validate_and_clean_data(test_data, self.config)

        # Check that invalid records were removed
        assert len(cleaned_df) < len(test_data)

        # Check that duplicates were removed
        assert cleaned_df["appointment_id"].nunique() == len(cleaned_df)

        # Check that invalid durations were removed
        assert all(cleaned_df["appointment_duration"] >= self.config.min_appointment_duration)
        assert all(cleaned_df["appointment_duration"] <= self.config.max_appointment_duration)

        # Check that invalid waiting times were removed
        assert all(cleaned_df["waiting_time_days"] <= self.config.max_waiting_time_days)

        # Check that missing specialties were filled
        assert not cleaned_df["specialty"].isnull().any()

        # Check that outcomes were standardized
        assert all(cleaned_df["outcome"].str.istitle())

    def test_load_gp_data_file_not_exists(self, tmp_path):
        """Test data loading when file doesn't exist (should generate sample data)."""
        config = NHSGPAnalysisConfig(
            input_file_path="nonexistent_file.csv", output_dir=str(tmp_path)
        )
        df = load_gp_data(config)

        # Should return generated sample data
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0

    def test_load_gp_data_file_exists(self, tmp_path):
        """Test data loading when file exists."""
        # Create a temporary CSV file
        test_data = pd.DataFrame(
            {
                "appointment_id": ["APT001", "APT002"],
                "patient_id": ["PAT001", "PAT002"],
                "gp_practice_code": ["M85011", "M85012"],
                "appointment_date": ["2024-06-01", "2024-06-02"],
                "appointment_type": ["Routine", "Urgent"],
                "appointment_duration": [15, 30],
                "patient_age_group": ["18-64", "65+"],
                "specialty": ["General Practice", "Practice Nursing"],
                "outcome": ["Completed", "Cancelled"],
                "waiting_time_days": [5, 10],
            }
        )

        temp_file = tmp_path / "test_appointments.csv"
        test_data.to_csv(temp_file, index=False)

        # Create new config with the test file path
        config = NHSGPAnalysisConfig(input_file_path=str(temp_file), output_dir=str(tmp_path))

        df = load_gp_data(config)

        # Should return the loaded data
        assert len(df) == 2
        assert list(df["appointment_id"]) == ["APT001", "APT002"]

    def test_data_quality_constraints(self):
        """Test that data quality constraints are properly enforced."""
        df = generate_sample_gp_data(self.config)

        # Check date ranges
        start_date = pd.to_datetime(self.config.analysis_start_date)
        end_date = pd.to_datetime(self.config.analysis_end_date)
        df["appointment_date"] = pd.to_datetime(df["appointment_date"])

        assert all(df["appointment_date"] >= start_date)
        assert all(df["appointment_date"] <= end_date)

        # Check NHS-specific constraints
        assert all(df["patient_age_group"].isin(["0-17", "18-64", "65+"]))
        assert all(df["gp_practice_code"].str.len() == 6)  # NHS practice code length

    def test_reproducible_data_generation(self):
        """Test that data generation is reproducible."""
        df1 = generate_sample_gp_data(self.config)
        df2 = generate_sample_gp_data(self.config)

        # Should be identical due to fixed random seed
        pd.testing.assert_frame_equal(df1, df2)

    def teardown_method(self):
        """Clean up test fixtures."""
        import shutil

        if os.path.exists(self.config.output_dir):
            shutil.rmtree(self.config.output_dir)
