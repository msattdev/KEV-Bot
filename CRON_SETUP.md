# Cron Configuration for KEV Bot

Add these lines to your crontab to run the bot automatically.

## Setup Instructions

1. Open your crontab editor:
```bash
crontab -e
```

2. Add the following lines:

```bash
# Run KEV Bot daily at 11:00 AM
0 11 * * * cd /Users/mattsatt/Documents/github/KEV-Bot && /Users/mattsatt/Documents/github/KEV-Bot/venv/bin/python kevbot.py >> kevbot.log 2>&1

# Run KEV Bot every hour (for updates)
0 * * * * cd /Users/mattsatt/Documents/github/KEV-Bot && /Users/mattsatt/Documents/github/KEV-Bot/venv/bin/python kevbot.py >> kevbot.log 2>&1
```

3. Save and exit your editor (Ctrl+X in nano, then Y, then Enter)

## What This Does

- **Daily at 11:00 AM**: Full check and alert if new vulnerabilities found
- **Every hour**: Continuous monitoring for updates throughout the day

## Verify It's Working

Check if your cron jobs are active:
```bash
crontab -l
```

Monitor the logs:
```bash
tail -f kevbot.log
```

## Edit or Remove

To modify or remove cron jobs:
```bash
crontab -e
```

Then comment out or delete the lines, save, and exit.
