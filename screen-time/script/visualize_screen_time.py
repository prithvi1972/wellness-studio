#!/usr/bin/env python3
"""
Screen Time Visualizer

A Python script to visualize screen time data from the SQLite database.
Creates various charts and graphs to analyze screen usage patterns.

Usage:
    python visualize_screen_time.py [--days DAYS] [--output-dir DIR]
    
Example:
    python visualize_screen_time.py --days 30 --output-dir charts/
"""

import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import argparse
import os
from datetime import datetime, timedelta
from pathlib import Path

# Database configuration
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'screen_time.db')

class ScreenTimeVisualizer:
    def __init__(self, db_path=DB_PATH):
        """Initialize the visualizer with database path."""
        self.db_path = db_path
        self.ensure_database_exists()
    
    def ensure_database_exists(self):
        """Check if database exists, create if not."""
        if not os.path.exists(self.db_path):
            print(f"Database not found at {self.db_path}")
            print("Please run screen_time_tracker.py first to create some data.")
            sys.exit(1)
    
    def get_daily_data(self, days=30):
        """Get daily screen time data for the last N days."""
        with sqlite3.connect(self.db_path) as conn:
            query = '''
                SELECT 
                    DATE(timestamp) as date,
                    COUNT(*) as log_entries,
                    SUM(COALESCE(duration_seconds, 0)) as total_duration_seconds,
                    MIN(timestamp) as first_activity,
                    MAX(timestamp) as last_activity
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                AND activity_type = 'screen_active'
                GROUP BY DATE(timestamp)
                ORDER BY date
            '''.format(days)
            
            df = pd.read_sql_query(query, conn)
            df['date'] = pd.to_datetime(df['date'])
            df['total_duration_hours'] = df['total_duration_seconds'] / 3600
            return df
    
    def get_hourly_data(self, days=7):
        """Get hourly screen time data for the last N days."""
        with sqlite3.connect(self.db_path) as conn:
            query = '''
                SELECT 
                    strftime('%H', timestamp) as hour,
                    COUNT(*) as log_entries,
                    SUM(COALESCE(duration_seconds, 0)) as total_duration_seconds
                FROM screen_time_logs 
                WHERE timestamp >= datetime('now', '-{} days')
                AND activity_type = 'screen_active'
                GROUP BY strftime('%H', timestamp)
                ORDER BY hour
            '''.format(days)
            
            df = pd.read_sql_query(query, conn)
            df['hour'] = df['hour'].astype(int)
            df['total_duration_hours'] = df['total_duration_seconds'] / 3600
            return df
    
    def create_daily_chart(self, df, output_dir):
        """Create a daily screen time chart."""
        plt.figure(figsize=(12, 6))
        
        plt.subplot(2, 1, 1)
        plt.plot(df['date'], df['total_duration_hours'], marker='o', linewidth=2)
        plt.title('Daily Screen Time (Hours)', fontsize=14, fontweight='bold')
        plt.ylabel('Hours')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        plt.subplot(2, 1, 2)
        plt.bar(df['date'], df['log_entries'], alpha=0.7)
        plt.title('Daily Log Entries Count', fontsize=14, fontweight='bold')
        plt.ylabel('Number of Entries')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'daily_screen_time.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print("Created daily screen time chart")
    
    def create_hourly_chart(self, df, output_dir):
        """Create an hourly screen time chart."""
        plt.figure(figsize=(12, 6))
        
        plt.subplot(2, 1, 1)
        plt.bar(df['hour'], df['total_duration_hours'], alpha=0.7, color='skyblue')
        plt.title('Hourly Screen Time Distribution (Last 7 Days)', fontsize=14, fontweight='bold')
        plt.xlabel('Hour of Day')
        plt.ylabel('Hours')
        plt.xticks(range(0, 24, 2))
        plt.grid(True, alpha=0.3)
        
        plt.subplot(2, 1, 2)
        plt.bar(df['hour'], df['log_entries'], alpha=0.7, color='lightcoral')
        plt.title('Hourly Log Entries Distribution', fontsize=14, fontweight='bold')
        plt.xlabel('Hour of Day')
        plt.ylabel('Number of Entries')
        plt.xticks(range(0, 24, 2))
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'hourly_screen_time.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print("Created hourly screen time chart")
    
    def create_weekly_summary(self, df, output_dir):
        """Create a weekly summary chart."""
        # Add day of week
        df['day_of_week'] = df['date'].dt.day_name()
        df['week'] = df['date'].dt.isocalendar().week
        
        # Group by day of week
        weekly_data = df.groupby('day_of_week')['total_duration_hours'].mean().reindex([
            'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
        ])
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(weekly_data.index, weekly_data.values, alpha=0.7, color='lightgreen')
        plt.title('Average Screen Time by Day of Week', fontsize=14, fontweight='bold')
        plt.ylabel('Average Hours')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}h', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'weekly_summary.png'), dpi=300, bbox_inches='tight')
        plt.close()
        print("Created weekly summary chart")
    
    def create_statistics_report(self, df, output_dir):
        """Create a text report with statistics."""
        report_path = os.path.join(output_dir, 'screen_time_report.txt')
        
        with open(report_path, 'w') as f:
            f.write("SCREEN TIME ANALYSIS REPORT\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"Analysis Period: {df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}\n")
            f.write(f"Total Days Analyzed: {len(df)}\n\n")
            
            f.write("DAILY STATISTICS:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Average daily screen time: {df['total_duration_hours'].mean():.2f} hours\n")
            f.write(f"Maximum daily screen time: {df['total_duration_hours'].max():.2f} hours\n")
            f.write(f"Minimum daily screen time: {df['total_duration_hours'].min():.2f} hours\n")
            f.write(f"Total screen time: {df['total_duration_hours'].sum():.2f} hours\n\n")
            
            f.write("ACTIVITY STATISTICS:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Average daily log entries: {df['log_entries'].mean():.1f}\n")
            f.write(f"Total log entries: {df['log_entries'].sum()}\n\n")
            
            f.write("TOP 5 BUSIEST DAYS:\n")
            f.write("-" * 20 + "\n")
            top_days = df.nlargest(5, 'total_duration_hours')
            for _, row in top_days.iterrows():
                f.write(f"{row['date'].strftime('%Y-%m-%d')}: {row['total_duration_hours']:.2f} hours\n")
        
        print("Created statistics report")

def main():
    """Main function to run the visualizer."""
    parser = argparse.ArgumentParser(description='Visualize screen time data')
    parser.add_argument('--days', type=int, default=30, 
                       help='Number of days to analyze (default: 30)')
    parser.add_argument('--output-dir', default='charts', 
                       help='Output directory for charts (default: charts)')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    visualizer = ScreenTimeVisualizer()
    
    print(f"Analyzing screen time data for the last {args.days} days...")
    
    # Get data
    daily_df = visualizer.get_daily_data(args.days)
    hourly_df = visualizer.get_hourly_data(min(args.days, 7))  # Hourly data for last 7 days max
    
    if daily_df.empty:
        print("No data found for the specified period.")
        return
    
    # Create visualizations
    print("Creating visualizations...")
    visualizer.create_daily_chart(daily_df, args.output_dir)
    visualizer.create_hourly_chart(hourly_df, args.output_dir)
    visualizer.create_weekly_summary(daily_df, args.output_dir)
    visualizer.create_statistics_report(daily_df, args.output_dir)
    
    print(f"\nAll visualizations saved to: {args.output_dir}/")
    print("Files created:")
    print("- daily_screen_time.png")
    print("- hourly_screen_time.png") 
    print("- weekly_summary.png")
    print("- screen_time_report.txt")

if __name__ == "__main__":
    main()
