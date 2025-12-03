"""
Utility modules for the Fintech Intelligence Agent.

This package contains helper utilities for external API interactions,
content fetching, and error handling.
"""

import time
import logging
from datetime import datetime
from typing import Callable, Any, Dict, Optional, TypeVar
from functools import wraps

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

T = TypeVar('T')


def log_error(
    error: Exception,
    context: Dict[str, Any],
    agent_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Log an error with timestamp and context information.
    
    This function creates a structured error log entry that includes:
    - ISO timestamp
    - Error type and message
    - Agent name (if provided)
    - Additional context information
    
    Args:
        error: The exception that occurred
        context: Dictionary containing contextual information about the error
        agent_name: Optional name of the agent where the error occurred
        
    Returns:
        Dictionary containing the structured error log entry
        
    Requirements:
        - 10.1: Log errors with timestamp and context
        
    Example:
        >>> try:
        ...     risky_operation()
        ... except Exception as e:
        ...     error_entry = log_error(e, {'operation': 'fetch_content', 'url': url}, 'content_extraction')
        ...     state['errors'].append(error_entry)
    """
    timestamp = datetime.now().isoformat()
    
    error_entry = {
        'timestamp': timestamp,
        'error_type': type(error).__name__,
        'error_message': str(error),
        'context': context
    }
    
    if agent_name:
        error_entry['agent'] = agent_name
    
    # Log to standard logging system
    log_message = f"Error in {agent_name or 'unknown'}: {type(error).__name__} - {str(error)}"
    if context:
        log_message += f" | Context: {context}"
    
    logger.error(log_message)
    
    return error_entry


def retry_with_backoff(
    func: Callable[..., T],
    max_retries: int = 3,
    backoff_factor: int = 2,
    exceptions: tuple = (Exception,),
    on_retry: Optional[Callable[[int, Exception], None]] = None
) -> Callable[..., T]:
    """
    Decorator that retries a function with exponential backoff on failure.
    
    This decorator implements retry logic with exponential backoff for handling
    transient failures in API calls and network operations. The wait time between
    retries increases exponentially: backoff_factor^attempt seconds.
    
    Args:
        func: The function to wrap with retry logic
        max_retries: Maximum number of retry attempts (default: 3)
        backoff_factor: Base for exponential backoff calculation (default: 2)
        exceptions: Tuple of exception types to catch and retry (default: all exceptions)
        on_retry: Optional callback function called on each retry with (attempt, error)
        
    Returns:
        Wrapped function with retry logic
        
    Requirements:
        - 10.2: Retry operations with exponential backoff when retry_count < 3
        - 10.3: Enforce retry limit (max 3 retries)
        
    Example:
        >>> @retry_with_backoff(max_retries=3, backoff_factor=2)
        ... def fetch_data(url):
        ...     return requests.get(url)
        
        >>> # Or use as a function wrapper
        >>> result = retry_with_backoff(api_call, max_retries=3)(param1, param2)
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> T:
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except exceptions as e:
                last_exception = e
                
                # If this was the last attempt, raise the exception
                if attempt == max_retries - 1:
                    logger.error(
                        f"Function {func.__name__} failed after {max_retries} attempts: {str(e)}"
                    )
                    raise
                
                # Calculate wait time with exponential backoff
                wait_time = backoff_factor ** attempt
                
                logger.warning(
                    f"Function {func.__name__} failed (attempt {attempt + 1}/{max_retries}): {str(e)}. "
                    f"Retrying in {wait_time} seconds..."
                )
                
                # Call the retry callback if provided
                if on_retry:
                    on_retry(attempt + 1, e)
                
                # Wait before retrying
                time.sleep(wait_time)
        
        # This should never be reached, but just in case
        if last_exception:
            raise last_exception
        
        return func(*args, **kwargs)
    
    return wrapper


def safe_agent_execution(agent_name: str):
    """
    Decorator for agent functions that provides standardized error handling.
    
    This decorator wraps agent functions to catch and log errors, ensuring that
    errors are properly recorded in the state object and the workflow can continue
    gracefully even when individual agents fail.
    
    Args:
        agent_name: Name of the agent for error logging
        
    Returns:
        Decorator function
        
    Requirements:
        - 10.1: Log errors with timestamp and context
        - 10.4: Handle errors gracefully and continue with available data
        
    Example:
        >>> @safe_agent_execution('query_understanding')
        ... def query_understanding_agent(state: FintechAgentState) -> FintechAgentState:
        ...     # Agent implementation
        ...     return state
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(state: Dict[str, Any], *args, **kwargs) -> Dict[str, Any]:
            try:
                return func(state, *args, **kwargs)
            except Exception as e:
                # Log the error
                error_entry = log_error(
                    e,
                    context={
                        'function': func.__name__,
                        'args': str(args)[:200],  # Limit context size
                        'state_keys': list(state.keys()) if isinstance(state, dict) else 'invalid_state'
                    },
                    agent_name=agent_name
                )
                
                # Add error to state if state is a dictionary
                if isinstance(state, dict):
                    if 'errors' not in state:
                        state['errors'] = []
                    state['errors'].append(error_entry)
                
                # Re-raise the exception so the workflow can handle it
                raise
        
        return wrapper
    return decorator


def enforce_retry_limit(state: Dict[str, Any], max_retries: int = 3) -> bool:
    """
    Check if the retry limit has been reached.
    
    This function checks the retry_count in the state and determines if
    additional retries should be attempted based on the maximum retry limit.
    
    Args:
        state: Current workflow state containing retry_count
        max_retries: Maximum number of retries allowed (default: 3)
        
    Returns:
        True if more retries are allowed, False if limit reached
        
    Requirements:
        - 10.3: Enforce retry limit (max 3 retries)
        
    Example:
        >>> if enforce_retry_limit(state, max_retries=3):
        ...     # Attempt retry
        ...     state['retry_count'] += 1
        ... else:
        ...     # Proceed with available data
        ...     pass
    """
    retry_count = state.get('retry_count', 0)
    return retry_count < max_retries


def increment_retry_count(state: Dict[str, Any]) -> None:
    """
    Increment the retry counter in the state.
    
    Args:
        state: Current workflow state
        
    Requirements:
        - 10.2: Track retry attempts
    """
    state['retry_count'] = state.get('retry_count', 0) + 1


# Export public API
__all__ = [
    'log_error',
    'retry_with_backoff',
    'safe_agent_execution',
    'enforce_retry_limit',
    'increment_retry_count',
    'logger'
]
