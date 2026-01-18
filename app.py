"""
Streamlit UI for DSPy Prompt Optimizer

This module provides a web-based interface for optimizing prompts using DSPy
with BootstrapFewShot compilation and OpenAI language models.

Features:
- Interactive prompt optimization interface
- Multiple task type templates (Classification, Summarization, Q&A, Custom)
- Configurable optimization parameters
- Side-by-side comparison of original vs optimized prompts
- Session state management for API keys and optimization history
- Comprehensive error handling and validation
"""

import json
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
import streamlit as st
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()
from dspy_optimizer import (
    setup_dspy,
    optimize_prompt,
    OptimizationConfig,
    OptimizationResult,
    run_prompt_test,
    PromptTestResult,
    generate_training_examples,
    GeneratedExamples
)
from database import init_db, save_optimization, get_history, get_optimization

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Prompt Optimizer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
@st.cache_resource
def initialize_database():
    """Initialize database once per session."""
    try:
        init_db()
        return True
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        return False

db_initialized = initialize_database()

# Initialize session state
if 'api_key' not in st.session_state:
    # Try to get API key from environment variable
    st.session_state.api_key = os.getenv("OPENAI_API_KEY", "")
if 'optimization_history' not in st.session_state:
    st.session_state.optimization_history = []
if 'dspy_initialized' not in st.session_state:
    st.session_state.dspy_initialized = False
if 'dspy_lm' not in st.session_state:
    st.session_state.dspy_lm = None
if 'current_result' not in st.session_state:
    st.session_state.current_result = None
if 'selected_history_id' not in st.session_state:
    st.session_state.selected_history_id = None


# Task type example templates
TASK_EXAMPLES = {
    "Classification": {
        "prompt": "Classify the sentiment of the following text as positive, negative, or neutral.",
        "examples": [
            {"input": "I love this product, it's amazing!", "output": "positive"},
            {"input": "Terrible experience, would not recommend", "output": "negative"},
            {"input": "It's okay, nothing special", "output": "neutral"}
        ]
    },
    "Summarization": {
        "prompt": "Summarize the following text concisely while preserving key information.",
        "examples": [
            {
                "input": "The quick brown fox jumps over the lazy dog. This is a classic pangram used for testing.",
                "output": "A pangram featuring a fox and dog."
            },
            {
                "input": "Machine learning is a subset of AI that allows systems to learn from data.",
                "output": "ML enables systems to learn from data."
            }
        ]
    },
    "Q&A": {
        "prompt": "Answer the following question based on the provided context with accuracy and clarity.",
        "examples": [
            {
                "input": "What is the capital of France?",
                "output": "The capital of France is Paris."
            },
            {
                "input": "How does photosynthesis work?",
                "output": "Photosynthesis is the process by which plants convert sunlight, water, and CO2 into glucose and oxygen."
            }
        ]
    },
    "Custom": {
        "prompt": "Enter your custom prompt here...",
        "examples": [
            {"input": "Example input 1", "output": "Example output 1"},
            {"input": "Example input 2", "output": "Example output 2"}
        ]
    }
}


def validate_json_examples(json_text: str) -> tuple[bool, Optional[List[Dict]], Optional[str]]:
    """
    Validate JSON format for training examples.

    Args:
        json_text: JSON string to validate

    Returns:
        Tuple of (is_valid, parsed_examples, error_message)
    """
    if not json_text.strip():
        return True, [], None

    try:
        examples = json.loads(json_text)

        if not isinstance(examples, list):
            return False, None, "Examples must be a JSON array"

        for idx, ex in enumerate(examples):
            if not isinstance(ex, dict):
                return False, None, f"Example {idx + 1} must be a JSON object"

            if 'input' not in ex or 'output' not in ex:
                return False, None, f"Example {idx + 1} must have 'input' and 'output' fields"

        return True, examples, None

    except json.JSONDecodeError as e:
        return False, None, f"Invalid JSON format: {str(e)}"


def convert_to_optimizer_format(examples: List[Dict]) -> List[Dict[str, str]]:
    """
    Convert UI examples to optimizer format.

    Args:
        examples: List of dicts with 'input' and 'output' keys

    Returns:
        List of dicts with 'original_prompt' and 'optimized_prompt' keys
    """
    converted = []
    for ex in examples:
        converted.append({
            'original_prompt': ex['input'],
            'optimized_prompt': ex['output']
        })
    return converted


def display_metrics(result: OptimizationResult):
    """
    Display optimization metrics in a formatted way.

    Args:
        result: OptimizationResult object
    """
    if not result.success:
        st.error(f"Optimization failed: {result.error_message}")
        return

    metrics = result.metrics

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Original Length",
            f"{metrics.get('original_length', 0)} chars"
        )

    with col2:
        st.metric(
            "Optimized Length",
            f"{metrics.get('optimized_length', 0)} chars"
        )

    with col3:
        length_ratio = metrics.get('length_increase_ratio', 1.0)
        change_pct = (length_ratio - 1.0) * 100
        st.metric(
            "Length Change",
            f"{change_pct:+.1f}%"
        )

    with col4:
        st.metric(
            "Execution Time",
            f"{metrics.get('execution_time_seconds', 0):.2f}s"
        )

    with st.expander("Detailed Metrics"):
        st.json(metrics)


def main():
    """Main Streamlit application."""

    # Header
    st.title("🚀 Prompt Optimizer")
    st.markdown("Optimize your prompts using DSPy with few-shot learning and OpenAI models")

    # Sidebar Configuration
    with st.sidebar:
        st.header("Configuration")

        # Task Type Selector
        task_type = st.selectbox(
            "Task Type",
            options=["Classification", "Summarization", "Q&A", "Custom"],
            help="Select the type of task for pre-filled examples"
        )

        # Number of Training Examples
        num_examples = st.slider(
            "Number of Training Examples",
            min_value=3,
            max_value=10,
            value=3,
            help="Number of few-shot examples to use for optimization"
        )

        # Model Selector
        model = st.selectbox(
            "Model",
            options=["gpt-4", "gpt-3.5-turbo", "gpt-4-turbo"],
            index=0,
            help="OpenAI model to use for optimization"
        )

        # Temperature Slider
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=2.0,
            value=0.7,
            step=0.1,
            help="Sampling temperature for model (higher = more creative)"
        )

        st.divider()

        # API Key Input
        st.subheader("API Configuration")

        # Check if key was loaded from environment
        env_key = os.getenv("OPENAI_API_KEY", "")

        api_key_input = st.text_input(
            "OpenAI API Key",
            type="password",
            value=st.session_state.api_key,
            help="Your OpenAI API key (auto-loaded from OPENAI_API_KEY env var if set)"
        )

        if api_key_input != st.session_state.api_key:
            st.session_state.api_key = api_key_input
            st.session_state.dspy_initialized = False

        if st.session_state.api_key:
            if st.session_state.api_key == env_key and env_key:
                st.success("API Key loaded from environment")
            else:
                st.success("API Key configured")
        else:
            st.warning("Please enter your API key or set OPENAI_API_KEY env var")

        st.divider()

        # Optimization History from Database
        st.subheader("Optimization History")

        if db_initialized:
            try:
                db_history = get_history(limit=10)
                if db_history:
                    st.info(f"Recent optimizations: {len(db_history)}")

                    for item in db_history:
                        # Format timestamp
                        created_at = item.get('created_at', 'Unknown')
                        if isinstance(created_at, str) and len(created_at) > 16:
                            created_at = created_at[:16]

                        task_type = item.get('task_type', 'Custom')
                        original_preview = item['original_prompt'][:30] + "..." if len(item['original_prompt']) > 30 else item['original_prompt']

                        # Create expander for each history item
                        with st.expander(f"#{item['id']} - {task_type}", expanded=False):
                            st.caption(f"Created: {created_at}")
                            st.text(f"Original: {original_preview}")

                            if st.button(f"Load #{item['id']}", key=f"load_{item['id']}", use_container_width=True):
                                st.session_state.selected_history_id = item['id']
                                st.session_state.original_prompt_input = item['original_prompt']
                                # Create a result-like object for display
                                st.session_state.current_result = OptimizationResult(
                                    success=True,
                                    original_prompt=item['original_prompt'],
                                    optimized_prompt=item['optimized_prompt'],
                                    metrics=item.get('metrics', {}),
                                    execution_time_seconds=item.get('metrics', {}).get('execution_time_seconds', 0),
                                    error_message=None
                                )
                                st.rerun()
                else:
                    st.caption("No optimizations yet")
            except Exception as e:
                logger.error(f"Failed to load history: {e}")
                st.warning("Could not load history")
        else:
            st.warning("Database not available")

    # Main Area
    st.header("Prompt Optimization")

    # Load Example Buttons
    st.subheader("Quick Start Templates")
    cols = st.columns(4)

    for idx, (task_name, task_data) in enumerate(TASK_EXAMPLES.items()):
        with cols[idx]:
            if st.button(f"Load {task_name}", use_container_width=True):
                # Set values directly
                st.session_state.original_prompt_input = task_data["prompt"]
                st.session_state.examples_value = json.dumps(
                    task_data["examples"][:num_examples],
                    indent=2
                )
                st.rerun()

    st.divider()

    # Initialize examples value in session state if not present
    if 'examples_value' not in st.session_state:
        st.session_state.examples_value = ""

    # Input Section
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Original Prompt")
        original_prompt = st.text_area(
            "Enter your prompt to optimize",
            height=200,
            placeholder="Enter the prompt you want to optimize...",
            help="The original prompt that needs improvement",
            key="original_prompt_input"
        )

        # Generate Examples Button
        gen_col1, gen_col2 = st.columns([1, 1])
        with gen_col1:
            generate_btn = st.button(
                "✨ Generate Examples",
                use_container_width=True,
                disabled=not (original_prompt.strip() and st.session_state.api_key),
                help="Auto-generate training examples based on your prompt"
            )
        with gen_col2:
            num_to_generate = st.selectbox(
                "Count",
                options=[3, 5, 7],
                index=0,
                label_visibility="collapsed"
            )

        if not st.session_state.api_key:
            st.caption("⚠️ Enter API key to generate examples")
        elif not original_prompt.strip():
            st.caption("Enter a prompt above to generate examples")

        # Handle Generate Examples button (before the widget is created)
        if generate_btn and original_prompt.strip():
            # Ensure LM is initialized
            if st.session_state.dspy_lm is None:
                with st.spinner("Initializing DSPy..."):
                    lm = setup_dspy(st.session_state.api_key, model=model)
                    st.session_state.dspy_lm = lm
                    st.session_state.dspy_initialized = True

            with st.spinner(f"Generating {num_to_generate} training examples..."):
                gen_result = generate_training_examples(
                    prompt=original_prompt,
                    lm=st.session_state.dspy_lm,
                    num_examples=num_to_generate
                )

                if gen_result.success:
                    st.session_state.examples_value = json.dumps(
                        gen_result.examples,
                        indent=2
                    )
                    st.toast(f"Generated {len(gen_result.examples)} examples!", icon="✨")
                    st.rerun()
                else:
                    st.error(f"Failed to generate examples: {gen_result.error_message}")

    with col_right:
        st.subheader("Training Examples")

        st.markdown("""
        **Format:** JSON array with 'input' and 'output' fields
        ```json
        [
          {"input": "example input", "output": "example output"},
          {"input": "another input", "output": "another output"}
        ]
        ```
        """)

        examples_json = st.text_area(
            "Validation Examples (JSON)",
            value=st.session_state.examples_value,
            height=200,
            placeholder='[{"input": "...", "output": "..."}]',
            help="Training examples in JSON format"
        )

        # Update session state with any manual edits
        if examples_json != st.session_state.examples_value:
            st.session_state.examples_value = examples_json

    # Validate JSON
    is_valid, parsed_examples, error_msg = validate_json_examples(examples_json)

    if examples_json.strip() and not is_valid:
        st.error(f"Invalid JSON format: {error_msg}")
    elif examples_json.strip() and is_valid:
        st.success(f"✓ Valid JSON with {len(parsed_examples)} examples")

    st.divider()

    # Optimization Button
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])

    with col_btn1:
        optimize_button = st.button(
            "🚀 Optimize Prompt",
            type="primary",
            use_container_width=True,
            disabled=not (st.session_state.api_key and original_prompt.strip() and is_valid)
        )

    with col_btn2:
        if st.button("Clear Results", use_container_width=True):
            st.session_state.current_result = None
            st.rerun()

    # Optimization Process
    if optimize_button:
        if not st.session_state.api_key:
            st.error("Please enter your OpenAI API key in the sidebar")
            return

        if not original_prompt.strip():
            st.error("Please enter a prompt to optimize")
            return

        try:
            # Always configure DSPy before optimization (thread-safe approach)
            with st.spinner("Initializing DSPy..."):
                lm = setup_dspy(st.session_state.api_key, model=model)
                st.session_state.dspy_lm = lm
                st.session_state.dspy_initialized = True
                logger.info(f"DSPy configured with model: {model}")

            # Convert examples to optimizer format
            optimizer_examples = None
            if parsed_examples:
                optimizer_examples = convert_to_optimizer_format(parsed_examples)

            # Create optimization config
            config = OptimizationConfig(
                max_bootstrapped_demos=min(num_examples, 3),
                max_labeled_demos=min(num_examples, 3),
                max_rounds=1,
                timeout_seconds=300
            )

            # Run optimization
            with st.spinner("Optimizing prompt... This may take a moment."):
                st.info("Running DSPy optimization with few-shot learning...")

                result = optimize_prompt(
                    prompt_text=original_prompt,
                    examples=optimizer_examples,
                    config=config,
                    lm=st.session_state.dspy_lm
                )

                # Store result in session
                st.session_state.current_result = result
                st.session_state.optimization_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'original': original_prompt,
                    'optimized': result.optimized_prompt,
                    'success': result.success
                })

                # Save to database
                if result.success and db_initialized:
                    try:
                        config_dict = {
                            'max_bootstrapped_demos': config.max_bootstrapped_demos,
                            'max_labeled_demos': config.max_labeled_demos,
                            'max_rounds': config.max_rounds,
                            'model': model,
                            'temperature': temperature
                        }
                        opt_id = save_optimization(
                            original=original_prompt,
                            optimized=result.optimized_prompt,
                            task_type=task_type,
                            config=config_dict,
                            metrics=result.metrics
                        )
                        logger.info(f"Saved optimization to database with ID: {opt_id}")
                        st.toast(f"Saved to history (ID: {opt_id})", icon="💾")
                    except Exception as e:
                        logger.warning(f"Failed to save to database: {e}")

                logger.info(f"Optimization completed: success={result.success}")

        except Exception as e:
            st.error(f"Error during optimization: {str(e)}")
            logger.error(f"Optimization error: {str(e)}", exc_info=True)
            return

    # Results Display
    if st.session_state.current_result:
        st.divider()
        st.header("Optimization Results")

        result = st.session_state.current_result

        if result.success:
            # Side-by-side comparison
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("📝 Original Prompt")
                st.info(result.original_prompt)
                st.caption(f"Length: {len(result.original_prompt)} characters")

            with col2:
                st.subheader("✨ Optimized Prompt")
                st.success(result.optimized_prompt)
                st.caption(f"Length: {len(result.optimized_prompt)} characters")

                # Copy button
                if st.button("📋 Copy Optimized Prompt", use_container_width=True):
                    st.code(result.optimized_prompt, language=None)
                    st.success("Prompt displayed above - copy from the code block")

            # Metrics Display
            st.divider()
            st.subheader("📊 Optimization Metrics")
            display_metrics(result)

            # Improvement Analysis
            st.divider()
            st.subheader("💡 Improvement Analysis")

            original_len = len(result.original_prompt)
            optimized_len = len(result.optimized_prompt)

            improvements = []

            if optimized_len > original_len:
                improvements.append("✓ Prompt expanded with more details and clarity")

            if result.optimized_prompt != result.original_prompt:
                improvements.append("✓ Prompt successfully modified and optimized")

            if result.metrics.get('training_examples_used', 0) > 0:
                improvements.append(f"✓ Used {result.metrics['training_examples_used']} training examples for optimization")

            improvements.append(f"✓ Completed in {result.execution_time_seconds:.2f} seconds")

            for improvement in improvements:
                st.success(improvement)

            # Comparison Testing Section
            st.divider()
            st.subheader("🔬 Comparison Testing")
            st.markdown("Test both prompts with the same input to compare their outputs side-by-side.")

            # Initialize comparison state
            if 'comparison_results' not in st.session_state:
                st.session_state.comparison_results = None

            test_input = st.text_area(
                "Enter test input",
                height=100,
                placeholder="Enter text to test both prompts with...",
                help="This input will be processed by both the original and optimized prompts",
                key="comparison_test_input"
            )

            col_test1, col_test2 = st.columns([1, 3])

            with col_test1:
                run_comparison = st.button(
                    "🧪 Run Comparison",
                    type="primary",
                    use_container_width=True,
                    disabled=not (test_input.strip() and st.session_state.dspy_initialized)
                )

            with col_test2:
                if not st.session_state.dspy_initialized:
                    st.caption("⚠️ Run an optimization first to initialize DSPy")
                elif not test_input.strip():
                    st.caption("Enter test input above to run comparison")

            if run_comparison and test_input.strip():
                with st.spinner("Running comparison tests..."):
                    # Run original prompt
                    st.info("Testing original prompt...")
                    original_result = run_prompt_test(
                        prompt=result.original_prompt,
                        test_input=test_input,
                        lm=st.session_state.dspy_lm
                    )

                    # Run optimized prompt
                    st.info("Testing optimized prompt...")
                    optimized_result = run_prompt_test(
                        prompt=result.optimized_prompt,
                        test_input=test_input,
                        lm=st.session_state.dspy_lm
                    )

                    st.session_state.comparison_results = {
                        'original': original_result,
                        'optimized': optimized_result,
                        'test_input': test_input
                    }

            # Display comparison results
            if st.session_state.comparison_results:
                comp = st.session_state.comparison_results

                st.markdown("---")
                st.markdown(f"**Test Input:** {comp['test_input'][:100]}{'...' if len(comp['test_input']) > 100 else ''}")

                col_orig, col_opt = st.columns(2)

                with col_orig:
                    st.markdown("##### Original Prompt Output")
                    if comp['original'].success:
                        st.info(comp['original'].output)
                        st.caption(f"⏱️ {comp['original'].execution_time_seconds:.2f}s")
                    else:
                        st.error(f"Failed: {comp['original'].error_message}")

                with col_opt:
                    st.markdown("##### Optimized Prompt Output")
                    if comp['optimized'].success:
                        st.success(comp['optimized'].output)
                        st.caption(f"⏱️ {comp['optimized'].execution_time_seconds:.2f}s")
                    else:
                        st.error(f"Failed: {comp['optimized'].error_message}")

                # Comparison metrics
                if comp['original'].success and comp['optimized'].success:
                    st.markdown("---")
                    met_col1, met_col2, met_col3 = st.columns(3)

                    with met_col1:
                        orig_len = len(comp['original'].output)
                        opt_len = len(comp['optimized'].output)
                        st.metric("Original Output Length", f"{orig_len} chars")

                    with met_col2:
                        st.metric("Optimized Output Length", f"{opt_len} chars")

                    with met_col3:
                        time_diff = comp['optimized'].execution_time_seconds - comp['original'].execution_time_seconds
                        st.metric(
                            "Time Difference",
                            f"{abs(time_diff):.2f}s",
                            delta=f"{'slower' if time_diff > 0 else 'faster'}",
                            delta_color="inverse" if time_diff > 0 else "normal"
                        )

                if st.button("Clear Comparison Results", use_container_width=False):
                    st.session_state.comparison_results = None
                    st.rerun()

        else:
            st.error(f"Optimization failed: {result.error_message}")

            # Show error details
            with st.expander("Error Details"):
                st.json({
                    'error_message': result.error_message,
                    'execution_time': result.execution_time_seconds,
                    'metrics': result.metrics
                })

    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 20px;'>
        <p>Powered by DSPy and OpenAI | Built with Streamlit</p>
        <p style='font-size: 0.8em;'>Optimize your prompts using few-shot learning and state-of-the-art language models</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
