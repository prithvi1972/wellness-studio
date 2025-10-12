#!/bin/bash
# Daemon Monitor Script
# Ensures exactly one daemon is always running
# Can be run via cron or manually

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MANAGEMENT_SCRIPT="$SCRIPT_DIR/screentime"

# Load configuration
CONFIG_FILE="$SCRIPT_DIR/config.env"
if [ -f "$CONFIG_FILE" ]; then
    export $(grep -v '^#' "$CONFIG_FILE" | xargs)
fi

echo "$(date): Checking daemon status..."

# Run the ensure command
"$MANAGEMENT_SCRIPT" ensure

# Check if daemon is running after ensure
if "$MANAGEMENT_SCRIPT" status | grep -q "✅ Daemon is running"; then
    echo "$(date): ✅ Daemon is running properly"
    exit 0
else
    echo "$(date): ❌ Daemon is not running after ensure attempt"
    exit 1
fi
