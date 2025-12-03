# Error Handling and Logging Implementation

## Overview

This document summarizes the implementation of comprehensive error handling and logging utilities for the Fintech Intelligence Agent, completing Task 14 from the implementation plan.

## Requirements Addressed

- **10.1**: Log errors with timestamp and context
- **10.2**: Retry operations with exponential backoff when retry_count < 3
- **10.3**: Enforce retry limit (max 3 retries)
- **10.4**: Handle errors gracefully and continue with available data
- **10.5**: Implement comprehensive error handling across all agents

## Implementation Details

### 1. Core Utilities (`utils/__init__.py`)

#### `log_error(error, context, agent_name=None)`
Creates structured error log entries with:
- ISO timestamp
- Error type and message
- Agent name (optional)
- Contextual information
- Automatic logging to standard logging system

**Example:**
```python
error_entry = log_error(
    ValueError('Invalid input'),
    context={'operation': 'parse_query', 'input': query},
    agent_name='query_understanding'
)
state['errors'].append(error_entry)
```

#### `retry_with_backoff(func, max_retries=3, backoff_factor=2, exceptions=(Exception,), on_retry=None)`
Decorator/wrapper that implements retry logic with exponential backoff:
- Configurable max retries (default: 3)
- Exponential backoff: wait time = backoff_factor^attempt seconds
- Selective exception catching
- Optional callback on each retry attempt

**Example:**
```python
@retry_with_backoff(max_retries=3, backoff_factor=2)
def call_api():
    return api.fetch_data()

# Or as a wrapper
retry_func = retry_with_backoff(api_call, max_retries=3)
result = retry_func()
```

#### `safe_agent_execution(agent_name)`
Decorator for agent functions providing standardized error handling:
- Catches and logs all exceptions
- Records errors in state object
- Allows workflow to continue gracefully

**Example:**
```python
@safe_agent_execution('content_extraction')
def content_extraction_agent(state):
    # Agent implementation
    return state
```

#### `enforce_retry_limit(state, max_retries=3)`
Checks if retry limit has been reached:
- Returns True if more retries allowed
- Returns False if limit reached

#### `increment_retry_count(state)`
Safely increments the retry counter in state.

### 2. Agent Updates

All agents have been updated to use the new error handling utilities:

#### Query Understanding Agent
- Uses `log_error` for structured error logging
- Uses `retry_with_backoff` for Gemini API calls
- Tracks retry attempts with callbacks

#### Search Execution Agent
- Logs API credential errors with context
- Logs individual search failures while continuing with remaining queries
- Graceful degradation on partial failures

#### Content Extraction Agent
- Uses `retry_with_backoff` for Gemini API calls
- Logs extraction failures with URL context
- Continues processing remaining URLs on individual failures

#### Intelligence Analysis Agent
- Uses `retry_with_backoff` for Gemini API calls
- Falls back to rule-based analysis on API failures
- Logs analysis errors with context

#### Report Generation Agent
- Uses `retry_with_backoff` for Gemini API calls
- Falls back to template-based report generation on API failures
- Validates report structure before accepting

#### Email Delivery Agent
- Logs delivery failures with context
- Tracks email_sent status properly

### 3. Error Structure

All errors now follow a consistent structure:
```python
{
    'timestamp': '2024-01-15T10:30:45.123456',  # ISO format
    'error_type': 'ValueError',
    'error_message': 'Detailed error message',
    'context': {
        'operation': 'specific_operation',
        'additional_info': 'relevant context'
    },
    'agent': 'agent_name'  # Optional
}
```

### 4. Retry Behavior

The retry logic implements exponential backoff:
- **Attempt 1**: Immediate execution
- **Attempt 2**: Wait 2^0 = 1 second (with backoff_factor=2)
- **Attempt 3**: Wait 2^1 = 2 seconds
- **After 3 attempts**: Raise exception or use fallback

### 5. Testing

Created comprehensive test suite (`tests/test_error_handling.py`) with 10 tests covering:
- Error log structure validation
- Retry with immediate success
- Retry with eventual success
- Retry limit enforcement
- Callback functionality
- Retry count tracking
- Specific exception handling

**Test Results**: All 66 tests pass (56 original + 10 new)

## Benefits

1. **Consistency**: All agents use the same error handling patterns
2. **Observability**: Structured error logs with timestamps and context
3. **Resilience**: Automatic retry with exponential backoff for transient failures
4. **Graceful Degradation**: Agents continue with available data on partial failures
5. **Debugging**: Rich context in error logs aids troubleshooting
6. **Maintainability**: Centralized error handling logic

## Usage Examples

### Basic Error Logging
```python
try:
    risky_operation()
except Exception as e:
    error_entry = log_error(e, {'url': url}, 'my_agent')
    state['errors'].append(error_entry)
```

### Retry with Backoff
```python
def call_api():
    response = api.fetch()
    return response

def on_retry(attempt, error):
    increment_retry_count(state)

retry_func = retry_with_backoff(
    call_api,
    max_retries=3,
    backoff_factor=2,
    on_retry=on_retry
)

result = retry_func()
```

### Check Retry Limit
```python
if enforce_retry_limit(state, max_retries=3):
    # Attempt retry
    increment_retry_count(state)
    retry_operation()
else:
    # Use fallback or proceed with available data
    use_fallback()
```

## Configuration

Error handling behavior can be configured via `config/fintech_config.py`:
- `MAX_RETRIES`: Maximum retry attempts (default: 3)
- `BACKOFF_FACTOR`: Exponential backoff base (default: 2)

## Logging Configuration

Logging is configured in `utils/__init__.py`:
- Level: INFO
- Format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`
- Output: Standard output (can be redirected to file)

## Future Enhancements

Potential improvements for future iterations:
1. Add structured logging to external services (e.g., CloudWatch, Datadog)
2. Implement circuit breaker pattern for repeated failures
3. Add error rate monitoring and alerting
4. Create error dashboards for operational visibility
5. Implement error categorization and prioritization
