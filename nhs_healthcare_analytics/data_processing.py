"""
NHS Healthcare Data Processing Module

This module handles data generation, loading, cleaning, and validation
for NHS GP appointment data according to NHS Digital standards.
"""

import os
from datetime import timedelta

import numpy as np
import pandas as pd
from loguru import logger
from oops_its_a_pipeline import PipelineStage

from nhs_healthcare_analytics.config import NHSGPAnalysisConfig


# Pipeline Stages


class DataLoadingStage(PipelineStage):
    """Stage for loading GP appointment data."""

    def __init__(self, config: NHSGPAnalysisConfig):
        super().__init__(outputs="raw_appointment_data", name="data_loading")
        self.config = config

    def _generate_sample_gp_data(self) -> pd.DataFrame:
        """Generate realistic sample NHS GP appointment data for demonstration."""
        logger.info("Generating sample NHS GP appointment data")
        np.random.seed(42)  # For reproducible results

        # NHS practice codes (realistic format)
        practice_codes = [
            "M85011",
            "M85012",
            "M85013",
            "M85014",
            "M85015",
            "M85016",
            "M85017",
            "M85018",
            "M85019",
            "M85020",
        ]

        # NHS appointment types
        appointment_types = [
            "Routine",
            "Urgent",
            "Emergency",
            "Follow-up",
            "Consultation",
            "Review",
        ]

        # NHS patient age groups
        age_groups = ["0-17", "18-64", "65+"]

        # NHS clinical specialties
        specialties = [
            "General Practice",
            "Nursing",
            "Mental Health",
            "Physiotherapy",
            "Diabetes",
            "Cardiology",
        ]

        outcomes = ["Completed", "Cancelled", "Did_Not_Attend", "Rescheduled"]

        # Generate appointment data
        appointments = []
        start_date = pd.to_datetime(self.config.analysis_start_date)
        end_date = pd.to_datetime(self.config.analysis_end_date)
        date_range = (end_date - start_date).days

        for i in range(5000):  # Generate 5000 appointments
            # Generate realistic appointment details
            appointment_date = start_date + timedelta(days=np.random.randint(0, date_range))

            # Realistic duration based on appointment type
            base_duration = np.random.normal(15, 5)
            duration = max(
                self.config.min_appointment_duration,
                min(base_duration, self.config.max_appointment_duration),
            )

            # Realistic waiting times (some same-day, most within 2 weeks)
            if np.random.random() < 0.1:  # 10% same-day
                waiting_days = 0
            else:
                waiting_days = np.random.poisson(7)  # Average 1 week wait

            appointment = {
                "appointment_id": f"APT{i+1:06d}",
                "gp_practice_code": np.random.choice(practice_codes),
                "appointment_date": appointment_date,
                "appointment_type": np.random.choice(appointment_types),
                "appointment_duration": int(duration),
                "waiting_time_days": min(waiting_days, self.config.max_waiting_time_days),
                "patient_age_group": np.random.choice(age_groups, p=[0.2, 0.6, 0.2]),
                "specialty": np.random.choice(specialties, p=[0.4, 0.2, 0.1, 0.15, 0.1, 0.05]),
                "outcome": np.random.choice(outcomes, p=[0.85, 0.08, 0.05, 0.02]),
                "patient_postcode_area": np.random.choice(["M1", "M2", "M3", "M4", "M5"]),
            }
            appointments.append(appointment)

        df = pd.DataFrame(appointments)
        logger.info(f"Generated {len(df)} appointment records")
        return df

    def run(self, context):
        """Load NHS GP appointment data from file or generate sample data."""
        if os.path.exists(self.config.input_file_path):
            logger.info(f"Loading GP appointment data from {self.config.input_file_path}")
            result = pd.read_csv(self.config.input_file_path)
        else:
            logger.info("Input file not found, generating sample data")
            result = self._generate_sample_gp_data()

        self._store_outputs(context, result)
        return context


class DataCleaningStage(PipelineStage):
    """Stage for validating and cleaning appointment data."""

    def __init__(self):
        super().__init__(
            inputs=("raw_appointment_data", "config"),
            outputs="clean_appointment_data",
            name="data_cleaning",
        )

    def run(self, context):
        """Validate and clean NHS GP appointment data according to NHS standards."""
        raw_data, config = self._get_input_values(context)

        logger.info("Validating and cleaning appointment data")
        df = raw_data.copy()
        initial_count = len(df)

        # Convert date column to datetime
        df["appointment_date"] = pd.to_datetime(df["appointment_date"])

        # Remove records with invalid appointment durations
        df = df[
            (df["appointment_duration"] >= config.min_appointment_duration)
            & (df["appointment_duration"] <= config.max_appointment_duration)
        ]

        # Remove records with invalid waiting times
        df = df[
            (df["waiting_time_days"] >= config.min_waiting_time_days)
            & (df["waiting_time_days"] <= config.max_waiting_time_days)
        ]

        # Remove records outside analysis period
        start_date = pd.to_datetime(config.analysis_start_date)
        end_date = pd.to_datetime(config.analysis_end_date)
        df = df[(df["appointment_date"] >= start_date) & (df["appointment_date"] <= end_date)]

        # Remove duplicate appointment IDs
        df = df.drop_duplicates(subset=["appointment_id"])

        # Fill missing values with defaults
        df["specialty"] = df["specialty"].fillna("General Practice")
        df["patient_age_group"] = df["patient_age_group"].fillna("18-64")

        # Standardize categorical values
        df["outcome"] = df["outcome"].str.title()
        df["appointment_type"] = df["appointment_type"].str.title()

        removed_count = initial_count - len(df)
        logger.info(
            f"Data cleaning complete: {removed_count} records removed, {len(df)} records retained"
        )

        self._store_outputs(context, df)
        return context
