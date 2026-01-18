"""
Utility module for DSPy Prompt Optimizer.

This module provides utility functions for JSON parsing, example validation,
and conversion between different example formats. It includes default examples
for common task types and validation logic.

Key Features:
- JSON parsing and validation for examples
- Default examples for common task types
- Conversion between JSON and DSPy Example formats
- Comprehensive error handling and reporting
"""

import json
import logging
from typing import List, Dict, Tuple, Optional, Any

try:
    import dspy
except ImportError:
    # Allow module to be imported even if dspy is not installed
    # This is useful for testing and development
    dspy = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Default examples for common task types
DEFAULT_EXAMPLES = {
    "Classification": [
        {
            "input": "This movie was absolutely terrible. I hated every minute of it.",
            "output": "Negative"
        },
        {
            "input": "Best film I've seen this year! Absolutely loved it!",
            "output": "Positive"
        },
        {
            "input": "The movie was okay. Some parts were good, others not so much.",
            "output": "Neutral"
        }
    ],
    "Summarization": [
        {
            "input": "The quick brown fox jumps over the lazy dog. This sentence contains every letter of the alphabet and is often used as a typing test. The sentence has been used since the late 1800s.",
            "output": "A pangram sentence containing all alphabet letters, used for typing tests since the 1800s."
        },
        {
            "input": "Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed. It uses algorithms that iteratively learn from data to improve predictions over time.",
            "output": "ML is AI subset enabling computers to learn from data using iterative algorithms."
        },
        {
            "input": "Climate change refers to long-term shifts in global temperatures and weather patterns. While natural processes cause some changes, human activities like burning fossil fuels have been the main driver since the 1800s.",
            "output": "Climate change: long-term temperature/weather shifts driven by human fossil fuel use since 1800s."
        }
    ],
    "Q&A": [
        {
            "input": "What is the capital of France?",
            "output": "Paris"
        },
        {
            "input": "Who wrote Romeo and Juliet?",
            "output": "William Shakespeare"
        },
        {
            "input": "What is the chemical symbol for gold?",
            "output": "Au"
        }
    ]
}


def parse_examples(json_str: str) -> Tuple[Optional[List[Dict[str, str]]], Optional[str]]:
    """
    Parse and validate JSON examples.

    Takes a JSON string and validates that it contains a properly formatted
    list of examples. Each example must be a dictionary with 'input' and
    'output' keys.

    Args:
        json_str: JSON string containing examples

    Returns:
        Tuple of (examples, error_message):
        - examples: List of validated example dictionaries, or None if error
        - error_message: Error description if validation failed, or None if successful

    Validation Rules:
        - Must be valid JSON
        - Must be a list
        - Each item must be a dictionary
        - Each dictionary must have 'input' and 'output' keys
        - Both 'input' and 'output' must be strings

    Example:
        >>> json_str = '[{"input": "test", "output": "result"}]'
        >>> examples, error = parse_examples(json_str)
        >>> if error:
        ...     print(f"Error: {error}")
        ... else:
        ...     print(f"Parsed {len(examples)} examples")
    """
    # Handle empty or whitespace-only input
    if not json_str or not json_str.strip():
        return None, "JSON string cannot be empty"

    try:
        # Parse JSON
        data = json.loads(json_str)
        logger.debug(f"Successfully parsed JSON: {type(data)}")

    except json.JSONDecodeError as e:
        error_msg = f"Invalid JSON format: {str(e)}"
        logger.warning(error_msg)
        return None, error_msg

    # Validate it's a list
    if not isinstance(data, list):
        error_msg = f"Examples must be a list, got {type(data).__name__}"
        logger.warning(error_msg)
        return None, error_msg

    # Validate list is not empty
    if len(data) == 0:
        error_msg = "Examples list cannot be empty"
        logger.warning(error_msg)
        return None, error_msg

    # Validate each item in the list
    validated_examples = []
    for idx, item in enumerate(data):
        # Check if item is a dictionary
        if not isinstance(item, dict):
            error_msg = f"Example {idx + 1} must be a dictionary, got {type(item).__name__}"
            logger.warning(error_msg)
            return None, error_msg

        # Check for required keys
        if 'input' not in item:
            error_msg = f"Example {idx + 1} missing required 'input' key"
            logger.warning(error_msg)
            return None, error_msg

        if 'output' not in item:
            error_msg = f"Example {idx + 1} missing required 'output' key"
            logger.warning(error_msg)
            return None, error_msg

        # Validate that input and output are strings
        if not isinstance(item['input'], str):
            error_msg = f"Example {idx + 1} 'input' must be a string, got {type(item['input']).__name__}"
            logger.warning(error_msg)
            return None, error_msg

        if not isinstance(item['output'], str):
            error_msg = f"Example {idx + 1} 'output' must be a string, got {type(item['output']).__name__}"
            logger.warning(error_msg)
            return None, error_msg

        # Validate that input and output are not empty
        if not item['input'].strip():
            error_msg = f"Example {idx + 1} 'input' cannot be empty"
            logger.warning(error_msg)
            return None, error_msg

        if not item['output'].strip():
            error_msg = f"Example {idx + 1} 'output' cannot be empty"
            logger.warning(error_msg)
            return None, error_msg

        validated_examples.append(item)

    logger.info(f"Successfully validated {len(validated_examples)} examples")
    return validated_examples, None


def convert_to_dspy_examples(examples: List[Dict[str, str]]) -> List[Any]:
    """
    Convert JSON examples to DSPy Example format.

    Takes a list of example dictionaries with 'input' and 'output' keys
    and converts them to DSPy Example objects that can be used for training.

    Args:
        examples: List of dictionaries with 'input' and 'output' keys

    Returns:
        List of dspy.Example objects configured for training

    Raises:
        ImportError: If dspy is not installed
        ValueError: If examples list is empty or contains invalid data

    Example:
        >>> examples = [
        ...     {"input": "What is 2+2?", "output": "4"},
        ...     {"input": "What is 3+3?", "output": "6"}
        ... ]
        >>> dspy_examples = convert_to_dspy_examples(examples)
        >>> print(f"Converted {len(dspy_examples)} examples")
    """
    # Check if dspy is available
    if dspy is None:
        raise ImportError(
            "dspy is not installed. Install it with: pip install dspy-ai"
        )

    # Validate input
    if not examples or len(examples) == 0:
        raise ValueError("Examples list cannot be empty")

    # Convert each example
    dspy_examples = []
    for idx, example in enumerate(examples):
        # Validate example format
        if not isinstance(example, dict):
            raise ValueError(
                f"Example {idx + 1} must be a dictionary, got {type(example).__name__}"
            )

        if 'input' not in example or 'output' not in example:
            raise ValueError(
                f"Example {idx + 1} must have 'input' and 'output' keys"
            )

        # Create DSPy Example
        # The with_inputs() method specifies which fields are inputs
        dspy_example = dspy.Example(
            input=example['input'],
            output=example['output']
        ).with_inputs('input')

        dspy_examples.append(dspy_example)

    logger.info(f"Converted {len(dspy_examples)} examples to DSPy format")
    return dspy_examples


def get_default_examples(task_type: str) -> List[Dict[str, str]]:
    """
    Get default examples for a specific task type.

    Args:
        task_type: The type of task (e.g., "Classification", "Summarization", "Q&A")

    Returns:
        List of example dictionaries for the specified task type.
        Returns empty list if task type not found.

    Example:
        >>> examples = get_default_examples("Classification")
        >>> print(f"Got {len(examples)} classification examples")
    """
    examples = DEFAULT_EXAMPLES.get(task_type, [])
    logger.info(f"Retrieved {len(examples)} default examples for task: {task_type}")
    return examples


def get_available_task_types() -> List[str]:
    """
    Get list of available task types that have default examples.

    Returns:
        List of task type names

    Example:
        >>> task_types = get_available_task_types()
        >>> print(f"Available tasks: {', '.join(task_types)}")
    """
    return list(DEFAULT_EXAMPLES.keys())


def validate_example_dict(example: Dict[str, str]) -> Tuple[bool, Optional[str]]:
    """
    Validate a single example dictionary.

    Args:
        example: Dictionary to validate

    Returns:
        Tuple of (is_valid, error_message):
        - is_valid: True if valid, False otherwise
        - error_message: Description of error if invalid, None if valid

    Example:
        >>> example = {"input": "test", "output": "result"}
        >>> is_valid, error = validate_example_dict(example)
        >>> if not is_valid:
        ...     print(f"Invalid: {error}")
    """
    if not isinstance(example, dict):
        return False, f"Example must be a dictionary, got {type(example).__name__}"

    if 'input' not in example:
        return False, "Example missing required 'input' key"

    if 'output' not in example:
        return False, "Example missing required 'output' key"

    if not isinstance(example['input'], str):
        return False, f"'input' must be a string, got {type(example['input']).__name__}"

    if not isinstance(example['output'], str):
        return False, f"'output' must be a string, got {type(example['output']).__name__}"

    if not example['input'].strip():
        return False, "'input' cannot be empty"

    if not example['output'].strip():
        return False, "'output' cannot be empty"

    return True, None


if __name__ == "__main__":
    """
    Example usage and testing of the utils module.
    """
    print("=" * 60)
    print("Testing Utils Module")
    print("=" * 60)

    # Test 1: Valid JSON parsing
    print("\n1. Testing valid JSON parsing...")
    valid_json = json.dumps([
        {"input": "Hello", "output": "Hi"},
        {"input": "Goodbye", "output": "Bye"}
    ])
    examples, error = parse_examples(valid_json)
    if error:
        print(f"  Error: {error}")
    else:
        print(f"  Success! Parsed {len(examples)} examples")

    # Test 2: Invalid JSON
    print("\n2. Testing invalid JSON...")
    invalid_json = '{"invalid": "not a list"}'
    examples, error = parse_examples(invalid_json)
    if error:
        print(f"  Expected error: {error}")
    else:
        print(f"  Unexpected success")

    # Test 3: Missing keys
    print("\n3. Testing missing required keys...")
    missing_keys_json = json.dumps([{"input": "test"}])  # Missing 'output'
    examples, error = parse_examples(missing_keys_json)
    if error:
        print(f"  Expected error: {error}")
    else:
        print(f"  Unexpected success")

    # Test 4: Default examples
    print("\n4. Testing default examples...")
    for task_type in get_available_task_types():
        examples = get_default_examples(task_type)
        print(f"  {task_type}: {len(examples)} examples")

    # Test 5: DSPy conversion (if dspy is available)
    print("\n5. Testing DSPy conversion...")
    if dspy is not None:
        test_examples = [
            {"input": "What is AI?", "output": "Artificial Intelligence"},
            {"input": "What is ML?", "output": "Machine Learning"}
        ]
        try:
            dspy_examples = convert_to_dspy_examples(test_examples)
            print(f"  Success! Converted {len(dspy_examples)} examples to DSPy format")
        except Exception as e:
            print(f"  Error: {e}")
    else:
        print("  Skipped: dspy not installed")

    # Test 6: Validate default examples
    print("\n6. Validating all default examples...")
    all_valid = True
    for task_type, examples in DEFAULT_EXAMPLES.items():
        for idx, example in enumerate(examples):
            is_valid, error = validate_example_dict(example)
            if not is_valid:
                print(f"  Invalid example in {task_type}[{idx}]: {error}")
                all_valid = False

    if all_valid:
        print("  All default examples are valid!")

    print("\n" + "=" * 60)
    print("Utils module test completed!")
    print("=" * 60)
