# Email Notifications Setup Guide

## Overview
The AI Task Manager now includes automated email notifications that are sent to team members when:
- 📧 New tasks are assigned to them
- 📧 Task status changes (submitted, completed, etc.)
- 📧 Task updates occur

## Setup Instructions

### 1. Install Dependencies
The Flask-Mail package has been added to requirements.txt and should be installed automatically:
```bash
pip install -r requirements.txt
```

### 2. Configure Email Settings
Add the following email configuration to your `.env` file:

```bash
# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
MAIL_DEFAULT_SENDER=your_email@gmail.com
```

### 3. Gmail Setup (Recommended)

For Gmail, you'll need to:

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate an App Password**:
   - Go to Google Account Settings > Security
   - Under "2-Step Verification", click on "App passwords"
   - Generate a new app password for "Mail"
   - Use this app password in the `MAIL_PASSWORD` field

### 4. Alternative Email Providers

#### Outlook/Hotmail
```bash
MAIL_SERVER=smtp-mail.outlook.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@outlook.com
MAIL_PASSWORD=your_password
```

#### Yahoo Mail
```bash
MAIL_SERVER=smtp.mail.yahoo.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@yahoo.com
MAIL_PASSWORD=your_app_password
```

## Email Notification Features

### 1. Task Assignment Notifications
- **Triggered**: When a new task is assigned to a team member
- **Recipients**: Assigned team member
- **Content**: Task details, priority, due date, assigned by

### 2. Task Status Update Notifications
- **Triggered**: When task status changes (pending → in progress → submitted → completed)
- **Recipients**: Task creator (leader)
- **Content**: New status, updated by, task details

### 3. Task Submission Notifications
- **Triggered**: When a team member submits a completed task
- **Recipients**: Task creator (leader)
- **Content**: Submission details, completion notes

## Email Templates

The system includes professionally designed HTML email templates with:
- 🎨 Modern, responsive design
- 🎯 Clear task information display
- 🏷️ Priority and status indicators
- 📱 Mobile-friendly layout
- 🔗 Direct links to task details

## Testing Email Configuration

To test if email is working correctly:

1. Create a new task as a leader
2. The system will automatically assign it to team members
3. Check the assigned member's email inbox
4. Change task status and check leader's email

## Troubleshooting

### Common Issues:

1. **"Authentication failed"**
   - Ensure you're using an app password (not your regular password)
   - Check that 2FA is enabled for Gmail

2. **"Connection refused"**
   - Verify MAIL_SERVER and MAIL_PORT settings
   - Check if your network/firewall blocks SMTP

3. **No emails sent**
   - Check console for error messages
   - Ensure MAIL_USERNAME is configured
   - Verify recipient email addresses are correct

### Debug Mode
The system will print debug messages to the console if email configuration is missing or if sending fails.

## Security Notes

- **Never commit** your actual email credentials to version control
- Use **app passwords** instead of regular passwords
- Consider using **environment-specific** email settings for development vs production
- For production, consider using dedicated email services like SendGrid or AWS SES

## Customization

Email templates can be customized by modifying the HTML content in the email notification functions in `app.py`:
- `send_task_assignment_notification()`
- `send_task_status_notification()`

The templates support dynamic content and can be styled to match your organization's branding.
