# Wellness Studio

A collection of wellness and productivity tools designed to help you track, analyze, and improve your digital habits and overall well-being.

## 🏗️ Project Structure

```
wellness-studio/
├── screen-time/                    # Screen time tracking system
│   ├── script/
│   │   ├── screen_time_tracker.py    # Main tracking script
│   │   └── visualize_screen_time.py  # Data visualization script
│   ├── data/
│   │   └── screen_time.db            # SQLite database
│   ├── requirements.txt              # Python dependencies
│   └── README.md                     # Screen time tracker documentation
├── .gitignore                      # Git ignore rules
└── README.md                       # This file
```

## 🛠️ Available Tools

### 📱 Screen Time Tracker
A comprehensive screen time tracking system that:
- Logs screen activity timestamps to SQLite database
- Provides configurable logging intervals
- Generates detailed statistics and reports
- Creates beautiful visualizations and charts
- Supports database sharding for scalability

**Quick Start:**
```bash
cd screen-time
pip install -r requirements.txt
python script/screen_time_tracker.py --stats
```

## 🚀 Getting Started

1. **Clone the repository:**
   ```bash
   git clone git@github.com-personal:prithvi1972/wellness-studio.git
   cd wellness-studio
   ```

2. **Choose a tool:**
   - Navigate to the specific tool directory (e.g., `screen-time/`)
   - Follow the tool-specific README for detailed instructions

## 🔮 Future Tools

This wellness studio is designed to grow with additional wellness and productivity tools:

- **Habit Tracker** - Track daily habits and routines
- **Mood Logger** - Log and analyze mood patterns
- **Productivity Metrics** - Measure and optimize work efficiency
- **Health Dashboard** - Integrate various health metrics
- **Meditation Timer** - Guided meditation and mindfulness tools

## 📝 Contributing

This is a personal wellness project, but suggestions and improvements are welcome!

## 📄 License

This project is open source and available under the MIT License.

---

**Author:** prithvi1972  
**Repository:** https://github.com/prithvi1972/wellness-studio
