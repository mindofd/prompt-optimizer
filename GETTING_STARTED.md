# Getting Started with Prompt Optimizer UI

## Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

This will install:
- streamlit (Web UI framework)
- dspy-ai (Prompt optimization engine)
- openai (OpenAI API client)
- python-dotenv (Environment variable management)

### Step 2: Get Your OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Create a new API key or use an existing one
3. Copy the key (starts with `sk-...`)

### Step 3: Launch the Application
```bash
# Option 1: Use the quick start script
./run_ui.sh

# Option 2: Run directly
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`

## First Time Usage

### 1. Enter Your API Key
- Look at the sidebar on the left
- Find the "OpenAI API Key" field
- Paste your API key (it will be hidden)
- You'll see "API Key configured" in green

### 2. Try a Template
- Click one of the template buttons at the top:
  - "Load Classification" - For sentiment analysis
  - "Load Summarization" - For text summarization
  - "Load Q&A" - For question answering
  - "Load Custom" - For custom prompts

### 3. Run Your First Optimization
- Review the loaded prompt and examples
- Click the "🚀 Optimize Prompt" button
- Wait 20-60 seconds for optimization
- View the results side-by-side

### 4. Review the Results
- **Original**: Your input prompt
- **Optimized**: Improved version with more detail
- **Metrics**: Length changes and execution time
- **Copy Button**: Copy the optimized prompt for use

## Example Session

Here's a complete example from start to finish:

```bash
# 1. Start the app
streamlit run app.py

# Browser opens to http://localhost:8501
```

In the UI:
1. **Sidebar**: Enter your OpenAI API key
2. **Sidebar**: Select task type "Classification"
3. **Main**: Click "Load Classification" button
4. **Review**: See the prompt: "Classify the sentiment..."
5. **Review**: See 3 JSON examples
6. **Sidebar**: Adjust slider to 3 examples (default)
7. **Sidebar**: Select "gpt-3.5-turbo" for faster testing
8. **Main**: Click "🚀 Optimize Prompt"
9. **Wait**: ~20-30 seconds
10. **Results**: Compare original vs optimized
11. **Copy**: Click copy button to use the new prompt

## Configuration Options

### Task Type
Choose the type of task you want to optimize for:
- **Classification**: Categorization, sentiment analysis
- **Summarization**: Text condensation
- **Q&A**: Question answering
- **Custom**: Your own task type

### Number of Examples (3-10)
- **3**: Fast optimization, good quality
- **5-7**: Balanced speed and quality
- **8-10**: Best quality, slower

### Model Selection
- **gpt-3.5-turbo**: Fast, cost-effective, good quality
- **gpt-4**: Best quality, slower, more expensive
- **gpt-4-turbo**: Balanced performance

### Temperature (0.0-2.0)
- **0.0-0.3**: Focused, deterministic
- **0.7-1.0**: Balanced creativity
- **1.5-2.0**: Maximum creativity

## Understanding Results

### Metrics Explained

**Original Length**: Character count of your input prompt

**Optimized Length**: Character count of improved prompt

**Length Change**: Percentage increase/decrease
- Positive: More detailed prompt
- Negative: More concise prompt

**Execution Time**: How long optimization took
- First run: ~30-60 seconds (includes setup)
- Subsequent runs: ~15-30 seconds

### Improvement Analysis

The app automatically analyzes improvements:
- ✓ Prompt expanded with more details
- ✓ Prompt successfully modified
- ✓ Used N training examples
- ✓ Completed in X seconds

## Custom Prompts and Examples

### Writing Your Own Prompt
```
Example:
"Translate the following English text to French while preserving tone and formality."
```

### Creating Custom Examples
```json
[
  {
    "input": "Hello, how are you?",
    "output": "Bonjour, comment allez-vous?"
  },
  {
    "input": "Thank you very much!",
    "output": "Merci beaucoup!"
  },
  {
    "input": "Good morning",
    "output": "Bonjour"
  }
]
```

**Format Rules:**
- Must be valid JSON
- Must be an array `[...]`
- Each item must have "input" and "output"
- Strings must be in quotes
- Use escape characters for quotes inside strings

## Troubleshooting

### "Please enter your API key"
**Solution**: Enter your OpenAI API key in the sidebar

### "Invalid JSON format"
**Solution**: Check your examples for:
- Missing commas between items
- Missing quotes around strings
- Mismatched brackets
- Use a JSON validator online

### "Rate limit exceeded"
**Solution**:
- Wait a few minutes
- The app will retry automatically
- Consider upgrading OpenAI plan

### "Optimization timed out"
**Solution**:
- Try with fewer examples
- Use gpt-3.5-turbo instead of gpt-4
- Check your internet connection

### App won't start
**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Try a different port
streamlit run app.py --server.port 8502
```

## Tips for Best Results

### 1. Provide Quality Examples
- Use real, diverse examples
- Include edge cases
- Make examples clear and concise

### 2. Match Task to Template
- Use Classification for categorization
- Use Summarization for text condensation
- Use Q&A for question answering
- Use Custom for everything else

### 3. Start Simple
- Begin with 3 examples
- Use gpt-3.5-turbo for testing
- Increase complexity gradually

### 4. Iterate and Refine
- Try different temperature settings
- Experiment with more examples
- Compare multiple optimizations

### 5. Review Carefully
- Always review optimized prompts
- Test with your specific use case
- Adjust as needed for your application

## Advanced Features

### Optimization History
- View count in sidebar
- Track all optimizations in session
- Clear history to reset

### Session Persistence
- API key stored during session
- Cleared when browser closes
- Prompts and examples preserved during use

### Copy Functionality
- Click "Copy Optimized Prompt"
- Prompt displays in code block
- Easy to copy and paste

## What's Happening Behind the Scenes?

When you click "Optimize Prompt":

1. **Validation**: Checks API key and inputs
2. **DSPy Setup**: Initializes DSPy (first time only)
3. **Example Processing**: Converts your examples to DSPy format
4. **Bootstrap Learning**: Uses few-shot learning to understand patterns
5. **Optimization**: Generates improved prompt based on examples
6. **Results**: Returns optimized version with metrics

## Next Steps

After your first successful optimization:

1. **Try Different Task Types**: Explore all templates
2. **Customize Examples**: Create task-specific examples
3. **Experiment with Settings**: Try different models and temperatures
4. **Use in Production**: Copy optimized prompts to your application
5. **Read Documentation**: Check README_UI.md for more details

## Support and Resources

### Documentation
- `README_UI.md` - Complete user guide
- `TESTING_GUIDE.md` - Testing procedures
- `UI_IMPLEMENTATION_SUMMARY.md` - Technical details

### Verification
```bash
# Run verification script
python3 verify_ui_setup.py
```

### Getting Help
1. Check error messages in the UI
2. Review terminal logs
3. Consult troubleshooting section
4. Verify API key and credits

## Important Notes

### Security
- API keys are stored only in session memory
- Not saved to disk
- Cleared when you close the browser
- Use the password field for entry

### Costs
- Each optimization uses OpenAI API tokens
- gpt-3.5-turbo: ~$0.001-0.002 per optimization
- gpt-4: ~$0.01-0.03 per optimization
- Monitor usage in OpenAI dashboard

### Performance
- First optimization takes longer (setup)
- Subsequent optimizations are faster
- More examples = better quality but slower
- Internet speed affects performance

## Success Checklist

Before starting:
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] OpenAI API key ready
- [ ] Browser available
- [ ] Internet connection stable

First run:
- [ ] App starts successfully
- [ ] API key entered and validated
- [ ] Template loads correctly
- [ ] Examples validate as JSON
- [ ] Optimization completes
- [ ] Results display properly

Ready to use:
- [ ] Comfortable with UI layout
- [ ] Understand configuration options
- [ ] Can create custom examples
- [ ] Know how to interpret results
- [ ] Can copy optimized prompts

## Enjoy Optimizing!

You're now ready to optimize prompts like a pro. Start with the templates, experiment with your own prompts, and watch your prompts improve with AI-powered few-shot learning.

Happy optimizing! 🚀
