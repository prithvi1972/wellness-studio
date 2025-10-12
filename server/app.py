#!/usr/bin/env python3
"""
Wellness Studio - Local Server

A simple Flask server for collecting and managing health and fitness data.
"""

from flask import Flask, request, jsonify, render_template_string
import json
import os
from datetime import datetime
from pathlib import Path
import pandas as pd

app = Flask(__name__)

# Configuration
DATA_DIR = Path("../data/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)

# HTML template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Wellness Studio - Data Collection</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; color: #34495e; }
        input, select, textarea { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; font-size: 16px; }
        button { background-color: #3498db; color: white; padding: 12px 24px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
        button:hover { background-color: #2980b9; }
        .success { color: #27ae60; margin-top: 10px; }
        .error { color: #e74c3c; margin-top: 10px; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-top: 30px; }
        .stat-card { background: #ecf0f1; padding: 20px; border-radius: 5px; text-align: center; }
        .stat-value { font-size: 24px; font-weight: bold; color: #2c3e50; }
        .stat-label { color: #7f8c8d; margin-top: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏃‍♂️ Wellness Studio</h1>
        
        <form id="dataForm">
            <div class="form-group">
                <label for="date">Date:</label>
                <input type="date" id="date" name="date" required>
            </div>
            
            <div class="form-group">
                <label for="steps">Steps:</label>
                <input type="number" id="steps" name="steps" min="0" placeholder="Enter daily steps">
            </div>
            
            <div class="form-group">
                <label for="calories">Calories Burned:</label>
                <input type="number" id="calories" name="calories" min="0" placeholder="Enter calories burned">
            </div>
            
            <div class="form-group">
                <label for="weight">Weight (kg):</label>
                <input type="number" id="weight" name="weight" step="0.1" min="0" placeholder="Enter weight">
            </div>
            
            <div class="form-group">
                <label for="mood">Mood (1-10):</label>
                <input type="number" id="mood" name="mood" min="1" max="10" placeholder="Rate your mood">
            </div>
            
            <div class="form-group">
                <label for="notes">Notes:</label>
                <textarea id="notes" name="notes" rows="3" placeholder="Any additional notes..."></textarea>
            </div>
            
            <button type="submit">Save Data</button>
        </form>
        
        <div id="message"></div>
        
        <div class="stats" id="stats">
            <!-- Stats will be loaded here -->
        </div>
    </div>

    <script>
        // Set today's date as default
        document.getElementById('date').value = new Date().toISOString().split('T')[0];
        
        document.getElementById('dataForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const data = Object.fromEntries(formData);
            
            try {
                const response = await fetch('/api/data', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                });
                
                const result = await response.json();
                
                if (response.ok) {
                    document.getElementById('message').innerHTML = '<div class="success">Data saved successfully!</div>';
                    this.reset();
                    document.getElementById('date').value = new Date().toISOString().split('T')[0];
                    loadStats();
                } else {
                    document.getElementById('message').innerHTML = '<div class="error">Error: ' + result.error + '</div>';
                }
            } catch (error) {
                document.getElementById('message').innerHTML = '<div class="error">Error: ' + error.message + '</div>';
            }
        });
        
        async function loadStats() {
            try {
                const response = await fetch('/api/stats');
                const stats = await response.json();
                
                document.getElementById('stats').innerHTML = `
                    <div class="stat-card">
                        <div class="stat-value">${stats.total_entries}</div>
                        <div class="stat-label">Total Entries</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">${stats.avg_steps || 'N/A'}</div>
                        <div class="stat-label">Avg Steps</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">${stats.avg_weight || 'N/A'}</div>
                        <div class="stat-label">Avg Weight (kg)</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-value">${stats.avg_mood || 'N/A'}</div>
                        <div class="stat-label">Avg Mood</div>
                    </div>
                `;
            } catch (error) {
                console.error('Error loading stats:', error);
            }
        }
        
        // Load stats on page load
        loadStats();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/data', methods=['POST'])
def save_data():
    try:
        data = request.get_json()
        
        # Add timestamp
        data['timestamp'] = datetime.now().isoformat()
        
        # Load existing data or create new
        data_file = DATA_DIR / "collected_data.json"
        if data_file.exists():
            with open(data_file, 'r') as f:
                existing_data = json.load(f)
        else:
            existing_data = []
        
        # Add new entry
        existing_data.append(data)
        
        # Save updated data
        with open(data_file, 'w') as f:
            json.dump(existing_data, f, indent=2)
        
        return jsonify({"message": "Data saved successfully"})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/stats')
def get_stats():
    try:
        data_file = DATA_DIR / "collected_data.json"
        if not data_file.exists():
            return jsonify({
                "total_entries": 0,
                "avg_steps": None,
                "avg_weight": None,
                "avg_mood": None
            })
        
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        if not data:
            return jsonify({
                "total_entries": 0,
                "avg_steps": None,
                "avg_weight": None,
                "avg_mood": None
            })
        
        # Calculate statistics
        steps = [entry.get('steps', 0) for entry in data if entry.get('steps')]
        weights = [entry.get('weight', 0) for entry in data if entry.get('weight')]
        moods = [entry.get('mood', 0) for entry in data if entry.get('mood')]
        
        stats = {
            "total_entries": len(data),
            "avg_steps": round(sum(steps) / len(steps), 0) if steps else None,
            "avg_weight": round(sum(weights) / len(weights), 1) if weights else None,
            "avg_mood": round(sum(moods) / len(moods), 1) if moods else None
        }
        
        return jsonify(stats)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/export')
def export_data():
    try:
        data_file = DATA_DIR / "collected_data.json"
        if not data_file.exists():
            return jsonify({"error": "No data found"}), 404
        
        with open(data_file, 'r') as f:
            data = json.load(f)
        
        # Convert to CSV
        df = pd.DataFrame(data)
        csv_file = DATA_DIR / "collected_data.csv"
        df.to_csv(csv_file, index=False)
        
        return jsonify({"message": f"Data exported to {csv_file}"})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🏃‍♂️ Starting Wellness Studio Server...")
    print("📊 Open your browser and go to: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
