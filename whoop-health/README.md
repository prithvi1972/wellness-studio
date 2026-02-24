# Whoop Health Integration

A module for tracking and analyzing Whoop health metrics within the Wellness Studio.

## 🏗️ Structure

- `exports/`: Place your Whoop CSV exports here.
- `data/`: Contains the processed SQLite database (`whoop_health.db`).
- `scripts/`:
    - `init_db.py`: Initializes the SQLite database.
    - `parser.py`: Ingests CSV data from `exports/` into the database.
- `config.py`: Local configuration settings.

## 🚀 Getting Started

1. **Export Data**: Download your data from the Whoop app (Physiological Cycles, Sleeps, Workouts).
2. **Place Data**: Drop the CSV files into the `whoop-health/exports/` directory.
3. **Initialize DB**: Run the script to create the local SQLite database.
   ```bash
   python scripts/init_db.py
   ```
4. **Parse Data**: Run the parser to ingest the CSV files from `exports/`.
   ```bash
   python scripts/parser.py
   ```

## 📊 Metrics Tracked

- **Physiological Cycles**: Recovery Score, HRV, Resting HR, Skin Temp, SpO2, and **Total Day Strain**.
- **Energy Burned**: Daily total calories burned + activity-specific burn.
- **Sleep**: Performance, Respiratory Rate, and full cycle breakdown (Deep, REM, Light).
- **Workouts**: Activity name, duration, strain, and heart rate metrics.

## 🔮 Holistic Dashboard Ready

The database is built for future expansion with dedicated tables for:
- `nutrition_logs`: To track calorie and macro intake.
- `weight_logs`: To monitor weight trends alongside recovery/strain.
