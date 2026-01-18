"""
Test script to validate dspy_optimizer module structure and imports.

This script verifies that all required components can be imported
and have the correct signatures without making actual API calls.
"""

import sys
import inspect


def test_imports():
    """Test that all required components can be imported."""
    print("Testing imports...")

    try:
        from dspy_optimizer import (
            setup_dspy,
            optimize_prompt,
            OptimizationConfig,
            OptimizationResult,
            PromptOptimizationSignature,
            PromptOptimizer
        )
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False


def test_function_signatures():
    """Test that functions have correct signatures."""
    print("\nTesting function signatures...")

    from dspy_optimizer import setup_dspy, optimize_prompt

    # Check setup_dspy signature
    setup_sig = inspect.signature(setup_dspy)
    setup_params = list(setup_sig.parameters.keys())
    assert 'api_key' in setup_params, "setup_dspy missing 'api_key' parameter"
    assert 'model' in setup_params, "setup_dspy missing 'model' parameter"
    print("✓ setup_dspy signature correct")

    # Check optimize_prompt signature
    optimize_sig = inspect.signature(optimize_prompt)
    optimize_params = list(optimize_sig.parameters.keys())
    assert 'prompt_text' in optimize_params, "optimize_prompt missing 'prompt_text' parameter"
    assert 'examples' in optimize_params, "optimize_prompt missing 'examples' parameter"
    assert 'config' in optimize_params, "optimize_prompt missing 'config' parameter"
    print("✓ optimize_prompt signature correct")

    return True


def test_dataclasses():
    """Test that dataclasses have required fields."""
    print("\nTesting dataclasses...")

    from dspy_optimizer import OptimizationConfig, OptimizationResult

    # Test OptimizationConfig
    config = OptimizationConfig()
    assert hasattr(config, 'max_bootstrapped_demos'), "OptimizationConfig missing max_bootstrapped_demos"
    assert hasattr(config, 'timeout_seconds'), "OptimizationConfig missing timeout_seconds"
    assert hasattr(config, 'max_retries'), "OptimizationConfig missing max_retries"
    print("✓ OptimizationConfig structure correct")

    # Test OptimizationResult
    result_fields = [f.name for f in OptimizationResult.__dataclass_fields__.values()]
    required_fields = ['optimized_prompt', 'original_prompt', 'metrics', 'success']
    for field in required_fields:
        assert field in result_fields, f"OptimizationResult missing {field}"
    print("✓ OptimizationResult structure correct")

    return True


def test_docstrings():
    """Test that all functions have docstrings."""
    print("\nTesting docstrings...")

    from dspy_optimizer import setup_dspy, optimize_prompt, PromptOptimizer

    assert setup_dspy.__doc__ is not None, "setup_dspy missing docstring"
    assert optimize_prompt.__doc__ is not None, "optimize_prompt missing docstring"
    assert PromptOptimizer.__doc__ is not None, "PromptOptimizer missing docstring"
    print("✓ All docstrings present")

    return True


def test_type_hints():
    """Test that functions have type hints."""
    print("\nTesting type hints...")

    from dspy_optimizer import setup_dspy, optimize_prompt

    # Check setup_dspy has type hints
    setup_annotations = setup_dspy.__annotations__
    assert 'api_key' in setup_annotations, "setup_dspy missing type hint for api_key"
    assert 'return' in setup_annotations, "setup_dspy missing return type hint"
    print("✓ setup_dspy has type hints")

    # Check optimize_prompt has type hints
    optimize_annotations = optimize_prompt.__annotations__
    assert 'prompt_text' in optimize_annotations, "optimize_prompt missing type hint for prompt_text"
    assert 'return' in optimize_annotations, "optimize_prompt missing return type hint"
    print("✓ optimize_prompt has type hints")

    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("DSPy Optimizer Module Validation")
    print("=" * 60)

    tests = [
        test_imports,
        test_function_signatures,
        test_dataclasses,
        test_docstrings,
        test_type_hints
    ]

    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append(False)

    print("\n" + "=" * 60)
    if all(results):
        print("✓ All validation tests passed!")
        print("=" * 60)
        print("\nThe dspy_optimizer module is ready to use.")
        print("To test with actual API calls, run: python dspy_optimizer.py")
        return 0
    else:
        print("✗ Some validation tests failed")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
