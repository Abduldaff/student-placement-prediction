# Student Placement Prediction System

## Overview

This project is a student placement prediction web app built with Streamlit and a machine learning model. It helps students estimate placement chances based on academic and profile inputs, and includes authentication, prediction history, analytics, and career guidance.

## Key Features

- User registration and login system
- Authentication using MySQL if available, otherwise automatic SQLite fallback
- Single student placement prediction with probability and career guidance
- Prediction history saved per user
- Bulk prediction using CSV upload
- Analytics dashboard and leaderboard
- Career skill builder and AI career assistant
- Fast UI with lightweight rendering and async database save

## Requirements

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Recommended Python version: `3.9+`

## Setup

1. Clone or download the project.
2. Ensure the working directory is the repository root.
3. Install dependencies from `requirements.txt`.
4. Run the app:

```bash
cd app
streamlit run app.py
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

```bash
cd app
streamlit run app.py
```

Open the browser at `http://localhost:8501`.

## App Pages

- **Home:** Overview and platform metrics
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
- If the login page shows a database connection issue, it will still work via SQLite fallback.

## Troubleshooting

### If the app fails to start

- Confirm Python dependencies are installed.
- Check the current directory is the repo root.
- Run `streamlit run app.py` from inside the `app` folder.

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
requirements.txt
README.md
```

## License

This project is provided as-is for learning and demonstration purposes.
