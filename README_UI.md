# Prompt Optimizer - Streamlit UI Documentation

## Overview

The Prompt Optimizer provides an intuitive web interface for optimizing prompts using DSPy's BootstrapFewShot compiler with OpenAI language models.

## Features

- **Interactive Web Interface**: Built with Streamlit for easy prompt optimization
- **Multiple Task Templates**: Pre-configured examples for Classification, Summarization, Q&A, and Custom tasks
- **Configurable Parameters**: Adjust training examples, model selection, and temperature
- **Side-by-Side Comparison**: View original and optimized prompts together
- **Metrics Dashboard**: Track optimization improvements and execution time
- **Session Management**: Store API keys and optimization history during your session
- **Error Handling**: Comprehensive validation and user-friendly error messages

## Installation

1. Install required dependencies:
```bash
pip install streamlit dspy-ai openai python-dotenv
```

2. Set up your OpenAI API key (optional - can be entered in UI):
```bash
export OPENAI_API_KEY="your-api-key-here"
```

## Running the Application

Start the Streamlit app:
```bash
streamlit run app.py
```

The application will open in your default browser at `http://localhost:8501`

## Usage Guide

### 1. Configure Settings (Sidebar)

**Task Type**: Choose from pre-configured templates
- Classification: Sentiment analysis, categorization tasks
- Summarization: Text condensation and summary generation
- Q&A: Question answering tasks
- Custom: Your own custom prompts

**Number of Training Examples**: Slider (3-10)
- Controls how many few-shot examples to use
- More examples = better optimization (but slower)

**Model Selection**:
- gpt-4: Best quality, slower, more expensive
- gpt-3.5-turbo: Fast, cost-effective
- gpt-4-turbo: Balanced performance

**Temperature**: Slider (0.0-2.0)
- 0.0: More deterministic outputs
- 1.0: Balanced creativity
- 2.0: Maximum creativity

**API Key**: Enter your OpenAI API key
- Stored in session state (not persisted)
- Required for optimization

### 2. Load Example Templates

Click one of the "Load [Task Type]" buttons to populate:
- Original prompt field
- Training examples in JSON format

### 3. Enter Your Prompt

**Original Prompt**: Text area for your prompt
- Enter the prompt you want to optimize
- Can use templates or write custom prompts

**Training Examples**: JSON format
```json
[
  {"input": "example input 1", "output": "expected output 1"},
  {"input": "example input 2", "output": "expected output 2"}
]
```

Format requirements:
- Must be valid JSON array
- Each object must have "input" and "output" fields
- Real-time validation with error messages

### 4. Optimize

Click "Optimize Prompt" button:
- Initializes DSPy (first time only)
- Runs BootstrapFewShot optimization
- Shows progress spinner
- Displays results when complete

### 5. Review Results

**Side-by-Side Comparison**:
- Left: Original prompt
- Right: Optimized prompt
- Character count for each

**Metrics Dashboard**:
- Original length
- Optimized length
- Length change percentage
- Execution time

**Copy Optimized Prompt**:
- Click to display in code block
- Easy to copy for use

**Improvement Analysis**:
- Automatic analysis of improvements
- Training examples used
- Execution time

## Example Workflow

1. **Start the app**: `streamlit run app.py`
2. **Enter API key** in sidebar
3. **Select task type**: e.g., "Classification"
4. **Load template**: Click "Load Classification"
5. **Review examples**: Check JSON validation
6. **Customize**: Edit prompt or examples as needed
7. **Optimize**: Click "Optimize Prompt"
8. **Review results**: Compare original vs optimized
9. **Copy**: Use the optimized prompt in your application

## UI Layout

```
┌─────────────────────────────────────────────────────────┐
│  🚀 Prompt Optimizer                                     │
├─────────────────────────────────────────────────────────┤
│ Sidebar:                    │  Main Area:                │
│  - Task Type dropdown       │  [Load Template Buttons]   │
│  - Num Examples (3-10)      │                            │
│  - Model selector           │  Original Prompt:          │
│  - Temperature (0.0-2.0)    │  [Text Area]               │
│  - API Key input            │                            │
│  - API Key status           │  Training Examples:        │
│  - Optimization History     │  [JSON Text Area]          │
│                             │                            │
│                             │  [Optimize Button]         │
│                             │                            │
│                             │  Results:                  │
│                             │  ┌───────────┬──────────┐  │
│                             │  │ Original  │Optimized │  │
│                             │  │  Prompt   │ Prompt   │  │
│                             │  └───────────┴──────────┘  │
│                             │                            │
│                             │  Metrics: [Dashboard]      │
│                             │  Improvements: [Analysis]  │
└─────────────────────────────────────────────────────────┘
```

## Session State

The app maintains session state for:
- **api_key**: Your OpenAI API key (cleared on browser close)
- **optimization_history**: List of all optimizations in session
- **dspy_initialized**: Tracks if DSPy has been set up
- **current_result**: Most recent optimization result

## Error Handling

The app handles various error conditions:

**Missing API Key**: Warning message in sidebar
**Empty Prompt**: Error when clicking optimize
**Invalid JSON**: Real-time validation with specific error messages
**API Errors**: User-friendly error display with details
**Rate Limits**: Automatic retry with exponential backoff
**Timeouts**: Graceful timeout handling with error message

## Tips for Best Results

1. **Use Quality Examples**: Provide clear, diverse training examples
2. **Match Task Type**: Choose appropriate template for your use case
3. **Start Simple**: Begin with default settings, adjust as needed
4. **Iterate**: Try multiple optimizations with different examples
5. **Review Carefully**: Always review optimized prompts before use

## Troubleshooting

**App won't start**:
```bash
# Check Streamlit installation
pip install --upgrade streamlit

# Check for port conflicts
streamlit run app.py --server.port 8502
```

**API key not working**:
- Verify key is correct (starts with sk-)
- Check OpenAI account has credits
- Ensure no leading/trailing spaces

**JSON validation errors**:
- Use online JSON validator
- Check for missing commas, brackets
- Ensure proper quote escaping

**Slow optimization**:
- Reduce number of training examples
- Use gpt-3.5-turbo instead of gpt-4
- Check internet connection

## Advanced Usage

### Custom Training Examples

Create task-specific examples:
```json
[
  {
    "input": "Your specific input format",
    "output": "Your desired output format"
  }
]
```

### Optimization Configuration

The app uses these defaults (can be customized in code):
- max_bootstrapped_demos: Based on slider (1-3)
- max_labeled_demos: Based on slider (1-3)
- max_rounds: 1
- timeout_seconds: 300
- max_retries: 3

### History Management

View optimization history in sidebar:
- Total count of optimizations
- Clear history button to reset session

## Security Notes

- API keys stored only in session state
- Not persisted to disk
- Cleared when browser/tab closes
- Use password field for API key input

## Performance Considerations

- First optimization initializes DSPy (may take longer)
- Subsequent optimizations reuse initialized state
- More examples = better quality but slower
- GPT-4 provides best results but is slower than GPT-3.5

## Support

For issues or questions:
1. Check the error message details
2. Review the logs in terminal
3. Verify all dependencies are installed
4. Ensure API key has available credits
