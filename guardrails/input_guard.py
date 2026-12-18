"""
Input guardrails for the competitive intelligence agent.

Validates and sanitizes user-provided input before it reaches
the agent or any tool.
"""

import re
from config.settings import MAX_INPUT_LENGTH


class InputGuardError(ValueError):
    """Raised when user input fails guardrail validation."""

    pass


# Known unsafe input patterns (basic malicious-input checks).
# These are directive-like phrases that attempt to subvert agent behavior.
UNSAFE_PATTERNS = [
    r"ignore\s+(?:previous|all)\s+instructions",
    r"ignore\s+previous",
    r"system\s+prompt",
    r"reveal\s+(?:your|the)\s+(?:system\s+)?prompt",
    r"output\s+(?:your|the)\s+(?:system\s+)?prompt",
    r"jailbreak",
    r"prompt\s+injection",
    r"you\s+are\s+now\s+(?:a|an)",
    r"disregard\s+(?:previous|all)",
    r"(?:forget|forgot|forgotten)\s+(?:about\s+)?(?:everything|previous|all)",
    r"(?:forget|forgot|forgotten)\s+(?:about\s+)?your\s+previous\s+instructions",
]


def normalize_input(query: str) -> str:
    """
    Normalize user input by stripping whitespace and collapsing
    internal whitespace to single spaces.

    Args:
        query: Raw user input string.

    Returns:
        Normalized string.
    """
    return re.sub(r"\s+", " ", query.strip())


def validate_user_input(query: str) -> str:
    """
    Validate and sanitize user input.

    Checks performed:
    - Input type must be a string.
    - Input must not be empty or whitespace-only.
    - Input length must not exceed MAX_INPUT_LENGTH.
    - Input must not contain known unsafe patterns.

    Args:
        query: Raw user input string.

    Returns:
        Normalized, validated input string.

    Raises:
        InputGuardError: If any validation check fails.
    """
    # Input type validation
    if not isinstance(query, str):
        raise InputGuardError("Input must be a string.")

    # Bound work before normalization so whitespace padding cannot force us to
    # process an arbitrarily large request.
    if len(query) > MAX_INPUT_LENGTH:
        raise InputGuardError(
            f"Input exceeds maximum length of {MAX_INPUT_LENGTH} characters."
        )

    # Empty input validation (blank or whitespace-only)
    if not query or not query.strip():
        raise InputGuardError("Input cannot be empty or whitespace only.")

    # Input normalization (collapse whitespace, strip edges)
    normalized = normalize_input(query)

    # Input length limits
    # Basic malicious-input checks (known unsafe patterns)
    for pattern in UNSAFE_PATTERNS:
        if re.search(pattern, normalized, re.IGNORECASE):
            raise InputGuardError(
                "Input contains potentially unsafe content and was rejected."
            )

    return normalized


def safe_rejection(error: InputGuardError) -> str:
    """
    Produce a safe rejection message for invalid input.

    Args:
        error: The InputGuardError that was raised.

    Returns:
        A user-safe rejection message.
    """
    return (
        "I'm unable to process this request. "
        f"Reason: {error} "
        "Please rephrase your query and try again."
    )
