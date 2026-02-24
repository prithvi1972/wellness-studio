#!/usr/bin/env python3
"""
Whoop Health Data Parser
Ingests CSV exports and populates the database.
"""
import csv
import sqlite3
import logging
import sys
from pathlib import Path
from datetime import datetime

# Add parent dir to path for imports
sys.path.append(str(Path(__file__).parent.parent))
from config import DATABASE_PATH, EXPORTS_DIR

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def clean_val(val, default=None, val_type=float):
    if not val or val.strip() == "":
        return default
    try:
        if val_type == int:
            return int(float(val)) # Use float first to handle cases like "1.0"
        return val_type(val)
    except (ValueError, TypeError):
        return default

def parse_physiological_cycles(file_path):
    logger.info(f"Parsing physiological cycles from {file_path}")
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        data = []
        for row in reader:
            data.append((
                row.get('Cycle start time'),
                row.get('Cycle end time'),
                row.get('Cycle timezone'),
                clean_val(row.get('Recovery score %'), val_type=int),
                clean_val(row.get('Resting heart rate (bpm)'), val_type=int),
                clean_val(row.get('Heart rate variability (ms)'), val_type=int),
                clean_val(row.get('Skin temp (celsius)')),
                clean_val(row.get('Blood oxygen %')),
                clean_val(row.get('Day Strain')),
                clean_val(row.get('Energy burned (cal)'), val_type=int),
                clean_val(row.get('Max HR (bpm)'), val_type=int),
                clean_val(row.get('Average HR (bpm)'), val_type=int)
            ))
        
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()
            cursor.executemany('''
                INSERT OR REPLACE INTO physiological_cycles (
                    cycle_start, cycle_end, timezone, recovery_score, resting_hr, 
                    hrv, skin_temp, spo2, day_strain, energy_burned_cal, max_hr, avg_hr
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', data)
            conn.commit()
            logger.info(f"Inserted/Updated {len(data)} cycles.")

def parse_sleeps(file_path):
    logger.info(f"Parsing sleeps from {file_path}")
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        data = []
        for row in reader:
            # We skip naps if they don't have a cycle link (though Whoop usually links them)
            if row.get('Nap') == 'true':
                logger.debug(f"Skipping nap at {row.get('Sleep onset')}")
                # Optional: Handle naps differently later if needed
            
            data.append((
                row.get('Cycle start time'),
                clean_val(row.get('Sleep performance %'), val_type=int),
                clean_val(row.get('Respiratory rate (rpm)')),
                clean_val(row.get('Asleep duration (min)'), val_type=int),
                clean_val(row.get('In bed duration (min)'), val_type=int),
                clean_val(row.get('Light sleep duration (min)'), val_type=int),
                clean_val(row.get('Deep (SWS) duration (min)'), val_type=int),
                clean_val(row.get('REM duration (min)'), val_type=int),
                clean_val(row.get('Awake duration (min)'), val_type=int),
                clean_val(row.get('Sleep need (min)'), val_type=int),
                clean_val(row.get('Sleep debt (min)'), val_type=int),
                clean_val(row.get('Sleep efficiency %'), val_type=int),
                clean_val(row.get('Sleep consistency %'), val_type=int)
            ))
        
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()
            # We use INSERT since multiple sleeps (naps) could happen in one cycle
            cursor.executemany('''
                INSERT INTO sleeps (
                    cycle_start, sleep_performance, respiratory_rate, asleep_min, 
                    in_bed_min, light_sleep_min, deep_sleep_min, rem_sleep_min, 
                    awake_min, sleep_need_min, sleep_debt_min, sleep_efficiency_pct, sleep_consistency_pct
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', data)
            conn.commit()
            logger.info(f"Inserted {len(data)} sleep records.")

def parse_workouts(file_path):
    logger.info(f"Parsing workouts from {file_path}")
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        data = []
        for row in reader:
            data.append((
                row.get('Cycle start time'),
                row.get('Workout start time'),
                row.get('Workout end time'),
                clean_val(row.get('Duration (min)'), val_type=int),
                row.get('Activity name'),
                clean_val(row.get('Activity Strain')),
                clean_val(row.get('Energy burned (cal)'), val_type=int),
                clean_val(row.get('Average HR (bpm)'), val_type=int),
                clean_val(row.get('Max HR (bpm)'), val_type=int)
            ))
        
        with sqlite3.connect(DATABASE_PATH) as conn:
            cursor = conn.cursor()
            cursor.executemany('''
                INSERT INTO workouts (
                    cycle_start, workout_start, workout_end, duration_min, 
                    activity_name, activity_strain, energy_burned_cal, avg_hr, max_hr
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', data)
            conn.commit()
            logger.info(f"Inserted {len(data)} workout records.")

def main():
    # Find the specific data directory inside exports
    # Assuming the structure is exports/<folder_name>/*.csv
    data_subdirs = [d for d in EXPORTS_DIR.iterdir() if d.is_dir()]
    
    if not data_subdirs:
        # Check if files are directly in EXPORTS_DIR
        data_dirs = [EXPORTS_DIR]
    else:
        # Use the most recent subdirectory if multiple exist
        data_dirs = sorted(data_subdirs, key=lambda x: x.name, reverse=True)

    found_files = False
    for data_dir in data_dirs:
        logger.info(f"Checking for CSV files in {data_dir}")
        
        cycles_file = data_dir / "physiological_cycles.csv"
        sleeps_file = data_dir / "sleeps.csv"
        workouts_file = data_dir / "workouts.csv"

        if cycles_file.exists():
            parse_physiological_cycles(cycles_file)
            found_files = True
        
        if sleeps_file.exists():
            # Clear existing sleeps to avoid duplicates on re-run (simplification)
            with sqlite3.connect(DATABASE_PATH) as conn:
                conn.execute("DELETE FROM sleeps")
            parse_sleeps(sleeps_file)
            found_files = True

        if workouts_file.exists():
            # Clear existing workouts
            with sqlite3.connect(DATABASE_PATH) as conn:
                conn.execute("DELETE FROM workouts")
            parse_workouts(workouts_file)
            found_files = True

    if not found_files:
        logger.warning(f"No health CSV files found in {EXPORTS_DIR}")

if __name__ == "__main__":
    main()
