# Reminder Application for Enterprise and Architecture Team

## Project Overview
This application's purpose is to provide a monitoring window for the Enterprise and Architecture Team of your enterprise, regarding the lifecycle of your applications that are fetched from LeanIX.

When an application's lifecycle comes to its end, the product owner is not always aware of that soon enough, as well as the product owners of the applications that directly depend on (or are the consumers of) said application. It may be due to a sick leave, time off taken, or any reason that made them unable to work.

The reminder application will send an email to the application's product owner to notify them of the remaining time of their lifecycle and ask them to take action and contact the consumers. It will also send an email to the product owners that have a direct dependency to notify them of the expected due date of their Provider Application's end of lifecycle.

A color code has also been created to help identify the time left before the end of an application's lifecycle:

- **6 months before:** White
- **3 months before:** Light Blue
- **2 months before:** Turquoise
- **1 month before:** Blue
- **2 weeks before:** Green
- **7 days before:** Yellow
- **3 days before:** Orange
- **1 day before:** Red

Along with the reminders, a PDF report file can be generated directly from the monitoring application to have proof that the reminders have been successfully sent to the rightful receivers.

## Preview / Screenshots
### Empty Reminder Window
![Empty Reminder Window](assets/images/EmptyReminderWindow.png)

### Audit Logs
![Audit Logs](assets/images/AuditLogs.png)

### Report File
![Report File](assets/images/ReportFile.png)

## Project Structure
```text
📁static
    📁css
        📄style_reminder_application.css
    📁js
        📄reminder_application.js
        📄reminder_application_en.js
📁templates
    📄reminder_application.html
    📄reminder_application_en.html
📄app.py
📄mock_leanix_data.json
🔐.env (only the example version should be pushed to GitHub)
📄README.md
```
## Installation and Configuration

### Need to have
1.Python 3.10+

2.Required Python libraries:

    flask (web server and API routes)
    python-dotenv (loading environment variables from .env)
    reportlab (PDF report generation)
    Built-in Python modules used: smtplib, email.message, json, datetime, os

3.An SMTP Email Account:

    If using Gmail (default configuration in app.py):
        Enable 2-Step Verification on your Google Account.
        Generate a 16-character App Password (do not use your regular Gmail password).
        Official documentation: Sign in with App Passwords (Google Account Help)
        SMTP settings used: smtp.gmail.com on port 587 (TLS).
    If using Outlook / Microsoft 365:
        Update SMTP_HOST to smtp.office365.com (port 587, TLS) in app.py and authenticate with an App Password or OAuth2 depending on your tenant's security policy.
        Official documentation: POP, IMAP, and SMTP settings for Outlook.com (Microsoft Support)
    If using another mail provider or an internal enterprise SMTP server:
        Update SMTP_HOST, SMTP_PORT, and TLS/authentication settings in app.py according to your provider's documentation or your IT team's internal relay policy.
    For offline / safe local testing (optional):
        Set SIMULATION_MODE = True in app.py to test the entire workflow and audit logs without sending any real emails.



### Installation Steps
1.Clone the repository:
git clone [https://github.com/LorisLefevre/ReminderApplication_Monitoring.git)
```bash      
cd Reminder_Application_Lifecycle_For_EnterpriseandArchitectureTeam_Test
```
2.Create and activate a virtual environment (recommended):
Windows:

    python -m venv venv
    venv\Scripts\activate
macOS / Linux:

    python3 -m venv venv
    source venv/bin/activate
3.Install the required dependencies:

    pip install flask python-dotenv reportlab

### Environment Variables (.env)
Create a .env file at the root of the project and fill in the following variables:

```env
SENDER_EMAIL=your.address@gmail.com
APP_PASSWORD=xxxx xxxx xxxx xxxx
```

## Usage
Start the Flask Server:
python app.py

2.Open your browser at the local address displayed in the terminal (e.g., http://127.0.0.1:5000).

3.Execute a reminder, generate a report file and download it to see if it works.

## Security
All data present on the test application are fake. No real user data have been used during the tests.

Note: This POC runs locally for demonstration and testing purposes. In a production enterprise environment, it should be deployed behind the company's internal HTTPS reverse proxy and connected to the internal SMTP relay (or corporate email API) and SSO.

## License
Personal project developed by Loris Lefèvre. All rights reserved.