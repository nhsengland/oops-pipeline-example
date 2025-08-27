# NHS Healthcare Analytics Pipeline

A comprehensive NHS GP appointment analysis pipeline built using the `oops-its-a-pipeline` framework. This example demonstrates how to build healthcare data processing pipelines for NHS performance monitoring and compliance reporting.

## Features

- **NHS GP Appointment Analysis**: Complete workflow from data ingestion to executive reporting
- **Performance Monitoring**: Calculate key NHS metrics like DNA rates, waiting times, and completion rates
- **Practice Analysis**: Identify underperforming practices and support needs
- **Executive Reporting**: Generate management-ready summaries and recommendations
- **Built with oops-its-a-pipeline**: Demonstrates best practices for the framework

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd nhs-healthcare-analytics

# Install with uv (recommended)
uv sync

# Or install with pip
pip install -e .
```

## Quick Start

```bash
# Run the complete NHS analytics pipeline
nhs-analytics

# Or run directly with Python
python -m nhs_healthcare_analytics.pipeline
```

## Usage

### Basic Pipeline Execution

```python
from nhs_healthcare_analytics import run_nhs_gp_analysis_pipeline

# Run the complete pipeline
exit_code = run_nhs_gp_analysis_pipeline()
```

### Custom Configuration

```python
from nhs_healthcare_analytics.config import NHSGPAnalysisConfig
from nhs_healthcare_analytics.pipeline import run_nhs_gp_analysis_pipeline

# Create custom configuration
config = NHSGPAnalysisConfig(
    target_completion_rate=0.90,
    target_dna_rate=0.04,
    target_waiting_time_days=10
)

# Run with custom config
pipeline = create_nhs_pipeline(config)
results = pipeline.run("custom_analysis")
```

## Pipeline Stages

1. **Data Loading**: Load NHS GP appointment data
2. **Data Validation**: Clean and validate appointment records
3. **Metrics Calculation**: Calculate NHS performance indicators
4. **Practice Analysis**: Analyze performance by GP practice
5. **Executive Reporting**: Generate management summaries
6. **Output Generation**: Save results to multiple formats

## Key Metrics

- **Completion Rate**: Percentage of successfully completed appointments
- **DNA Rate**: Did Not Attend rate (NHS target: ≤5%)
- **Waiting Time Compliance**: Appointments within target timeframe
- **Practice Performance**: Individual practice analysis and support needs

## Output Files

The pipeline generates:
- `clean_gp_appointments_YYYYMMDD_HHMMSS.csv`: Cleaned appointment data
- `performance_metrics_YYYYMMDD_HHMMSS.json`: Key performance indicators
- `practice_analysis_YYYYMMDD_HHMMSS.csv`: Practice-level analysis
- `executive_summary_YYYYMMDD_HHMMSS.txt`: Management summary

## Development

```bash
# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=nhs_healthcare_analytics --cov-report=html

# Format code
black nhs_healthcare_analytics/ tests/
isort nhs_healthcare_analytics/ tests/
```

## Requirements

- Python ≥3.8
- oops-its-a-pipeline ≥0.0.1
- pandas
- loguru
- pydantic

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## NHS Compliance

This pipeline is designed to work with anonymized NHS data and follows healthcare data processing best practices. Ensure you have appropriate permissions and follow your organization's data governance policies when working with real NHS data.
