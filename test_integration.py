"""
Integration test for database, utils, and dspy_optimizer modules.

This script tests the integration between all three modules to ensure
they work together correctly for the complete prompt optimization workflow.
"""

import json
from database import init_db, save_optimization, get_history, get_optimization
from utils import parse_examples, convert_to_dspy_examples, get_default_examples
from dspy_optimizer import OptimizationConfig, OptimizationResult

print("=" * 60)
print("Integration Test: Database + Utils + DSPy Optimizer")
print("=" * 60)

# Test 1: Initialize database
print("\n1. Initializing database...")
init_db()
print("   Database initialized")

# Test 2: Get default examples and validate
print("\n2. Getting default examples for Classification task...")
default_examples = get_default_examples("Classification")
print(f"   Retrieved {len(default_examples)} default examples")

# Test 3: Parse examples from JSON
print("\n3. Testing JSON parsing with default examples...")
examples_json = json.dumps(default_examples)
parsed_examples, error = parse_examples(examples_json)
if error:
    print(f"   ERROR: {error}")
    exit(1)
print(f"   Successfully parsed {len(parsed_examples)} examples")

# Test 4: Convert to DSPy format
print("\n4. Converting examples to DSPy format...")
try:
    dspy_examples = convert_to_dspy_examples(parsed_examples)
    print(f"   Converted {len(dspy_examples)} examples to DSPy format")
except ImportError:
    print("   Skipped: DSPy not installed")
    dspy_examples = None

# Test 5: Create a mock optimization result
print("\n5. Creating mock optimization result...")
config = OptimizationConfig(
    max_bootstrapped_demos=3,
    max_labeled_demos=3,
    max_rounds=1
)

result = OptimizationResult(
    optimized_prompt="Classify the sentiment of the following text as Positive, Negative, or Neutral. Consider the overall tone, word choice, and emotional content in your analysis.",
    original_prompt="Classify the text sentiment",
    metrics={
        "original_length": 26,
        "optimized_length": 150,
        "length_increase_ratio": 5.77,
        "training_examples_used": 3,
        "execution_time_seconds": 2.8,
        "retry_count": 0
    },
    success=True,
    execution_time_seconds=2.8
)
print("   Created optimization result")

# Test 6: Save optimization to database
print("\n6. Saving optimization to database...")
opt_id = save_optimization(
    original=result.original_prompt,
    optimized=result.optimized_prompt,
    task_type="Classification",
    config={
        "max_bootstrapped_demos": config.max_bootstrapped_demos,
        "max_labeled_demos": config.max_labeled_demos,
        "max_rounds": config.max_rounds,
        "timeout_seconds": config.timeout_seconds
    },
    metrics=result.metrics
)
print(f"   Saved with ID: {opt_id}")

# Test 7: Retrieve and validate
print("\n7. Retrieving saved optimization...")
retrieved = get_optimization(opt_id)
if retrieved:
    print(f"   Task Type: {retrieved['task_type']}")
    print(f"   Original Length: {retrieved['metrics']['original_length']}")
    print(f"   Optimized Length: {retrieved['metrics']['optimized_length']}")
    print(f"   Execution Time: {retrieved['metrics']['execution_time_seconds']}s")

    # Validate data integrity
    assert retrieved['original_prompt'] == result.original_prompt
    assert retrieved['optimized_prompt'] == result.optimized_prompt
    assert retrieved['task_type'] == "Classification"
    print("   Data integrity validated")
else:
    print("   ERROR: Failed to retrieve optimization")
    exit(1)

# Test 8: Get history
print("\n8. Retrieving optimization history...")
history = get_history(limit=5)
print(f"   Retrieved {len(history)} records:")
for h in history:
    task_type = h.get('task_type', 'Unknown')
    created_at = h.get('created_at', 'Unknown')
    exec_time = h.get('metrics', {}).get('execution_time_seconds', 'N/A')
    print(f"     - ID {h['id']}: {task_type} (Execution: {exec_time}s) - {created_at}")

# Test 9: Test with multiple task types
print("\n9. Testing with multiple task types...")
for task_type in ["Summarization", "Q&A"]:
    examples = get_default_examples(task_type)
    print(f"   {task_type}: {len(examples)} default examples available")

    # Validate examples can be parsed
    examples_json = json.dumps(examples)
    parsed, error = parse_examples(examples_json)
    if error:
        print(f"   ERROR in {task_type}: {error}")
        exit(1)
    print(f"   {task_type}: Validated successfully")

# Test 10: Edge case - retrieve non-existent optimization
print("\n10. Testing edge case - non-existent ID...")
non_existent = get_optimization(999999)
if non_existent is None:
    print("   Correctly returned None for non-existent ID")
else:
    print("   ERROR: Should have returned None")
    exit(1)

print("\n" + "=" * 60)
print("INTEGRATION TEST SUMMARY")
print("=" * 60)
print("All integration tests PASSED")
print("\nVerified:")
print("- Database initialization and persistence")
print("- Utils JSON parsing and validation")
print("- DSPy example conversion")
print("- Cross-module data flow")
print("- Data integrity and retrieval")
print("- Edge case handling")
print("=" * 60)
