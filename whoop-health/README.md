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
3. **Initialize DB**: (Currently empty - discussion in progress)
   ```bash
   python scripts/init_db.py
   ```
4. **Parse Data**: (Currently empty - discussion in progress)
   ```bash
   python scripts/parser.py
   ```

## 📊 Metrics Tracked

- **Recovery**: Score, RHR, HRV, Skin Temp, SpO2.
- **Sleep**: Performance, Total Sleep, Sleep Cycles, Respiratory Rate.
- **Strain**: Activity Strain, Duration, Heart Rate Zones, Calories.
