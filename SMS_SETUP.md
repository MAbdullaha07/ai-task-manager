# SMS Text Notifications Setup Guide

## Overview
The AI Task Manager now includes SMS/text message notifications alongside email notifications. Team members will receive instant text messages when:
- 📱 New tasks are assigned to them
- 📱 Task status changes occur
- 📱 Important updates happen

## Features Added

### 1. **Dual Notification System**
- **Email + SMS**: Users receive both email and text notifications
- **Instant delivery**: SMS provides immediate alerts
- **Mobile-friendly**: Perfect for on-the-go team members

### 2. **Smart Phone Number Handling**
- **Automatic formatting**: Handles various phone number formats
- **International support**: Supports country codes
- **US default**: Automatically adds +1 for US numbers without country code

### 3. **Concise Message Format**
- **Emoji indicators**: 🎯 for assignments, 📋 for updates
- **Essential info only**: Task name, priority, due date, and action needed
- **Character-optimized**: Keeps messages under SMS limits

## Twilio Setup Instructions

### 1. **Create Twilio Account**
1. Go to [twilio.com](https://www.twilio.com)
2. Sign up for a free account
3. Verify your email and phone number

### 2. **Get Twilio Credentials**
1. From Twilio Console Dashboard:
   - Copy your **Account SID**
   - Copy your **Auth Token**
2. Get a Twilio phone number:
   - Go to Phone Numbers → Manage → Buy a number
   - Choose a number in your region
   - Copy the phone number (format: +1234567890)

### 3. **Configure Environment Variables**
Add to your `.env` file:
```bash
# SMS Configuration (Twilio)
TWILIO_ACCOUNT_SID=your_account_sid_here
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

### 4. **Pricing Information**
- **Free Trial**: $15.50 in free credits
- **SMS Cost**: ~$0.0075 per message (US)
- **Phone Number**: ~$1/month rental

## User Registration Updates

### New Phone Number Field
- **Optional field** during registration
- **Helpful placeholder**: Shows format example
- **SMS icon indicator**: 📱 clearly shows it's for notifications
- **Format flexible**: Accepts various formats

### Supported Phone Formats
```
+1 (555) 123-4567
+15551234567
(555) 123-4567
555-123-4567
5551234567
```

## SMS Message Examples

### Task Assignment
```
🎯 AI Task Manager: New task assigned!

Task: Create User Dashboard
Priority: High
Due: 01/15/2024
From: john_doe

Log in to view details and start working.
```

### Status Update
```
📋 AI Task Manager: Task update!

Task: Create User Dashboard
Status: Submitted
By: jane_smith
Due: 01/15/2024

Log in to view details.
```

## Testing SMS Notifications

### 1. **Test with Twilio Console**
- Use Twilio Console → Programmable Messaging → Try it out
- Send a test message to verify your setup

### 2. **Test with Application**
1. Register a new user with your phone number
2. Create a task and assign it to that user
3. Check your phone for the SMS notification

### 3. **Verify Logs**
- Check console output for SMS sending confirmations
- Look for error messages if SMS fails

## Error Handling & Debugging

### Common Issues

1. **"SMS not configured"**
   - Check TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in .env
   - Ensure TWILIO_PHONE_NUMBER is set correctly

2. **"Authentication Error"**
   - Verify Account SID and Auth Token are correct
   - Check for extra spaces or incorrect characters

3. **"Invalid Phone Number"**
   - Ensure phone number includes country code
   - Use format: +1234567890 (no spaces or dashes in .env)

4. **"Unverified Number" (Trial Account)**
   - Twilio trial accounts can only send to verified numbers
   - Verify recipient numbers in Twilio Console
   - Upgrade to paid account for unrestricted sending

### Debug Output
The system logs SMS sending attempts:
```
SMS sent successfully to +1234567890
Failed to send SMS to +1234567890: [Error details]
```

## Security & Best Practices

### 1. **Environment Variables**
- Never commit Twilio credentials to version control
- Use strong, unique Auth Tokens
- Rotate credentials periodically

### 2. **Phone Number Privacy**
- Phone numbers are stored securely in database
- Optional field - users can opt out
- Used only for notifications

### 3. **Rate Limiting**
- Twilio has built-in rate limiting
- Consider implementing app-level limits for high-volume usage
- Monitor usage in Twilio Console

## International Support

### Supported Countries
- **US/Canada**: +1
- **UK**: +44
- **Australia**: +61
- **And many more** - check Twilio's country support

### Country Code Examples
```bash
# US/Canada
TWILIO_PHONE_NUMBER=+15551234567

# UK
TWILIO_PHONE_NUMBER=+441234567890

# Australia
TWILIO_PHONE_NUMBER=+61412345678
```

## Advanced Configuration

### Message Templates
Customize SMS templates in `app.py`:
- `send_task_assignment_sms()` - Task assignment messages
- `send_task_status_sms()` - Status update messages

### Custom Logic
Add custom SMS logic for:
- Different message types
- Priority-based notifications
- Time-zone aware sending
- Quiet hours support

## Cost Management

### Monitoring Usage
- Check Twilio Console → Usage
- Set up usage alerts
- Monitor monthly spending

### Optimization Tips
- Combine multiple updates into single messages when possible
- Allow users to opt-in/out of SMS notifications
- Implement notification preferences (email only, SMS only, both)

## Troubleshooting Checklist

✅ **Environment Variables Set**
- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN  
- TWILIO_PHONE_NUMBER

✅ **Phone Number Format**
- Includes country code (+1 for US)
- No spaces or special characters in .env
- Valid format in user registration

✅ **Twilio Account**
- Account is active
- Has available balance/credits
- Phone number is active

✅ **User Data**
- User has phone number in database
- Phone number is properly formatted
- User exists and is active

The SMS feature is now fully integrated and ready to provide instant notifications to your team members!
