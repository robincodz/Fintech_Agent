# Terminal Interface Guide

## Overview

The Fintech Intelligence Agent provides a command-line interface for submitting financial intelligence queries and receiving comprehensive reports via email.

## Starting the Application

1. Activate your virtual environment:
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Unix/Linux/macOS
   source venv/bin/activate
   ```

2. Run the application:
   ```bash
   python main.py
   ```

## Using the Interface

### Welcome Screen

When you start the application, you'll see a welcome message explaining:
- What types of queries the system supports
- The workflow steps
- How to exit the program

### Submitting Queries

At the prompt, enter your financial intelligence query:

```
Enter your query (or 'quit' to exit): What are the latest SEC regulations on crypto custody?
```

**Example Queries:**
- "Latest AI regulations in the EU for financial services"
- "SEC enforcement actions on crypto exchanges in 2024"
- "MiCA compliance requirements for stablecoin issuers"
- "Basel III implementation timeline in Singapore"
- "FCA guidance on algorithmic trading"

### Processing

After submitting a query, you'll see a processing message indicating:
- The workflow is running
- Expected time (50-80 seconds)
- Steps being executed

**Note:** The system makes multiple API calls, so please be patient.

### Results

When processing completes, you'll see:

1. **Confidence Score**: A value between 0.0 and 1.0 indicating report reliability
2. **Email Status**: Confirmation that the report was sent to the configured recipient
3. **Human Review Warning** (if applicable): Alerts if manual verification is needed
4. **Summary Statistics**:
   - Query category
   - Jurisdictions analyzed
   - Number of sources
   - Critical alerts count
   - Action items count
5. **Errors** (if any): Any issues encountered during processing

### Example Output

```
======================================================================
  WORKFLOW COMPLETE
======================================================================

✓ Confidence Score: 0.85
✓ Report delivered to: your-email@example.com

📊 Summary:
   • Category: regulatory
   • Jurisdictions: US, EU
   • Sources analyzed: 8
   • Critical alerts: 2
   • Action items: 5

======================================================================
```

### Human Review Warning

If the system detects issues, you'll see a warning:

```
⚠️  WARNING: Human review required!
   This report requires manual verification due to:
   • Low confidence score (0.65 < 0.7)
   • Critical alerts present (2 alert(s))
   • Issues detected during fact-checking:
     - Conflicting dates between sources
     - Unverified claim from single source
```

**When to expect this warning:**
- Confidence score below 0.7
- Critical alerts detected (compliance deadlines, enforcement actions)
- Conflicting information between sources
- Single-source claims without verification

## Exiting the Application

To exit, type any of:
- `quit`
- `exit`
- `q`

Or press `Ctrl+C` to interrupt.

## Troubleshooting

### "API Error" Messages

**Cause:** API keys not configured or rate limits exceeded

**Solution:**
1. Check your `.env` file has valid API keys
2. Verify you haven't exceeded daily rate limits:
   - Gemini API: 1500 requests/day
   - Custom Search API: 100 searches/day
   - SendGrid: 100 emails/day

### "Email Delivery Failed"

**Cause:** SendGrid configuration issue

**Solution:**
1. Verify `SENDGRID_API_KEY` in `.env`
2. Confirm `SENDGRID_FROM_EMAIL` is verified in SendGrid dashboard
3. Check `RECIPIENT_EMAIL` is valid

### Long Processing Times

**Normal:** 50-80 seconds per query

**If longer:**
- Network latency may be affecting API calls
- Content extraction from slow websites
- Check your internet connection

### Empty or Error Results

**Cause:** Query too vague or no relevant sources found

**Solution:**
- Be more specific in your query
- Include jurisdiction (US, EU, UK, etc.)
- Include time range (2024, last month, etc.)
- Specify category (regulatory, crypto, AI/ML, etc.)

## Tips for Better Results

1. **Be Specific**: Include jurisdiction, time range, and specific topics
   - ✓ Good: "SEC crypto custody rules 2024"
   - ✗ Vague: "crypto rules"

2. **Use Official Terms**: Reference regulatory bodies and legislation
   - ✓ Good: "MiCA stablecoin requirements"
   - ✗ Generic: "EU crypto laws"

3. **Specify Time Ranges**: Help narrow the search
   - "last week", "Q1 2024", "this month"

4. **Multiple Jurisdictions**: The system handles cross-border queries
   - "AI regulations in US and EU"

5. **Check Your Email**: The full report is delivered via email, not displayed in terminal

## System Limits

- **Daily Queries**: ~10-20 (limited by Custom Search API)
- **Processing Time**: 50-80 seconds per query
- **Sources per Query**: 5-10 typically analyzed
- **Report Delivery**: Email only (no terminal display of full report)

## Support

For issues or questions:
1. Check the `.env` configuration
2. Review error messages in terminal
3. Check the `errors` list in completion summary
4. Verify API key validity and rate limits

