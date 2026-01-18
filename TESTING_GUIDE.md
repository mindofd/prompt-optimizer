# Prompt Optimizer UI - Testing Guide

## Quick Start Testing

### 1. Launch the Application

```bash
# Option 1: Use the quick start script
./run_ui.sh

# Option 2: Run Streamlit directly
streamlit run app.py

# Option 3: Custom port
streamlit run app.py --server.port 8502
```

### 2. Access the UI

Open your browser to: `http://localhost:8501`

## Test Scenarios

### Scenario 1: Basic Classification Task

**Steps:**
1. Click "Load Classification" button
2. Verify prompt appears: "Classify the sentiment..."
3. Verify examples appear in JSON format
4. Enter your OpenAI API key in sidebar
5. Click "Optimize Prompt"
6. Wait for optimization to complete
7. Review results in side-by-side view

**Expected Results:**
- Prompt is expanded with more details
- Optimized version is longer and more specific
- Metrics show positive length change
- Copy button works correctly

### Scenario 2: Custom Prompt with Manual Examples

**Steps:**
1. Enter custom prompt: "Translate English to Spanish"
2. Enter custom examples:
```json
[
  {"input": "Hello", "output": "Hola"},
  {"input": "Goodbye", "output": "Adiós"},
  {"input": "Thank you", "output": "Gracias"}
]
```
3. Adjust number of examples slider to 3
4. Select model (gpt-3.5-turbo for faster testing)
5. Click "Optimize Prompt"
6. Review results

**Expected Results:**
- JSON validates successfully
- Optimization uses all 3 examples
- Optimized prompt includes translation context
- Metrics display correctly

### Scenario 3: Invalid JSON Handling

**Steps:**
1. Enter invalid JSON in examples field:
```
[{"input": "test", "output": "result"  <- Missing closing bracket
```
2. Observe validation error message
3. Fix JSON and verify green checkmark appears

**Expected Results:**
- Real-time validation shows error
- Error message is helpful and specific
- Optimize button is disabled
- Fix enables the button

### Scenario 4: Missing API Key

**Steps:**
1. Leave API key field empty
2. Enter prompt and examples
3. Try to click "Optimize Prompt"

**Expected Results:**
- Warning appears: "Please enter your API key"
- Optimize button is disabled
- Clear error message shown

### Scenario 5: Summarization Task

**Steps:**
1. Click "Load Summarization" button
2. Verify summarization prompt and examples load
3. Adjust temperature slider to 0.3 (more focused)
4. Enter API key
5. Click "Optimize Prompt"
6. Compare original vs optimized

**Expected Results:**
- Summarization examples load correctly
- Lower temperature provides more focused output
- Optimized prompt includes summary guidelines
- Execution time shown in metrics

### Scenario 6: Q&A Task with Different Models

**Steps:**
1. Click "Load Q&A" button
2. Select "gpt-4" model
3. Run optimization
4. Note execution time
5. Clear results
6. Switch to "gpt-3.5-turbo"
7. Run optimization again
8. Compare execution times

**Expected Results:**
- GPT-4 produces high-quality optimization
- GPT-3.5-turbo is faster
- Both produce valid optimized prompts
- Model selection affects quality/speed

### Scenario 7: Session State Persistence

**Steps:**
1. Enter API key
2. Run an optimization
3. Check optimization history in sidebar
4. Run another optimization
5. Verify history increments
6. Clear history
7. Verify count resets

**Expected Results:**
- API key persists during session
- History tracks all optimizations
- Clear button works correctly
- Session resets properly

### Scenario 8: Copy Functionality

**Steps:**
1. Run an optimization successfully
2. Scroll to results section
3. Click "Copy Optimized Prompt" button
4. Verify code block displays

**Expected Results:**
- Code block shows optimized prompt
- Prompt is easy to copy
- Success message appears
- Code formatting is clean

## Edge Cases to Test

### Empty Prompt
**Test:** Leave prompt field empty and click optimize
**Expected:** Error message, button disabled

### Very Long Prompt
**Test:** Enter 1000+ character prompt
**Expected:** Optimization handles large input gracefully

### Special Characters in JSON
**Test:** Include quotes, newlines in examples
**Expected:** JSON parsing handles escaping correctly

### Network Timeout
**Test:** Simulate slow network (if possible)
**Expected:** Timeout error handled gracefully

### Invalid API Key
**Test:** Enter incorrect API key format
**Expected:** Clear error from OpenAI API

## UI Element Checks

### Sidebar
- [ ] Task type dropdown works
- [ ] Slider values update correctly
- [ ] Model selection changes model
- [ ] Temperature slider shows value
- [ ] API key field is password type
- [ ] API key status updates

### Main Area
- [ ] Template buttons load examples
- [ ] Text areas accept input
- [ ] JSON validation shows real-time
- [ ] Optimize button enables/disables correctly
- [ ] Loading spinner appears during optimization
- [ ] Results display in columns

### Results Section
- [ ] Side-by-side comparison shows both prompts
- [ ] Metrics display all values
- [ ] Copy button functions
- [ ] Improvement analysis lists points
- [ ] Error details expand properly

## Performance Tests

### Load Time
**Metric:** Initial page load
**Target:** < 2 seconds

### Optimization Time (GPT-3.5)
**Metric:** Time from click to results
**Target:** < 30 seconds with 3 examples

### Optimization Time (GPT-4)
**Metric:** Time from click to results
**Target:** < 60 seconds with 3 examples

### UI Responsiveness
**Metric:** Button clicks, input updates
**Target:** Immediate feedback (< 100ms)

## Browser Compatibility

Test in multiple browsers:
- [ ] Chrome/Chromium
- [ ] Firefox
- [ ] Safari
- [ ] Edge

## Accessibility Checks

- [ ] All buttons have descriptive labels
- [ ] Form fields have help text
- [ ] Error messages are clear
- [ ] Color contrast is sufficient
- [ ] Keyboard navigation works

## Error Recovery

### API Rate Limit
**Simulate:** Make many rapid requests
**Expected:** Retry logic with backoff, clear error message

### Network Error
**Simulate:** Disconnect network during optimization
**Expected:** Timeout error, retry option

### Invalid Response
**Simulate:** Corrupt API response (difficult)
**Expected:** Graceful error handling

## Logging Verification

Check terminal/console for:
- [ ] INFO messages for key operations
- [ ] WARNING for validation issues
- [ ] ERROR for failures with details
- [ ] No excessive logging

## Data Validation

### JSON Examples
Valid formats:
```json
[{"input": "x", "output": "y"}]
```

Invalid formats to reject:
```
{"input": "x", "output": "y"}  // Not an array
[{"input": "x"}]                // Missing output
"not json"                      // Not JSON
```

## Integration Tests

### With dspy_optimizer.py
- [ ] setup_dspy() called correctly
- [ ] optimize_prompt() receives proper format
- [ ] OptimizationResult processed correctly
- [ ] Error handling propagates properly

## Security Checks

- [ ] API key field is password type
- [ ] API key not logged
- [ ] No API key in browser console
- [ ] Session state cleared on close
- [ ] No sensitive data in URLs

## Mobile Responsiveness

Test on mobile devices:
- [ ] Sidebar collapses appropriately
- [ ] Text areas are usable
- [ ] Buttons are tappable
- [ ] Results are readable
- [ ] Layout adapts to screen size

## Regression Tests

After any code changes, verify:
1. All template buttons still work
2. JSON validation still functions
3. Optimization still completes
4. Results still display correctly
5. Error handling still works

## Test Checklist Summary

Before release, ensure:
- [ ] All 8 scenarios pass
- [ ] Edge cases handled
- [ ] UI elements functional
- [ ] Performance acceptable
- [ ] Browser compatibility confirmed
- [ ] Accessibility verified
- [ ] Error recovery works
- [ ] Logging appropriate
- [ ] Data validation correct
- [ ] Integration confirmed
- [ ] Security measures in place
- [ ] Mobile responsive

## Troubleshooting Test Failures

### App won't start
```bash
pip install -r requirements.txt
streamlit run app.py --server.headless true
```

### Import errors
```bash
python3 -c "import streamlit; import dspy; import openai"
```

### Optimization fails
- Check API key validity
- Verify internet connection
- Check OpenAI service status
- Review terminal logs

### UI not updating
- Hard refresh browser (Ctrl+Shift+R)
- Clear Streamlit cache
- Restart Streamlit server

## Manual Testing Log Template

```
Date: ___________
Tester: ___________
Version: ___________

Scenario 1 (Classification): [ ] Pass [ ] Fail
Notes: _______________________

Scenario 2 (Custom): [ ] Pass [ ] Fail
Notes: _______________________

[... continue for all scenarios]

Overall Result: [ ] Pass [ ] Fail
Issues Found: _________________
```

## Automated Testing

For future implementation:
```python
# Example pytest test
def test_json_validation():
    valid_json = '[{"input": "test", "output": "result"}]'
    is_valid, examples, error = validate_json_examples(valid_json)
    assert is_valid == True
    assert len(examples) == 1
```

## Success Criteria

The UI is ready for use when:
1. All 8 test scenarios pass
2. No critical bugs found
3. Performance targets met
4. Error handling is robust
5. User experience is smooth
6. Documentation is complete
