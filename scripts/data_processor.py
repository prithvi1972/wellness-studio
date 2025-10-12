#!/usr/bin/env python3
"""
Wellness Studio - Data Processor

This script processes raw health and fitness data and generates insights.
"""

import pandas as pd
import json
import os
from datetime import datetime, timedelta
import argparse
from pathlib import Path

class WellnessDataProcessor:
    def __init__(self, data_dir="../data"):
        self.data_dir = Path(data_dir)
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
        self.exports_dir = self.data_dir / "exports"
        
        # Create directories if they don't exist
        for dir_path in [self.raw_dir, self.processed_dir, self.exports_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def load_raw_data(self, filename):
        """Load raw data from various formats"""
        file_path = self.raw_dir / filename
        
        if not file_path.exists():
            print(f"File not found: {file_path}")
            return None
        
        if filename.endswith('.csv'):
            return pd.read_csv(file_path)
        elif filename.endswith('.json'):
            with open(file_path, 'r') as f:
                return json.load(f)
        else:
            print(f"Unsupported file format: {filename}")
            return None
    
    def process_fitness_data(self, data):
        """Process fitness data and calculate metrics"""
        if isinstance(data, pd.DataFrame):
            # Add calculated columns
            data['date'] = pd.to_datetime(data['date'])
            data['week'] = data['date'].dt.isocalendar().week
            data['month'] = data['date'].dt.month
            data['year'] = data['date'].dt.year
            
            # Calculate daily totals
            if 'steps' in data.columns:
                data['daily_steps'] = data.groupby('date')['steps'].transform('sum')
            
            return data
        return data
    
    def generate_insights(self, data):
        """Generate insights from processed data"""
        insights = {}
        
        if isinstance(data, pd.DataFrame):
            # Basic statistics
            insights['total_records'] = len(data)
            insights['date_range'] = {
                'start': data['date'].min().strftime('%Y-%m-%d'),
                'end': data['date'].max().strftime('%Y-%m-%d')
            }
            
            # Fitness metrics
            if 'steps' in data.columns:
                insights['steps'] = {
                    'total': data['steps'].sum(),
                    'average_daily': data.groupby('date')['steps'].sum().mean(),
                    'max_daily': data.groupby('date')['steps'].sum().max()
                }
        
        return insights
    
    def save_processed_data(self, data, filename):
        """Save processed data"""
        output_path = self.processed_dir / filename
        data.to_csv(output_path, index=False)
        print(f"Processed data saved to: {output_path}")
    
    def save_insights(self, insights, filename):
        """Save insights to JSON file"""
        output_path = self.exports_dir / filename
        with open(output_path, 'w') as f:
            json.dump(insights, f, indent=2, default=str)
        print(f"Insights saved to: {output_path}")

def main():
    parser = argparse.ArgumentParser(description='Process wellness data')
    parser.add_argument('--input', '-i', required=True, help='Input filename')
    parser.add_argument('--output', '-o', help='Output filename (optional)')
    
    args = parser.parse_args()
    
    processor = WellnessDataProcessor()
    
    # Load and process data
    print(f"Loading data from: {args.input}")
    raw_data = processor.load_raw_data(args.input)
    
    if raw_data is not None:
        print("Processing data...")
        processed_data = processor.process_fitness_data(raw_data)
        
        # Generate insights
        insights = processor.generate_insights(processed_data)
        
        # Save results
        output_filename = args.output or f"processed_{args.input}"
        processor.save_processed_data(processed_data, output_filename)
        processor.save_insights(insights, f"insights_{args.input.replace('.csv', '.json')}")
        
        print("Data processing completed!")
        print(f"Insights: {insights}")
    else:
        print("Failed to load data")

if __name__ == "__main__":
    main()
