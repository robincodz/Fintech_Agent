# Quick Start Guide: Email Delivery

## Setup

1. **Configure SendGrid API Key**
   
   Add to your `.env` file:
   ```
   SENDGRID_API_KEY=your_api_key_here
   SENDGRID_FROM_EMAIL=your_email@example.com
   SENDGRID_FROM_NAME=Fintech Intelligence Agent
   RECIPIENT_EMAIL=recipient@example.com
   ```

2. **Install Dependencies**
   
   SendGrid is already in `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### In LangGraph Workflow

```python
from agents.email_delivery import email_delivery_agent

# After report generation
state = email_delivery_agent(state)

if state['email_sent']:
    print("✅ Email sent successfully!")
else:
    print("❌ Email delivery failed")
    print(state['errors'])
```

### Standalone Usage

```python
from utils.email_sender import send_email_report

result = send_email_report(
    report="# Your Report\n\nContent here...",
    category="regulatory",
    confidence_score=0.85,
    critical_alerts_count=2,
    total_sources=5,
    tier1_sources=3
)

print(result['message'])
```

## Testing

```bash
# Run email delivery tests
python -m pytest tests/test_email_delivery.py -v

# Run email sender tests
python -m pytest tests/test_email_sender_unit.py -v

# Run demo
python demo_email_delivery.py
```

## Email Format

### Subject
```
Financial Intelligence Alert - {Category} - {Date}
```

### Content
- 📊 Executive Summary
- 🚨 Critical Alerts Count
- 📋 Action Items
- 📄 Full Report
- 📈 Metadata (Confidence Score, Sources)

## Troubleshooting

### Email Not Sending

1. **Check API Key**
   ```bash
   echo $SENDGRID_API_KEY
   ```

2. **Verify Sender Email**
   - Must be verified in SendGrid dashboard
   - Check sender authentication settings

3. **Check Logs**
   ```python
   if not state['email_sent']:
       for error in state['errors']:
           print(error)
   ```

### Common Errors

| Error | Solution |
|-------|----------|
| `API key not configured` | Add `SENDGRID_API_KEY` to `.env` |
| `Sender email not configured` | Add `SENDGRID_FROM_EMAIL` to `.env` |
| `Recipient email not configured` | Add `RECIPIENT_EMAIL` to `.env` |
| `SendGrid API error: Invalid API key` | Verify API key in SendGrid dashboard |
| `SendGrid API error: 403` | Verify sender email in SendGrid |

## Features

✅ HTML and plain text formats
✅ Professional email template
✅ Responsive design
✅ Confidence score visualization
✅ Error handling
✅ Comprehensive logging
✅ State management integration

## Requirements Met

- ✅ 9.1: Format report for email (HTML and plain text)
- ✅ 9.2: Subject line with category and date
- ✅ 9.3: Include summary, alerts, actions, report
- ✅ 9.4: Footer with confidence and source counts
- ✅ 9.5: SendGrid API integration with error handling
- ✅ 9.6: Update email_sent status

## Next Steps

After email delivery is working:
1. Integrate into full LangGraph workflow
2. Test end-to-end with real queries
3. Monitor SendGrid usage (100 emails/day free tier)
4. Consider adding email templates for different categories
