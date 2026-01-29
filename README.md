# KEV-Bot 🤖

A Python bot that monitors the CISA Known Exploited Vulnerabilities (KEV) catalog and sends email alerts whenever new vulnerabilities are added.

## Features

✅ **Automatic Monitoring** - Fetches latest vulnerabilities from CISA KEV API  
✅ **New Vulnerability Detection** - Tracks previously seen vulnerabilities to identify new ones  
✅ **Email Alerts** - Sends formatted email notifications with vulnerability details  
✅ **Local Tracking** - Maintains persistent record of seen vulnerabilities  
✅ **Comprehensive Logging** - Full execution logs for debugging and monitoring  
✅ **Easy Scheduling** - Simple cron setup for automated runs  

## Installation

### 1. Clone the Repository
```bash
cd ~/Documents/github/KEV-Bot
```

### 2. Run Setup Script
```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create a Python virtual environment
- Install required dependencies
- Generate a `.env` file template

### 3. Configure Email Credentials

Edit the `.env` file with your email settings:
```bash
nano .env
```

#### Using Gmail (Recommended)

1. Enable 2-Factor Authentication on your Google Account
2. Generate an App Password:
   - Go to [Google Account Security](https://myaccount.google.com/security)
   - Select "App passwords" under "2-Step Verification"
   - Choose "Mail" and "Other (custom name)"
   - Google will generate a 16-character password
3. Add to `.env`:
```
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-16-char-app-password
RECIPIENT_EMAIL=your-email@gmail.com
```

#### Using Other Email Providers
Update `.env` with your provider's SMTP settings:
```
SENDER_EMAIL=your-email@provider.com
SENDER_PASSWORD=your-password
RECIPIENT_EMAIL=your-email@provider.com
SMTP_SERVER=smtp.provider.com
SMTP_PORT=587
```

## Usage

### Run Manually
```bash
source venv/bin/activate
python kevbot.py
```

### Schedule with Cron (Automated)

1. Open your crontab editor:
```bash
crontab -e
```

2. Add one of these lines (choose your preferred frequency):

**Daily at 8:00 AM:**
```bash
0 8 * * * cd /Users/mattsatt/Documents/github/KEV-Bot && venv/bin/python kevbot.py >> kevbot.log 2>&1
```

**Every 6 hours:**
```bash
0 */6 * * * cd /Users/mattsatt/Documents/github/KEV-Bot && venv/bin/python kevbot.py >> kevbot.log 2>&1
```

**Every hour:**
```bash
0 * * * * cd /Users/mattsatt/Documents/github/KEV-Bot && venv/bin/python kevbot.py >> kevbot.log 2>&1
```

See [CRON_SETUP.md](CRON_SETUP.md) for more details.

## How It Works

1. **Fetch Data**: Connects to CISA's KEV API and retrieves the latest vulnerability data
2. **Track Changes**: Compares new vulnerabilities against `tracked_vulns.json`
3. **Detect New**: Identifies any CVEs not previously seen
4. **Send Alert**: Formats and emails a formatted HTML table with new vulnerability details
5. **Update Log**: Saves the new CVE IDs locally for future comparisons

## Files

- `kevbot.py` - Main bot script
- `requirements.txt` - Python dependencies
- `tracked_vulns.json` - Persistent storage of seen vulnerabilities (auto-generated)
- `kevbot.log` - Execution logs (auto-generated)
- `.env` - Email configuration (create from `.env.example`)
- `setup.sh` - Automated setup script

## Email Alert Example

The bot sends a formatted HTML email containing:
- Number of new vulnerabilities found
- CVE ID for each vulnerability
- Vendor and product information
- Short description of the vulnerability
- Date added to KEV catalog
- Federal patch deadline (if applicable)

## Troubleshooting

### "Email configuration incomplete" Warning
- Ensure `.env` file exists with valid `SENDER_EMAIL`, `SENDER_PASSWORD`, and `RECIPIENT_EMAIL`
- The bot will still run but won't send alerts

### "Error fetching KEV vulnerabilities"
- Check your internet connection
- Verify CISA's API is accessible at: https://www.cisa.gov/sites/default/files/feeds/json/known_exploited_vulnerabilities.json

### "Error sending email alert"
- Verify email credentials are correct
- For Gmail: Ensure you're using an App Password, not your regular password
- Check SMTP server settings for your email provider
- Some providers may block automated emails (check account security settings)

### View Logs
```bash
tail -f kevbot.log
```

## Dependencies

- `requests` - For HTTP requests to CISA API
- `python-dotenv` - For environment variable management
- Python 3.7+

## License

MIT

## Support

For issues with the bot, check the logs in `kevbot.log` for detailed error messages.
