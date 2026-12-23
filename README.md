
# Cloud-Based AI-Powered Data Analyst Platform

## Project Overview
A Python-based data analytics platform that allows users to upload CSV and Excel datasets, explore data, perform data cleaning, generate interactive visualizations, and analyze datasets using verified Pandas calculations.

## Features
- CSV and Excel file upload
- Dataset preview and profiling
- Data quality analysis
- Missing value detection and handling
- Duplicate row removal
- Interactive Plotly charts
- Group By Analysis
- Top N and Bottom N analysis
- Basic natural language question-based analysis
- Verified Pandas calculations
- Local Azure Blob Storage integration using Azurite
- Blob upload, listing, and download
- Automated testing using Pytest

## Technology Stack
- Python 3.10
- Streamlit
- Pandas
- NumPy
- Plotly
- OpenPyXL
- Azure Storage Blob SDK
- Azurite Storage Emulator
- Pytest

## Installation

1. Clone the repository:
   `git clone https://github.com/rohanyeole2004-cyber/Cloud-Based-AI-Powered-Data-Analyst-Platform.git`

2. Navigate to the project folder.

3. Create a virtual environment:
   `python -m venv .venv`

4. Activate the environment:
   `.\.venv\Scripts\Activate.ps1`

5. Install dependencies:
   `python -m pip install -r requirements.txt`

6. Start Azurite locally.

7. Run the application:
   `python -m streamlit run app/streamlit_app.py`

8. Open `http://localhost:8501`

## Automated Test Results

- Analysis: 11 passed
- Blob Storage: 1 passed
- Cleaning: 3 passed
- Profiling: 3 passed
- **Total: 18 passed**

## Current Project Status

- Streamlit analytics application: Implemented
- Dataset upload and analysis: Implemented
- Data cleaning and visualization: Implemented
- Local Blob Storage integration using Azurite: Implemented and tested
- Automated tests: 18 passed

## Future Enhancements

- Actual Azure Blob Storage cloud deployment
- Azure SQL Database integration
- AI-powered natural language analysis
- Verified SQL/Python execution pipeline
- Azure cloud deployment

## Important Note

Blob Storage currently runs locally using the Azurite emulator. A real Azure subscription is required for actual Azure cloud deployment. AI model integration is not yet implemented.

## Author
Rohan Sunil Yeole
rohanyeole2004@gmail.com