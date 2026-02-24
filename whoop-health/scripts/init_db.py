#!/usr/bin/env python3
import sqlite3
import os
import sys
from pathlib import Path

# Add parent dir to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from config import DATABASE_PATH

def init_db():
    print(f"Initializing database at {DATABASE_PATH}...")
    
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    
    with sqlite3.connect(DATABASE_PATH) as conn:
        cursor = conn.cursor()
        
        # 1. Physiological Cycles (Primary table linking Recovery & Strain)
        # Using 'cycle_start_time' as a unique key for Whoop data
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS physiological_cycles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cycle_start TEXT UNIQUE,
                cycle_end TEXT,
                timezone TEXT,
                recovery_score INTEGER,
                resting_hr INTEGER,
                hrv INTEGER,
                skin_temp REAL,
                spo2 REAL,
                day_strain REAL,
                energy_burned_cal INTEGER,
                max_hr INTEGER,
                avg_hr INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 2. Sleep Metrics (Linked via cycle_start)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sleeps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cycle_start TEXT,
                sleep_performance INTEGER,
                respiratory_rate REAL,
                asleep_min INTEGER,
                in_bed_min INTEGER,
                light_sleep_min INTEGER,
                deep_sleep_min INTEGER,
                rem_sleep_min INTEGER,
                awake_min INTEGER,
                sleep_need_min INTEGER,
                sleep_debt_min INTEGER,
                sleep_efficiency_pct INTEGER,
                sleep_consistency_pct INTEGER,
                FOREIGN KEY(cycle_start) REFERENCES physiological_cycles(cycle_start)
            )
        ''')
        
        # 3. Workouts (Linked via cycle_start)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cycle_start TEXT,
                workout_start TEXT,
                workout_end TEXT,
                duration_min INTEGER,
                activity_name TEXT,
                activity_strain REAL,
                energy_burned_cal INTEGER,
                avg_hr INTEGER,
                max_hr INTEGER,
                FOREIGN KEY(cycle_start) REFERENCES physiological_cycles(cycle_start)
            )
        ''')

        # 4. Nutrition / Calorie Intake (Future-proofing)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS nutrition_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT UNIQUE,
                calories_intake INTEGER,
                protein_g REAL,
                carbs_g REAL,
                fats_g REAL,
                notes TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 5. Weight Logs (Future-proofing)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weight_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT UNIQUE,
                weight_kg REAL,
                body_fat_pct REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
