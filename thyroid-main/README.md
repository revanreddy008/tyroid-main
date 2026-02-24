# Thyroid Triage App

A Flask-based web application for thyroid health analysis using a multi-agent diagnostic pipeline.

## Features

- **Multi-Agent Pipeline**: 
  - **Risk Scoring Agent**: Calculates a risk score based on patient biomarkers (TSH, T3, T4, etc.) and history.
  - **Medical Knowledge Agent**: Retrieves relevant medical context from established guidelines (e.g., ATA Guidelines).
  - **Reasoning Agent**: Analyzes the relationship between biomarkers and identifies clinical patterns (e.g., Primary Hypothyroidism).
  - **Summary Agent**: Generates structured reports for both doctors and patients.
- **Interactive UI**: A clean, responsive dashboard for entering patient data and viewing comprehensive analysis reports.
- **Data-Driven**: Uses statistical normalization (Z-scores) based on thyroid population data.

## Tech Stack

- **Backend**: Python, Flask
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Logic**: Multi-agent simulation with statistical analysis

## Getting Started

### Prerequisites

- Python 3.8+
- Flask

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd thyroid_app
   ```

2. Install dependencies:
   ```bash
   pip install flask
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Open your browser and navigate to `http://127.0.0.1:5000`.

## Directory Structure

- `app.py`: Main Flask application entry point.
- `agents.py`: Contains the multi-agent logic and data processing.
- `templates/`: HTML templates for the web interface.
- `static/`: CSS and JavaScript files for the frontend.

## License

MIT License
