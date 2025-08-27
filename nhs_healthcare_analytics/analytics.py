"""
NHS Healthcare Analytics Module

This module calculates NHS performance metrics, KPIs, and conducts
practice-level analysis according to NHS England standards.
"""

import json
from typing import Any, Dict

import numpy as np
import pandas as pd
from loguru import logger
from oops_its_a_pipeline import PipelineStage

from nhs_healthcare_analytics.config import NHSGPAnalysisConfig


# Pipeline Stages


class MetricsCalculationStage(PipelineStage):
    """Stage for calculating performance metrics."""

    def __init__(self):
        super().__init__(
            inputs=("clean_appointment_data", "config"),
            outputs="performance_metrics",
            name="metrics_calculation",
        )

    def run(self, context):
        """Calculate key NHS performance metrics from appointment data."""
        clean_data, config = self._get_input_values(context)

        logger.info("Calculating NHS performance metrics")
        total_appointments = len(clean_data)

        # Completion metrics
        completed = clean_data[clean_data["outcome"] == "Completed"]
        completion_rate = len(completed) / total_appointments if total_appointments > 0 else 0

        # DNA (Did Not Attend) metrics
        dna_appointments = clean_data[clean_data["outcome"] == "Did_Not_Attend"]
        dna_rate = len(dna_appointments) / total_appointments if total_appointments > 0 else 0

        # Waiting time metrics
        within_target = clean_data[
            clean_data["waiting_time_days"] <= config.target_waiting_time_days
        ]
        waiting_time_compliance = (
            len(within_target) / total_appointments if total_appointments > 0 else 0
        )

        # Appointment duration metrics
        total_consultation_hours = clean_data["appointment_duration"].sum() / 60
        average_duration = clean_data["appointment_duration"].mean()

        # Age group breakdown
        age_group_stats = clean_data["patient_age_group"].value_counts().to_dict()

        # Appointment type breakdown
        type_breakdown = clean_data["appointment_type"].value_counts().to_dict()

        metrics = {
            "total_appointments": total_appointments,
            "completion_rate": round(completion_rate, 3),
            "dna_rate": round(dna_rate, 3),
            "dna_count": len(dna_appointments),
            "waiting_time_compliance": round(waiting_time_compliance, 3),
            "average_waiting_time": round(clean_data["waiting_time_days"].mean(), 1),
            "median_waiting_time": round(clean_data["waiting_time_days"].median(), 1),
            "total_consultation_hours": round(total_consultation_hours, 1),
            "average_appointment_duration": round(average_duration, 1),
            "age_group_breakdown": age_group_stats,
            "appointment_type_breakdown": type_breakdown,
            "targets": {
                "completion_rate_target": config.target_completion_rate,
                "dna_rate_target": config.target_dna_rate,
                "waiting_time_target_days": config.target_waiting_time_days,
            },
            "performance_indicators": {
                "completion_rate_meets_target": completion_rate >= config.target_completion_rate,
                "dna_rate_meets_target": dna_rate <= config.target_dna_rate,
                "waiting_time_meets_target": waiting_time_compliance >= 0.8,
            },
        }

        logger.info(f"Calculated metrics for {total_appointments} appointments")
        logger.info(f"Completion rate: {completion_rate:.1%}")
        logger.info(f"DNA rate: {dna_rate:.1%}")
        logger.info(f"Waiting time compliance: {waiting_time_compliance:.1%}")

        self._store_outputs(context, metrics)
        return context


class PracticeAnalysisStage(PipelineStage):
    """Stage for analyzing practice performance."""

    def __init__(self):
        super().__init__(
            inputs=("clean_appointment_data", "config"),
            outputs="practice_analysis",
            name="practice_analysis",
        )

    def run(self, context):
        """Analyze performance metrics by GP practice for CCG oversight."""
        clean_data, config = self._get_input_values(context)

        logger.info("Analyzing performance by GP practice")
        practice_stats = []

        for practice_code in clean_data["gp_practice_code"].unique():
            practice_data = clean_data[clean_data["gp_practice_code"] == practice_code]

            total_appointments = len(practice_data)
            completed = practice_data[practice_data["outcome"] == "Completed"]
            dna = practice_data[practice_data["outcome"] == "Did_Not_Attend"]
            within_target = practice_data[
                practice_data["waiting_time_days"] <= config.target_waiting_time_days
            ]

            completion_rate = len(completed) / total_appointments if total_appointments > 0 else 0
            dna_rate = len(dna) / total_appointments if total_appointments > 0 else 0
            waiting_compliance = (
                len(within_target) / total_appointments if total_appointments > 0 else 0
            )

            # Determine if practice needs support
            needs_support = (
                completion_rate < config.target_completion_rate
                or dna_rate > config.target_dna_rate
                or waiting_compliance < 0.8
            )

            practice_stats.append(
                {
                    "practice_code": practice_code,
                    "total_appointments": total_appointments,
                    "completion_rate": round(completion_rate, 3),
                    "dna_rate": round(dna_rate, 3),
                    "waiting_time_compliance": round(waiting_compliance, 3),
                    "average_waiting_time": round(practice_data["waiting_time_days"].mean(), 1),
                    "average_duration": round(practice_data["appointment_duration"].mean(), 1),
                    "needs_support": needs_support,
                }
            )

        practice_df = pd.DataFrame(practice_stats)
        practice_df = practice_df.sort_values("completion_rate", ascending=False)

        practices_needing_support = practice_df[practice_df["needs_support"]].shape[0]
        logger.info(f"Analyzed {len(practice_df)} GP practices")
        logger.info(f"{practices_needing_support} practices may need additional support")

        self._store_outputs(context, practice_df)
        return context
