#!/usr/bin/env python3
"""
Wellness Studio - Sample Data Generator

Generates sample health and fitness data for testing and development.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
from pathlib import Path

def generate_sample_fitness_data(days=30):
    """Generate sample fitness data for the specified number of days"""
    
    # Generate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Generate sample data
    data = []
    base_steps = 8000
    
    for date in dates:
        # Add some randomness to make it realistic
        steps = max(0, int(np.random.normal(base_steps, 2000)))
        calories = int(steps * 0.04 + np.random.normal(0, 50))
        distance = round(steps * 0.0008, 2)  # Approximate distance in km
        active_minutes = max(0, int(np.random.normal(30, 15)))
        
        # Add some weekly patterns (more activity on weekends)
        if date.weekday() >= 5:  # Weekend
            steps = int(steps * 1.2)
            calories = int(calories * 1.1)
            active_minutes = int(active_minutes * 1.3)
        
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'steps': steps,
            'calories_burned': calories,
            'distance_km': distance,
            'active_minutes': active_minutes,
            'heart_rate_avg': int(np.random.normal(75, 10)),
            'sleep_hours': round(np.random.normal(7.5, 1.0), 1),
            'weight_kg': round(np.random.normal(70, 2), 1)
        })
    
    return pd.DataFrame(data)

def generate_sample_health_data(days=30):
    """Generate sample health metrics data"""
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    data = []
    base_weight = 70.0
    
    for i, date in enumerate(dates):
        # Gradual weight change over time
        weight_change = np.random.normal(0, 0.1)
        weight = base_weight + (i * 0.01) + weight_change
        
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'weight_kg': round(weight, 1),
            'body_fat_percent': round(np.random.normal(15, 2), 1),
            'muscle_mass_kg': round(weight * 0.4 + np.random.normal(0, 0.5), 1),
            'water_percent': round(np.random.normal(60, 3), 1),
            'blood_pressure_systolic': int(np.random.normal(120, 10)),
            'blood_pressure_diastolic': int(np.random.normal(80, 8)),
            'mood_score': int(np.random.uniform(1, 10)),
            'energy_level': int(np.random.uniform(1, 10)),
            'stress_level': int(np.random.uniform(1, 10))
        })
    
    return pd.DataFrame(data)

def save_sample_data():
    """Generate and save sample data files"""
    
    # Create data directory
    data_dir = Path("../data/raw")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate fitness data
    print("Generating sample fitness data...")
    fitness_data = generate_sample_fitness_data(30)
    fitness_file = data_dir / "sample_fitness_data.csv"
    fitness_data.to_csv(fitness_file, index=False)
    print(f"Sample fitness data saved to: {fitness_file}")
    
    # Generate health data
    print("Generating sample health data...")
    health_data = generate_sample_health_data(30)
    health_file = data_dir / "sample_health_data.csv"
    health_data.to_csv(health_file, index=False)
    print(f"Sample health data saved to: {health_file}")
    
    # Generate a sample JSON file
    print("Generating sample JSON data...")
    sample_json = {
        "user_profile": {
            "name": "Sample User",
            "age": 30,
            "height_cm": 175,
            "fitness_goals": ["weight_loss", "muscle_gain", "endurance"]
        },
        "settings": {
            "units": "metric",
            "timezone": "UTC",
            "notifications": True
        },
        "last_updated": datetime.now().isoformat()
    }
    
    json_file = data_dir / "sample_profile.json"
    with open(json_file, 'w') as f:
        json.dump(sample_json, f, indent=2)
    print(f"Sample profile data saved to: {json_file}")
    
    print("\nSample data generation completed!")
    print(f"Generated files:")
    print(f"  - {fitness_file}")
    print(f"  - {health_file}")
    print(f"  - {json_file}")

if __name__ == "__main__":
    save_sample_data()
