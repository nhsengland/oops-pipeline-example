#!/usr/bin/env python3
"""NHS Healthcare Analytics Pipeline - Modern OOP Implementation"""

import sys
from datetime import datetime
from oops_its_a_pipeline import Pipeline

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


class NHSGPAnalysisPipeline(Pipeline):
    """
    NHS GP Appointment Analysis Pipeline.

    This demonstrates the NATURAL, RECOMMENDED approach:
    - Pipeline is a class (inherits from Pipeline)
    - Stages are classes (inherit from PipelineStage)
    - Everything is properly encapsulated and reusable
    """

    def __init__(self, config: NHSGPAnalysisConfig):
        # Create stage instances and pass them to the pipeline
        # This is the natural OOP way - classes all the way down!
        stages = [
            DataLoadingStage(config),
            DataCleaningStage(),
            MetricsCalculationStage(),
            PracticeAnalysisStage(),
            SummaryGenerationStage(),
            ResultsOutputStage(),
        ]
        super().__init__(config, stages)

    def run_analysis(self):
        """Run the complete NHS GP appointment analysis."""
        print("🏥 NHS GP Appointment Analysis Pipeline")
        print("=" * 50)

        try:
            self.validate()
            print("✅ Pipeline validation successful")
        except Exception as e:
            print(f"❌ Pipeline validation failed: {e}")
            return 1

        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            run_id = f"nhs_gp_analysis_{timestamp}"
            results = self.run(run_id)

            metrics = results["performance_metrics"]
            total = metrics["total_appointments"]
            completion = metrics["completion_rate"]
            print(f"\n📊 Analyzed {total:,} appointments")
            print(f"   Completion rate: {completion:.1%}")

            return 0
        except Exception as e:
            print(f"❌ Pipeline failed: {e}")
            return 1


def main():
    """Main entry point."""
    config = NHSGPAnalysisConfig()
    pipeline = NHSGPAnalysisPipeline(config)
    sys.exit(pipeline.run_analysis())


if __name__ == "__main__":
    main()
