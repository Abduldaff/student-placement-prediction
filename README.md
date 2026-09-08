# Student Placement Prediction System

## Overview

This project is a student placement prediction web app built with Streamlit and a machine learning model. It helps students estimate placement chances from academic and profile inputs, and includes authentication, prediction history, analytics, career guidance, and a model-backed placement operations dashboard.

## Key Features

- User registration and login system
- Authentication using MySQL if available, otherwise automatic SQLite fallback
- Single student placement prediction with probability and career guidance
- Prediction history saved per user
- Bulk prediction using CSV upload
- Model-backed dashboard with KPI cards, readiness charts, placement funnel, and recent prediction activity
- Analytics dashboard and leaderboard with interactive Plotly charts
- Career skill builder and AI career assistant
- SQLite prediction history with asynchronous database saving

## Requirements

The included `student` virtual environment is the recommended environment. The serialized model was created with NumPy 2.0.2 and scikit-learn 1.6.1, so running the app with a different global Python installation may cause model-loading errors.

Create or activate an environment, then install the dependencies:

```powershell
student\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Recommended Python version: `3.9+`

## Setup

1. Clone or download the project.
2. Ensure the working directory is the repository root.
3. Activate the `student` virtual environment.
4. Install dependencies from `requirements.txt`.
5. Run the app:

```powershell
student\Scripts\python.exe -m streamlit run app\app.py
```

## Authentication

The app provides a login screen with registration.

- Register a new account using the registration form.
- Login using the created username and password.
- If MySQL is configured and available, the app will use it.
- If MySQL is not available, it automatically falls back to local SQLite authentication.

## Database

### MySQL

The project has optional MySQL support in `database/user_manager.py`.

- Default configuration connects to `localhost` with user `root`.
- Use the `student_placement` database.
- If MySQL is unavailable, the app automatically switches to SQLite.

### SQLite

The fallback SQLite database is stored at `database/user_credentials.db`.

Prediction history is stored in the local database managed by `database/db_manager.py`.

## Running the App

From the project root:

```powershell
student\Scripts\python.exe -m streamlit run app\app.py
```

On Windows PowerShell, activate it first with `student\Scripts\Activate.ps1`, then run `python -m streamlit run app\app.py`. To use another port, add an option such as `--server.port 8502`.

Open the browser at `http://localhost:8501`.

## App Pages

- **Home:** Placement command center with student KPIs, placement rate, average CGPA and aptitude score, readiness comparisons, outcome charts, training coverage, placement funnel, and recent prediction activity
- **Single Prediction:** Input student details and run prediction
- **Bulk Prediction:** Upload CSV data for batch predictions
- **Analytics Dashboard:** Visual reports and statistics
- **Admin Dashboard:** Data insights and summary metrics
- **Leaderboard:** Domain-based ranking and placement statistics
- **AI Career Assistant:** Career advice and answers
- **Career Skill Builder:** Skill gap analysis and recommendations
- **Prediction History:** View saved predictions and export results

## Notes

- The model is loaded from `models/placement_model.pkl`.
- Styling is managed by `app/style.css`.
- The placement dataset is loaded from `data/placement.csv`.
- Plotly is used for dashboard and analytics visualizations.
- If the login page shows a database connection issue, it will still work via SQLite fallback.

## Troubleshooting

### If the app fails to start

- Confirm Python dependencies are installed.
- Check the current directory is the repo root.
- Confirm the command uses `student\Scripts\python.exe` rather than a global `streamlit` executable.
- Run `student\Scripts\python.exe -m streamlit run app\app.py` from the repository root.

### If the model cannot be loaded

- Activate the project environment with `student\Scripts\Activate.ps1`.
- Confirm NumPy is `2.0.2` and scikit-learn is `1.6.1`.
- Install the declared dependencies with `python -m pip install -r requirements.txt`.

### If charts fail to render

- Confirm Plotly is installed with `python -m pip install plotly==6.7.0`.
- Restart Streamlit after installing packages.

### If authentication fails

- Register a new account first.
- Use a valid email and username.
- If MySQL is unavailable, the app will use SQLite automatically.

## Project Structure

```
app/
  app.py
  style.css
  prediction_history.csv
data/
  placement.csv
database/
  db_manager.py
  user_manager.py
  user_auth_sqlite.py
models/
  placement_model.pkl
student/
requirements.txt
README.md
```

## License

This project is provided as-is for learning and demonstration purposes.
