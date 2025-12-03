"""
Tests for error handling and logging utilities.

This module tests the error handling utilities in utils/__init__.py including
log_error, retry_with_backoff, and retry limit enforcement.

Requirements: 10.1, 10.2, 10.3, 10.4, 10.5
"""

import time
from utils import (
    log_error,
    retry_with_backoff,
    enforce_retry_limit,
    increment_retry_count
)


def test_log_error_structure():
    """
    Test that log_error creates properly structured error entries.
    
    Validates: Requirement 10.1 - Log errors with timestamp and context
    """
    error = ValueError("Test error message")
    context = {'operation': 'test_operation', 'param': 'test_param'}
    agent_name = 'test_agent'
    
    error_entry = log_error(error, context, agent_name)
    
    # Verify structure
    assert 'timestamp' in error_entry, "Error entry should have timestamp"
    assert 'error_type' in error_entry, "Error entry should have error_type"
    assert 'error_message' in error_entry, "Error entry should have error_message"
    assert 'context' in error_entry, "Error entry should have context"
    assert 'agent' in error_entry, "Error entry should have agent"
    
    # Verify content
    assert error_entry['error_type'] == 'ValueError'
    assert error_entry['error_message'] == 'Test error message'
    assert error_entry['context'] == context
    assert error_entry['agent'] == agent_name
    
    print("✓ log_error structure test passed")


def test_log_error_without_agent():
    """
    Test that log_error works without agent name.
    
    Validates: Requirement 10.1
    """
    error = RuntimeError("Another test error")
    context = {'key': 'value'}
    
    error_entry = log_error(error, context)
    
    # Verify structure
    assert 'timestamp' in error_entry
    assert 'error_type' in error_entry
    assert 'error_message' in error_entry
    assert 'context' in error_entry
    assert 'agent' not in error_entry, "Agent should not be present when not provided"
    
    print("✓ log_error without agent test passed")


def test_retry_with_backoff_success():
    """
    Test retry_with_backoff with successful function.
    
    Validates: Requirement 10.2 - Retry operations
    """
    call_count = [0]
    
    def successful_function():
        call_count[0] += 1
        return "success"
    
    retry_func = retry_with_backoff(successful_function, max_retries=3)
    result = retry_func()
    
    assert result == "success"
    assert call_count[0] == 1, "Should only call once on success"
    
    print("✓ retry_with_backoff success test passed")


def test_retry_with_backoff_eventual_success():
    """
    Test retry_with_backoff with function that fails then succeeds.
    
    Validates: Requirement 10.2 - Retry operations with exponential backoff
    """
    call_count = [0]
    
    def eventually_successful():
        call_count[0] += 1
        if call_count[0] < 3:
            raise ValueError("Temporary failure")
        return "success"
    
    retry_func = retry_with_backoff(
        eventually_successful,
        max_retries=3,
        backoff_factor=0.1  # Small backoff for testing
    )
    
    start_time = time.time()
    result = retry_func()
    elapsed = time.time() - start_time
    
    assert result == "success"
    assert call_count[0] == 3, "Should call 3 times before success"
    # Should have waited: 0.1^0 + 0.1^1 = 0.1 seconds minimum
    assert elapsed >= 0.1, "Should have applied backoff"
    
    print("✓ retry_with_backoff eventual success test passed")


def test_retry_with_backoff_max_retries():
    """
    Test retry_with_backoff respects max retry limit.
    
    Validates: Requirement 10.3 - Enforce retry limit (max 3 retries)
    """
    call_count = [0]
    
    def always_fails():
        call_count[0] += 1
        raise ValueError("Always fails")
    
    retry_func = retry_with_backoff(
        always_fails,
        max_retries=3,
        backoff_factor=0.1
    )
    
    try:
        retry_func()
        assert False, "Should have raised exception"
    except ValueError as e:
        assert str(e) == "Always fails"
        assert call_count[0] == 3, "Should call exactly max_retries times"
    
    print("✓ retry_with_backoff max retries test passed")


def test_retry_with_backoff_callback():
    """
    Test retry_with_backoff calls on_retry callback.
    
    Validates: Requirement 10.2
    """
    call_count = [0]
    retry_attempts = []
    
    def failing_function():
        call_count[0] += 1
        if call_count[0] < 2:
            raise ValueError("Fail once")
        return "success"
    
    def on_retry_callback(attempt, error):
        retry_attempts.append(attempt)
    
    retry_func = retry_with_backoff(
        failing_function,
        max_retries=3,
        backoff_factor=0.1,
        on_retry=on_retry_callback
    )
    
    result = retry_func()
    
    assert result == "success"
    assert len(retry_attempts) == 1, "Should have one retry"
    assert retry_attempts[0] == 1, "First retry should be attempt 1"
    
    print("✓ retry_with_backoff callback test passed")


def test_enforce_retry_limit_allows_retry():
    """
    Test enforce_retry_limit allows retries when under limit.
    
    Validates: Requirement 10.3
    """
    state = {'retry_count': 0}
    
    assert enforce_retry_limit(state, max_retries=3) == True
    
    state['retry_count'] = 1
    assert enforce_retry_limit(state, max_retries=3) == True
    
    state['retry_count'] = 2
    assert enforce_retry_limit(state, max_retries=3) == True
    
    print("✓ enforce_retry_limit allows retry test passed")


def test_enforce_retry_limit_blocks_retry():
    """
    Test enforce_retry_limit blocks retries when at limit.
    
    Validates: Requirement 10.3 - Enforce retry limit
    """
    state = {'retry_count': 3}
    
    assert enforce_retry_limit(state, max_retries=3) == False
    
    state['retry_count'] = 4
    assert enforce_retry_limit(state, max_retries=3) == False
    
    print("✓ enforce_retry_limit blocks retry test passed")


def test_increment_retry_count():
    """
    Test increment_retry_count properly increments counter.
    
    Validates: Requirement 10.2
    """
    state = {}
    
    increment_retry_count(state)
    assert state['retry_count'] == 1
    
    increment_retry_count(state)
    assert state['retry_count'] == 2
    
    increment_retry_count(state)
    assert state['retry_count'] == 3
    
    print("✓ increment_retry_count test passed")


def test_retry_with_specific_exceptions():
    """
    Test retry_with_backoff only catches specified exceptions.
    
    Validates: Requirement 10.2, 10.4
    """
    call_count = [0]
    
    def raises_type_error():
        call_count[0] += 1
        raise TypeError("Type error")
    
    # Only catch ValueError, not TypeError
    retry_func = retry_with_backoff(
        raises_type_error,
        max_retries=3,
        backoff_factor=0.1,
        exceptions=(ValueError,)
    )
    
    try:
        retry_func()
        assert False, "Should have raised TypeError"
    except TypeError:
        # Should not retry for TypeError
        assert call_count[0] == 1, "Should only call once (no retries for TypeError)"
    
    print("✓ retry_with_backoff specific exceptions test passed")


if __name__ == '__main__':
    test_log_error_structure()
    test_log_error_without_agent()
    test_retry_with_backoff_success()
    test_retry_with_backoff_eventual_success()
    test_retry_with_backoff_max_retries()
    test_retry_with_backoff_callback()
    test_enforce_retry_limit_allows_retry()
    test_enforce_retry_limit_blocks_retry()
    test_increment_retry_count()
    test_retry_with_specific_exceptions()
    
    print("\n✅ All error handling tests passed!")
