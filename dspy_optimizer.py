"""
DSPy Prompt Optimizer Module

This module provides core DSPy integration for prompt optimization using
BootstrapFewShot compiler with OpenAI language models.

Key Features:
- DSPy setup and configuration management
- Prompt optimization using few-shot learning
- Comprehensive error handling and retry logic
- Configurable optimization parameters
"""

import logging
import time
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass

import dspy
from dspy.teleprompt import BootstrapFewShot
from openai import OpenAI, OpenAIError, RateLimitError, APITimeoutError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class OptimizationConfig:
    """Configuration for prompt optimization process."""
    max_bootstrapped_demos: int = 3
    max_labeled_demos: int = 3
    max_rounds: int = 1
    timeout_seconds: int = 300
    max_retries: int = 3
    retry_delay_seconds: int = 2


@dataclass
class OptimizationResult:
    """Result of prompt optimization process."""
    optimized_prompt: str
    original_prompt: str
    metrics: Dict[str, Any]
    success: bool
    error_message: Optional[str] = None
    execution_time_seconds: float = 0.0


class PromptOptimizationSignature(dspy.Signature):
    """
    DSPy Signature for prompt optimization task.

    This signature defines the input-output interface for optimizing prompts
    to be more clear, effective, and actionable.
    """
    original_prompt = dspy.InputField(
        desc="The original prompt text that needs optimization"
    )
    optimized_prompt = dspy.OutputField(
        desc="The improved, optimized version of the prompt with better clarity, specificity, and effectiveness"
    )


class PromptOptimizer(dspy.Module):
    """
    DSPy Module for prompt optimization.

    This module uses Chain of Thought reasoning to optimize prompts
    by making them more clear, specific, and effective.
    """

    def __init__(self):
        """Initialize the PromptOptimizer module."""
        super().__init__()
        self.optimizer = dspy.ChainOfThought(PromptOptimizationSignature)

    def forward(self, original_prompt: str) -> dspy.Prediction:
        """
        Optimize the given prompt.

        Args:
            original_prompt: The prompt text to optimize

        Returns:
            dspy.Prediction containing the optimized prompt
        """
        return self.optimizer(original_prompt=original_prompt)


def setup_dspy(api_key: str, model: str = "gpt-4") -> "dspy.LM":
    """
    Initialize DSPy with OpenAI language model.

    Args:
        api_key: OpenAI API key for authentication
        model: Model identifier (default: gpt-4)

    Returns:
        The configured LM object for use with dspy.context()

    Raises:
        ValueError: If api_key is empty or None
        OpenAIError: If API connection fails
    """
    import os

    if not api_key:
        logger.error("API key cannot be empty")
        raise ValueError("OpenAI API key is required")

    try:
        logger.info(f"Initializing DSPy with model: {model}")

        # Set API key in environment for DSPy/LiteLLM
        os.environ["OPENAI_API_KEY"] = api_key

        # Configure DSPy with OpenAI via LiteLLM
        # DSPy 2.6+ uses dspy.LM with model format "openai/model-name"
        lm = dspy.LM(
            model=f"openai/{model}",
            max_tokens=2000
        )

        logger.info("DSPy LM created successfully")
        return lm

    except OpenAIError as e:
        logger.error(f"OpenAI API error during setup: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during DSPy setup: {str(e)}")
        raise


def _create_training_examples(
    examples: Optional[List[Dict[str, str]]]
) -> List[dspy.Example]:
    """
    Convert example dictionaries to DSPy Example objects.

    Args:
        examples: List of dictionaries with 'original_prompt' and 'optimized_prompt'

    Returns:
        List of dspy.Example objects
    """
    if not examples:
        return []

    training_examples = []
    for ex in examples:
        if 'original_prompt' not in ex or 'optimized_prompt' not in ex:
            logger.warning(f"Skipping invalid example: {ex}")
            continue

        training_examples.append(
            dspy.Example(
                original_prompt=ex['original_prompt'],
                optimized_prompt=ex['optimized_prompt']
            ).with_inputs('original_prompt')
        )

    logger.info(f"Created {len(training_examples)} training examples")
    return training_examples


def _simple_metric(example: dspy.Example, prediction: dspy.Prediction, trace=None) -> float:
    """
    Simple metric for evaluating optimization quality.

    Checks if the optimized prompt is different from the original and not empty.

    Args:
        example: Ground truth example
        prediction: Model prediction
        trace: Execution trace (unused)

    Returns:
        Score between 0.0 and 1.0
    """
    optimized = prediction.optimized_prompt.strip()
    original = example.original_prompt.strip()

    # Check if optimization produced valid output
    if not optimized or len(optimized) < 10:
        return 0.0

    # Check if actually different from original
    if optimized == original:
        return 0.3

    # Check if optimized is longer (more specific)
    if len(optimized) > len(original):
        return 1.0

    return 0.7


def optimize_prompt(
    prompt_text: str,
    examples: Optional[List[Dict[str, str]]] = None,
    config: Optional[OptimizationConfig] = None,
    lm: Optional["dspy.LM"] = None
) -> OptimizationResult:
    """
    Optimize a prompt using DSPy BootstrapFewShot compiler.

    This function takes a prompt and optional training examples, then uses
    DSPy's few-shot learning to create an optimized version.

    Args:
        prompt_text: The original prompt to optimize
        examples: Optional list of example prompt pairs for training
            Each dict should have 'original_prompt' and 'optimized_prompt' keys
        config: Optional optimization configuration
        lm: The DSPy LM object to use (from setup_dspy)

    Returns:
        OptimizationResult containing the optimized prompt and metrics

    Raises:
        ValueError: If prompt_text is empty
        RateLimitError: If OpenAI rate limit is exceeded
        APITimeoutError: If optimization exceeds timeout
    """
    if not prompt_text or not prompt_text.strip():
        raise ValueError("Prompt text cannot be empty")

    if lm is None:
        raise ValueError("LM object is required. Call setup_dspy() first.")

    # Use default config if none provided
    if config is None:
        config = OptimizationConfig()

    start_time = time.time()
    retry_count = 0

    logger.info(f"Starting prompt optimization for: {prompt_text[:50]}...")

    # Use dspy.context for thread-safe LM configuration
    with dspy.context(lm=lm):
        while retry_count < config.max_retries:
            try:
                # Create training examples
                training_examples = _create_training_examples(examples)

                # Initialize the optimizer module
                optimizer_module = PromptOptimizer()

                # If we have training examples, use BootstrapFewShot compiler
                if training_examples and len(training_examples) > 0:
                    logger.info("Using BootstrapFewShot compiler with training examples")

                    teleprompter = BootstrapFewShot(
                        metric=_simple_metric,
                        max_bootstrapped_demos=config.max_bootstrapped_demos,
                        max_labeled_demos=config.max_labeled_demos,
                        max_rounds=config.max_rounds
                    )

                    # Compile the optimizer
                    compiled_optimizer = teleprompter.compile(
                        optimizer_module,
                        trainset=training_examples
                    )
                else:
                    logger.info("No training examples provided, using base optimizer")
                    compiled_optimizer = optimizer_module

                # Run optimization
                logger.info("Executing optimization...")
                prediction = compiled_optimizer(original_prompt=prompt_text)

                execution_time = time.time() - start_time

                # Extract optimized prompt
                optimized_text = prediction.optimized_prompt.strip()

                # Calculate metrics
                metrics = {
                    'original_length': len(prompt_text),
                    'optimized_length': len(optimized_text),
                    'length_increase_ratio': len(optimized_text) / len(prompt_text) if prompt_text else 0,
                    'training_examples_used': len(training_examples),
                    'execution_time_seconds': execution_time,
                    'retry_count': retry_count
                }

                logger.info(f"Optimization completed successfully in {execution_time:.2f}s")

                return OptimizationResult(
                    optimized_prompt=optimized_text,
                    original_prompt=prompt_text,
                    metrics=metrics,
                    success=True,
                    execution_time_seconds=execution_time
                )

            except RateLimitError as e:
                retry_count += 1
                logger.warning(f"Rate limit hit, retry {retry_count}/{config.max_retries}")

                if retry_count >= config.max_retries:
                    execution_time = time.time() - start_time
                    logger.error("Max retries exceeded for rate limiting")
                    return OptimizationResult(
                        optimized_prompt="",
                        original_prompt=prompt_text,
                        metrics={'retry_count': retry_count},
                        success=False,
                        error_message=f"Rate limit exceeded after {retry_count} retries: {str(e)}",
                        execution_time_seconds=execution_time
                    )

                # Exponential backoff
                delay = config.retry_delay_seconds * (2 ** (retry_count - 1))
                logger.info(f"Waiting {delay}s before retry...")
                time.sleep(delay)

            except APITimeoutError as e:
                execution_time = time.time() - start_time
                logger.error(f"API timeout after {execution_time:.2f}s")
                return OptimizationResult(
                    optimized_prompt="",
                    original_prompt=prompt_text,
                    metrics={'execution_time_seconds': execution_time},
                    success=False,
                    error_message=f"Optimization timed out: {str(e)}",
                    execution_time_seconds=execution_time
                )

            except OpenAIError as e:
                execution_time = time.time() - start_time
                logger.error(f"OpenAI API error: {str(e)}")
                return OptimizationResult(
                    optimized_prompt="",
                    original_prompt=prompt_text,
                    metrics={'execution_time_seconds': execution_time},
                    success=False,
                    error_message=f"API error: {str(e)}",
                    execution_time_seconds=execution_time
                )

            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(f"Unexpected error during optimization: {str(e)}")
                return OptimizationResult(
                    optimized_prompt="",
                    original_prompt=prompt_text,
                    metrics={'execution_time_seconds': execution_time},
                    success=False,
                    error_message=f"Unexpected error: {str(e)}",
                    execution_time_seconds=execution_time
                )

        # Should never reach here, but just in case
        execution_time = time.time() - start_time
        return OptimizationResult(
            optimized_prompt="",
            original_prompt=prompt_text,
            metrics={},
            success=False,
            error_message="Unknown error occurred",
            execution_time_seconds=execution_time
        )


@dataclass
class PromptTestResult:
    """Result from running a prompt on test input."""
    success: bool
    output: str
    execution_time_seconds: float
    error_message: Optional[str] = None


@dataclass
class GeneratedExamples:
    """Result from generating training examples."""
    success: bool
    examples: List[Dict[str, str]]
    execution_time_seconds: float
    error_message: Optional[str] = None


class ExampleGeneratorSignature(dspy.Signature):
    """
    DSPy Signature for generating training examples for a prompt.

    Given a prompt/instruction, generates realistic input/output example pairs
    that demonstrate how the prompt should be used.
    """
    prompt = dspy.InputField(desc="The prompt/instruction to generate examples for")
    num_examples = dspy.InputField(desc="Number of examples to generate")
    examples_json = dspy.OutputField(desc="JSON array of objects with 'input' and 'output' fields. Each example shows a realistic use case for the prompt.")


class ExampleGenerator(dspy.Module):
    """DSPy Module for generating training examples."""

    def __init__(self):
        super().__init__()
        self.generator = dspy.ChainOfThought(ExampleGeneratorSignature)

    def forward(self, prompt: str, num_examples: int = 3) -> dspy.Prediction:
        return self.generator(prompt=prompt, num_examples=str(num_examples))


def generate_training_examples(
    prompt: str,
    lm: Optional["dspy.LM"] = None,
    num_examples: int = 3
) -> GeneratedExamples:
    """
    Generate training examples for a given prompt.

    Args:
        prompt: The prompt to generate examples for
        lm: The DSPy LM object to use
        num_examples: Number of examples to generate (default: 3)

    Returns:
        GeneratedExamples with the generated input/output pairs
    """
    import json as json_module

    if lm is None:
        return GeneratedExamples(
            success=False,
            examples=[],
            execution_time_seconds=0,
            error_message="LM object is required. Configure API key first."
        )

    if not prompt or not prompt.strip():
        return GeneratedExamples(
            success=False,
            examples=[],
            execution_time_seconds=0,
            error_message="Prompt cannot be empty."
        )

    start_time = time.time()

    try:
        with dspy.context(lm=lm):
            generator = ExampleGenerator()
            result = generator(prompt=prompt, num_examples=num_examples)

            # Parse the JSON output
            examples_text = result.examples_json.strip()

            # Handle cases where the model wraps in markdown code blocks
            if examples_text.startswith("```"):
                lines = examples_text.split("\n")
                # Remove first and last lines (```json and ```)
                examples_text = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

            examples = json_module.loads(examples_text)

            # Validate structure
            if not isinstance(examples, list):
                raise ValueError("Generated examples must be a JSON array")

            for ex in examples:
                if not isinstance(ex, dict) or 'input' not in ex or 'output' not in ex:
                    raise ValueError("Each example must have 'input' and 'output' fields")

            execution_time = time.time() - start_time
            return GeneratedExamples(
                success=True,
                examples=examples,
                execution_time_seconds=execution_time
            )

    except json_module.JSONDecodeError as e:
        execution_time = time.time() - start_time
        logger.error(f"Failed to parse generated examples as JSON: {e}")
        return GeneratedExamples(
            success=False,
            examples=[],
            execution_time_seconds=execution_time,
            error_message=f"Failed to parse examples: {str(e)}"
        )

    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"Error generating examples: {e}")
        return GeneratedExamples(
            success=False,
            examples=[],
            execution_time_seconds=execution_time,
            error_message=f"Error: {str(e)}"
        )


class PromptExecutionSignature(dspy.Signature):
    """
    DSPy Signature for executing a prompt on input.

    This signature takes a prompt (instruction) and input text,
    and produces an output following the prompt's instructions.
    """
    prompt = dspy.InputField(desc="The prompt/instruction to follow")
    input_text = dspy.InputField(desc="The input text to process")
    output = dspy.OutputField(desc="The result of applying the prompt to the input")


class PromptExecutor(dspy.Module):
    """DSPy Module for executing prompts on test inputs."""

    def __init__(self):
        super().__init__()
        self.executor = dspy.ChainOfThought(PromptExecutionSignature)

    def forward(self, prompt: str, input_text: str) -> dspy.Prediction:
        return self.executor(prompt=prompt, input_text=input_text)


def run_prompt_test(
    prompt: str,
    test_input: str,
    lm: Optional["dspy.LM"] = None,
    timeout_seconds: int = 60
) -> PromptTestResult:
    """
    Run a prompt on a test input and return the result.

    Args:
        prompt: The prompt/instruction to execute
        test_input: The input text to process with the prompt
        lm: The DSPy LM object to use (from setup_dspy)
        timeout_seconds: Maximum time to wait for response

    Returns:
        PromptTestResult with the output or error information
    """
    if lm is None:
        return PromptTestResult(
            success=False,
            output="",
            execution_time_seconds=0,
            error_message="LM object is required. Call setup_dspy() first."
        )

    start_time = time.time()

    try:
        with dspy.context(lm=lm):
            executor = PromptExecutor()
            result = executor(prompt=prompt, input_text=test_input)

        execution_time = time.time() - start_time
        return PromptTestResult(
            success=True,
            output=result.output,
            execution_time_seconds=execution_time
        )

    except RateLimitError as e:
        execution_time = time.time() - start_time
        logger.warning(f"Rate limit hit during prompt test: {e}")
        return PromptTestResult(
            success=False,
            output="",
            execution_time_seconds=execution_time,
            error_message=f"Rate limit exceeded: {str(e)}"
        )

    except APITimeoutError as e:
        execution_time = time.time() - start_time
        logger.error(f"Timeout during prompt test: {e}")
        return PromptTestResult(
            success=False,
            output="",
            execution_time_seconds=execution_time,
            error_message=f"Request timed out: {str(e)}"
        )

    except OpenAIError as e:
        execution_time = time.time() - start_time
        logger.error(f"OpenAI error during prompt test: {e}")
        return PromptTestResult(
            success=False,
            output="",
            execution_time_seconds=execution_time,
            error_message=f"API error: {str(e)}"
        )

    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"Unexpected error during prompt test: {e}")
        return PromptTestResult(
            success=False,
            output="",
            execution_time_seconds=execution_time,
            error_message=f"Unexpected error: {str(e)}"
        )


if __name__ == "__main__":
    """
    Example usage and testing of the DSPy optimizer module.
    """
    import os
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Error: OPENAI_API_KEY not found in environment")
        exit(1)

    # Setup DSPy
    print("Setting up DSPy...")
    setup_dspy(api_key, model=os.getenv('DEFAULT_MODEL', 'gpt-4'))

    # Test prompt
    test_prompt = "Write a function to sort numbers"

    # Example training data
    training_examples = [
        {
            'original_prompt': 'Make a calculator',
            'optimized_prompt': 'Create a Python calculator application with functions for addition, subtraction, multiplication, and division. Include error handling for division by zero and input validation for numeric values.'
        },
        {
            'original_prompt': 'Build a website',
            'optimized_prompt': 'Develop a responsive website using HTML5, CSS3, and JavaScript. Include a navigation menu, hero section, features section, and contact form. Ensure mobile-first design and cross-browser compatibility.'
        }
    ]

    # Run optimization
    print(f"\nOptimizing prompt: '{test_prompt}'")
    result = optimize_prompt(
        prompt_text=test_prompt,
        examples=training_examples,
        config=OptimizationConfig(max_bootstrapped_demos=2)
    )

    # Display results
    print(f"\nSuccess: {result.success}")
    print(f"Original: {result.original_prompt}")
    print(f"Optimized: {result.optimized_prompt}")
    print(f"Metrics: {result.metrics}")
    if result.error_message:
        print(f"Error: {result.error_message}")
