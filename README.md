# Speed-Optimized DSPy Prompt Optimizer

A lightweight, production-ready prompt optimization tool built with DSPy and Streamlit.

## Overview

This tool uses DSPy's BootstrapFewShot compiler to optimize prompts by learning from examples and applying few-shot learning techniques. It's designed for speed, simplicity, and ease of use.

## Features

- **Fast Optimization**: Optimized for quick iterations with configurable parameters
- **Few-Shot Learning**: Uses DSPy's BootstrapFewShot compiler for intelligent optimization
- **Error Handling**: Comprehensive retry logic and rate limit handling
- **Metrics Tracking**: Detailed metrics for each optimization run
- **Extensible**: Modular architecture for easy customization

## Project Structure

```
prompt-refiner/
├── dspy_optimizer.py       # Core DSPy optimization logic
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── .gitignore            # Git ignore rules
├── data/                 # SQLite database directory
└── .streamlit/
    └── config.toml       # Streamlit configuration
```

## Installation

1. **Clone the repository**:
   ```bash
   cd /Users/devincox/Documents/prompt-refiner
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

## Quick Start

### Using the DSPy Optimizer Directly

```python
from dspy_optimizer import setup_dspy, optimize_prompt, OptimizationConfig
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup DSPy
api_key = os.getenv('OPENAI_API_KEY')
setup_dspy(api_key, model='gpt-4')

# Optimize a prompt
result = optimize_prompt(
    prompt_text="Write a function to sort numbers",
    examples=[
        {
            'original_prompt': 'Make a calculator',
            'optimized_prompt': 'Create a Python calculator with add, subtract, multiply, and divide functions. Include error handling and input validation.'
        }
    ],
    config=OptimizationConfig(max_bootstrapped_demos=3)
)

print(f"Optimized: {result.optimized_prompt}")
print(f"Metrics: {result.metrics}")
```

### Running the Example

```bash
python dspy_optimizer.py
```

## Configuration

### Environment Variables (.env)

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `DEFAULT_MODEL`: Model to use (default: gpt-4)
- `MAX_RETRIES`: Maximum retry attempts for rate limits (default: 3)
- `RETRY_DELAY_SECONDS`: Delay between retries (default: 2)

### Optimization Configuration

```python
from dspy_optimizer import OptimizationConfig

config = OptimizationConfig(
    max_bootstrapped_demos=3,      # Number of bootstrap demonstrations
    max_labeled_demos=3,            # Number of labeled demonstrations
    max_rounds=1,                   # Number of optimization rounds
    timeout_seconds=300,            # Timeout for optimization
    max_retries=3,                  # Retry attempts for rate limits
    retry_delay_seconds=2           # Delay between retries
)
```

## API Reference

### `setup_dspy(api_key: str, model: str = "gpt-4") -> bool`

Initialize DSPy with OpenAI language model.

**Parameters**:
- `api_key`: OpenAI API key
- `model`: Model identifier (default: "gpt-4")

**Returns**: True if successful

**Raises**: ValueError, OpenAIError

### `optimize_prompt(prompt_text: str, examples: Optional[List[Dict]], config: Optional[OptimizationConfig]) -> OptimizationResult`

Optimize a prompt using DSPy BootstrapFewShot compiler.

**Parameters**:
- `prompt_text`: Original prompt to optimize
- `examples`: Optional training examples (list of dicts with 'original_prompt' and 'optimized_prompt')
- `config`: Optional optimization configuration

**Returns**: OptimizationResult with optimized prompt and metrics

### `OptimizationResult`

Result dataclass containing:
- `optimized_prompt`: The optimized prompt text
- `original_prompt`: The original prompt text
- `metrics`: Dictionary of optimization metrics
- `success`: Boolean indicating success
- `error_message`: Optional error message
- `execution_time_seconds`: Time taken for optimization

## Development

### Code Quality Standards

- All functions have type hints
- Comprehensive docstrings following Google style
- PEP 8 compliant code style
- Logging enabled for debugging
- Error handling for all API calls

### Testing

```bash
# Run the example/test code
python dspy_optimizer.py
```

## Next Steps

- **Phase 3**: Build Streamlit UI for interactive optimization
- **Phase 4**: Add SQLite database for storing optimization history
- **Phase 5**: Implement version comparison and metrics visualization

## Troubleshooting

### Rate Limiting

If you encounter rate limit errors:
1. Increase `RETRY_DELAY_SECONDS` in .env
2. Reduce `max_bootstrapped_demos` in OptimizationConfig
3. Use a lower-tier model (e.g., gpt-3.5-turbo)

### Timeout Issues

If optimizations timeout:
1. Increase `timeout_seconds` in OptimizationConfig
2. Reduce the number of training examples
3. Use fewer optimization rounds

## License

MIT License

## Support

For issues or questions, please open an issue on GitHub.
