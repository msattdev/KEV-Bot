#!/usr/bin/env python3
"""
KEV Bot - CISA Known Exploited Vulnerabilities Monitor
Monitors the CISA KEV catalog and sends email alerts for new vulnerabilities.
"""

import os
import json
import smtplib
import requests
import logging
from datetime import datetime
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Set, List, Dict, Any
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('kevbot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class KEVBot:
    """Bot for monitoring CISA Known Exploited Vulnerabilities"""
    
    # CISA KEV API endpoint
    KEV_API_URL = "https://www.cisa.gov/sites/default/files/feeds/json/known_exploited_vulnerabilities.json"
    
    # Local storage for tracking vulnerabilities
    TRACKING_FILE = "tracked_vulns.json"
    
    def __init__(self):
        """Initialize the KEV Bot with email configuration"""
        # Email configuration from environment variables
        self.sender_email = os.getenv("SENDER_EMAIL", "")
        self.sender_password = os.getenv("SENDER_PASSWORD", "")
        self.recipient_email = os.getenv("RECIPIENT_EMAIL", "")
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        
        # Validate email configuration
        if not all([self.sender_email, self.sender_password, self.recipient_email]):
            logger.warning(
                "Email not fully configured. Set SENDER_EMAIL, SENDER_PASSWORD, "
                "and RECIPIENT_EMAIL environment variables to enable email alerts."
            )
        
        # Load previously tracked vulnerabilities
        self.tracked_vulns: Set[str] = self._load_tracked_vulns()
        
    def _load_tracked_vulns(self) -> Set[str]:
        """Load previously tracked vulnerability CVE IDs from local file"""
        if not Path(self.TRACKING_FILE).exists():
            logger.info(f"Creating new tracking file: {self.TRACKING_FILE}")
            return set()
        
        try:
            with open(self.TRACKING_FILE, 'r') as f:
                data = json.load(f)
                logger.info(f"Loaded {len(data)} previously tracked vulnerabilities")
                return set(data.get("tracked_cves", []))
        except Exception as e:
            logger.error(f"Error loading tracked vulnerabilities: {e}")
            return set()
    
    def _save_tracked_vulns(self) -> None:
        """Save currently tracked vulnerability CVE IDs to local file"""
        try:
            with open(self.TRACKING_FILE, 'w') as f:
                json.dump(
                    {
                        "tracked_cves": sorted(list(self.tracked_vulns)),
                        "last_updated": datetime.now().isoformat()
                    },
                    f,
                    indent=2
                )
            logger.debug("Tracked vulnerabilities saved")
        except Exception as e:
            logger.error(f"Error saving tracked vulnerabilities: {e}")
    
    def fetch_kev_vulnerabilities(self) -> List[Dict[str, Any]]:
        """Fetch the latest vulnerabilities from CISA KEV API"""
        try:
            logger.info("Fetching KEV vulnerabilities from CISA...")
            response = requests.get(self.KEV_API_URL, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            vulnerabilities = data.get("vulnerabilities", [])
            logger.info(f"Successfully fetched {len(vulnerabilities)} vulnerabilities")
            return vulnerabilities
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching KEV vulnerabilities: {e}")
            return []
    
    def detect_new_vulnerabilities(self, vulnerabilities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect new vulnerabilities not previously tracked"""
        new_vulns = []
        
        for vuln in vulnerabilities:
            cve_id = vuln.get("cveID", "").strip()
            
            if not cve_id:
                logger.warning("Vulnerability missing CVE ID")
                continue
            
            if cve_id not in self.tracked_vulns:
                new_vulns.append(vuln)
                self.tracked_vulns.add(cve_id)
        
        if new_vulns:
            logger.info(f"Detected {len(new_vulns)} new vulnerabilities")
            self._save_tracked_vulns()
        else:
            logger.info("No new vulnerabilities detected")
        
        return new_vulns
    
    def send_email_alert(self, new_vulns: List[Dict[str, Any]]) -> bool:
        """Send email alert with new vulnerabilities"""
        if not all([self.sender_email, self.sender_password, self.recipient_email]):
            logger.warning("Email configuration incomplete. Cannot send alert.")
            return False
        
        try:
            # Build email content
            msg = MIMEMultipart()
            msg["From"] = self.sender_email
            msg["To"] = self.recipient_email
            msg["Subject"] = f"KEV Alert: {len(new_vulns)} New Vulnerabilities Found"
            
            # Create HTML body
            body = self._format_email_body(new_vulns)
            msg.attach(MIMEText(body, "html"))
            
            # Send email
            logger.info(f"Sending email alert to {self.recipient_email}...")
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            logger.info("Email alert sent successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email alert: {e}")
            return False
    
    def _format_email_body(self, vulns: List[Dict[str, Any]]) -> str:
        """Format vulnerability data as HTML email body"""
        html_rows = ""
        
        for vuln in vulns:
            cve_id = vuln.get("cveID", "N/A")
            vendor = vuln.get("vendorProject", "N/A")
            product = vuln.get("product", "N/A")
            date_added = vuln.get("dateAdded", "N/A")
            short_desc = vuln.get("shortDescription", "N/A")
            due_date = vuln.get("dueDateAdded", "N/A")
            
            html_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>{cve_id}</strong></td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{vendor}</td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{product}</td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{short_desc}</td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{date_added}</td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{due_date}</td>
            </tr>
            """
        
        html = f"""
        <html>
            <body style="font-family: Arial, sans-serif; margin: 20px;">
                <h2 style="color: #d9534f;">⚠️ KEV Alert: {len(vulns)} New Vulnerabilities</h2>
                <p>The following new vulnerabilities have been added to the CISA KEV catalog:</p>
                
                <table style="width: 100%; border-collapse: collapse; background-color: #f5f5f5;">
                    <thead>
                        <tr style="background-color: #333; color: white;">
                            <th style="padding: 12px; text-align: left;">CVE ID</th>
                            <th style="padding: 12px; text-align: left;">Vendor</th>
                            <th style="padding: 12px; text-align: left;">Product</th>
                            <th style="padding: 12px; text-align: left;">Description</th>
                            <th style="padding: 12px; text-align: left;">Date Added</th>
                            <th style="padding: 12px; text-align: left;">Due Date</th>
                        </tr>
                    </thead>
                    <tbody>
                        {html_rows}
                    </tbody>
                </table>
                
                <p style="margin-top: 20px; color: #666; font-size: 12px;">
                    <strong>Note:</strong> The "Due Date" is the deadline for Federal agencies to patch vulnerabilities.<br>
                    View more details: <a href="https://www.cisa.gov/known-exploited-vulnerabilities-catalog">CISA KEV Catalog</a>
                </p>
            </body>
        </html>
        """
        
        return html
    
    def run(self) -> None:
        """Main bot execution loop"""
        logger.info("=" * 60)
        logger.info("KEV Bot starting...")
        logger.info("=" * 60)
        
        # Fetch vulnerabilities
        vulnerabilities = self.fetch_kev_vulnerabilities()
        
        if not vulnerabilities:
            logger.warning("No vulnerabilities retrieved")
            return
        
        # Detect new vulnerabilities
        new_vulns = self.detect_new_vulnerabilities(vulnerabilities)
        
        # Send alert if new vulnerabilities found
        if new_vulns:
            logger.info(f"Found {len(new_vulns)} new vulnerabilities!")
            for vuln in new_vulns:
                logger.info(f"  - {vuln.get('cveID')}: {vuln.get('shortDescription')[:60]}...")
            
            # Send email alert
            self.send_email_alert(new_vulns)
        
        logger.info("=" * 60)
        logger.info("KEV Bot execution complete")
        logger.info("=" * 60)


def main():
    """Main entry point"""
    bot = KEVBot()
    bot.run()


if __name__ == "__main__":
    main()
