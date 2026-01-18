"""
Comprehensive test script for database.py and utils.py modules.

This script validates all functionality including:
- Database initialization and schema
- Saving and retrieving optimizations
- JSON parsing and validation
- DSPy example conversion
- Default examples validation
"""

import sys
import json
from pathlib import Path

# Test database module
print("=" * 60)
print("Testing Database Module")
print("=" * 60)

try:
    from database import init_db, save_optimization, get_history, get_optimization

    # Test 1: Initialize database
    print("\n1. Initializing database...")
    init_db()
    print("   Database initialized successfully")

    # Test 2: Save optimization
    print("\n2. Saving optimization...")
    test_config = {
        "max_bootstrapped_demos": 3,
        "max_labeled_demos": 3,
        "max_rounds": 1
    }
    test_metrics = {
        "original_length": 50,
        "optimized_length": 200,
        "execution_time_seconds": 3.2
    }

    opt_id = save_optimization(
        original="Generate a report",
        optimized="Create a comprehensive report with executive summary, data analysis, visualizations, and actionable recommendations.",
        task_type="Documentation",
        config=test_config,
        metrics=test_metrics
    )
    print(f"   Saved optimization with ID: {opt_id}")

    # Test 3: Retrieve by ID
    print("\n3. Retrieving optimization by ID...")
    opt = get_optimization(opt_id)
    if opt:
        print(f"   ID: {opt['id']}")
        print(f"   Task Type: {opt['task_type']}")
        print(f"   Original: {opt['original_prompt']}")
        print(f"   Config: {opt['config']}")
        print(f"   Metrics: {opt['metrics']}")
        print("   Retrieved successfully")
    else:
        print("   ERROR: Failed to retrieve optimization")
        sys.exit(1)

    # Test 4: Get history
    print("\n4. Retrieving optimization history...")
    history = get_history(limit=5)
    print(f"   Retrieved {len(history)} records")
    for h in history:
        print(f"     - ID {h['id']}: {h['task_type']} ({h['created_at']})")

    # Test 5: Validate data integrity
    print("\n5. Validating data integrity...")
    assert opt['config'] == test_config, "Config mismatch"
    assert opt['metrics'] == test_metrics, "Metrics mismatch"
    assert opt['original_prompt'] == "Generate a report", "Original prompt mismatch"
    print("   Data integrity validated")

    print("\nDatabase module: ALL TESTS PASSED")

except Exception as e:
    print(f"\nDatabase module: TEST FAILED - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test utils module
print("\n" + "=" * 60)
print("Testing Utils Module")
print("=" * 60)

try:
    from utils import (
        parse_examples,
        convert_to_dspy_examples,
        get_default_examples,
        get_available_task_types,
        validate_example_dict,
        DEFAULT_EXAMPLES
    )

    # Test 1: Valid JSON parsing
    print("\n1. Testing valid JSON parsing...")
    valid_json = json.dumps([
        {"input": "Test input 1", "output": "Test output 1"},
        {"input": "Test input 2", "output": "Test output 2"}
    ])
    examples, error = parse_examples(valid_json)
    assert error is None, f"Unexpected error: {error}"
    assert len(examples) == 2, f"Expected 2 examples, got {len(examples)}"
    print(f"   Parsed {len(examples)} examples successfully")

    # Test 2: Invalid JSON format
    print("\n2. Testing invalid JSON format...")
    invalid_json = "not valid json {"
    examples, error = parse_examples(invalid_json)
    assert error is not None, "Expected error for invalid JSON"
    assert examples is None, "Expected None for invalid JSON"
    print(f"   Correctly rejected invalid JSON: {error}")

    # Test 3: Non-list JSON
    print("\n3. Testing non-list JSON...")
    non_list_json = json.dumps({"key": "value"})
    examples, error = parse_examples(non_list_json)
    assert error is not None, "Expected error for non-list JSON"
    assert "must be a list" in error, f"Unexpected error message: {error}"
    print(f"   Correctly rejected non-list: {error}")

    # Test 4: Missing keys
    print("\n4. Testing missing required keys...")
    missing_input = json.dumps([{"output": "test"}])
    examples, error = parse_examples(missing_input)
    assert error is not None, "Expected error for missing input"
    assert "input" in error.lower(), f"Unexpected error message: {error}"
    print(f"   Correctly detected missing key: {error}")

    # Test 5: Empty values
    print("\n5. Testing empty values...")
    empty_value = json.dumps([{"input": "", "output": "test"}])
    examples, error = parse_examples(empty_value)
    assert error is not None, "Expected error for empty input"
    print(f"   Correctly rejected empty value: {error}")

    # Test 6: Get default examples
    print("\n6. Testing default examples...")
    task_types = get_available_task_types()
    print(f"   Available task types: {', '.join(task_types)}")
    for task_type in task_types:
        examples = get_default_examples(task_type)
        assert len(examples) > 0, f"No examples for {task_type}"
        print(f"   {task_type}: {len(examples)} examples")

        # Validate each default example
        for idx, example in enumerate(examples):
            is_valid, error = validate_example_dict(example)
            assert is_valid, f"Invalid example in {task_type}[{idx}]: {error}"

    # Test 7: DSPy conversion
    print("\n7. Testing DSPy conversion...")
    test_examples = [
        {"input": "Question 1", "output": "Answer 1"},
        {"input": "Question 2", "output": "Answer 2"}
    ]
    try:
        dspy_examples = convert_to_dspy_examples(test_examples)
        assert len(dspy_examples) == 2, f"Expected 2 DSPy examples, got {len(dspy_examples)}"
        print(f"   Converted {len(dspy_examples)} examples to DSPy format")
    except ImportError:
        print("   Skipped: DSPy not installed")

    # Test 8: Validate example dict
    print("\n8. Testing example validation...")
    valid_example = {"input": "test", "output": "result"}
    is_valid, error = validate_example_dict(valid_example)
    assert is_valid, f"Valid example rejected: {error}"
    print("   Valid example accepted")

    invalid_example = {"input": "test"}  # Missing output
    is_valid, error = validate_example_dict(invalid_example)
    assert not is_valid, "Invalid example accepted"
    print(f"   Invalid example rejected: {error}")

    # Test 9: Edge cases
    print("\n9. Testing edge cases...")

    # Empty string
    examples, error = parse_examples("")
    assert error is not None, "Expected error for empty string"
    print("   Empty string correctly rejected")

    # Whitespace only
    examples, error = parse_examples("   ")
    assert error is not None, "Expected error for whitespace"
    print("   Whitespace correctly rejected")

    # Empty list
    examples, error = parse_examples("[]")
    assert error is not None, "Expected error for empty list"
    print("   Empty list correctly rejected")

    print("\nUtils module: ALL TESTS PASSED")

except Exception as e:
    print(f"\nUtils module: TEST FAILED - {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Final summary
print("\n" + "=" * 60)
print("COMPREHENSIVE TEST SUMMARY")
print("=" * 60)
print("Database Module: PASSED")
print("Utils Module: PASSED")
print("\nAll tests completed successfully!")
print("=" * 60)
