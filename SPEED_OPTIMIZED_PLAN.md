# Speed-Optimized DSPy Prompt Optimizer - Detailed Implementation Plan

**Planning Agent: #1 - Speed-Optimized Perspective**
**Generated:** 2026-01-18
**Target MVP Timeline:** 6-8 hours

---

## Plan Summary

This speed-optimized approach leverages Python's streamlit for instant UI generation (no separate frontend needed), DSPy's built-in optimizers with minimal configuration, and SQLite for zero-setup persistence. The strategy prioritizes a single-file prototype that can be running in under 2 hours, then incrementally refactors into a proper structure. We'll use DSPy's simplest optimizer (BootstrapFewShot) with a tiny validation set to minimize compute time during optimization cycles.

---

## Key Decisions

### Decision 1: Streamlit over React/Next.js
**What:** Use Streamlit as the web framework instead of traditional frontend frameworks
**Why:**
- Eliminates 70% of development overhead (no separate frontend build, API layer, CORS handling)
- Python-native components with zero JavaScript required
- Built-in state management and reactivity
- One-command deployment to Streamlit Cloud
- Development time: 2 hours vs 8+ hours for React + FastAPI

### Decision 2: DSPy BootstrapFewShot Optimizer Only
**What:** Start with DSPy's fastest optimizer exclusively
**Why:**
- BootstrapFewShot completes in 20-60 seconds vs 5-10 minutes for MIPRO/Bayesian optimizers
- Requires only 3-5 examples instead of 50-100
- Produces measurable improvements for most use cases
- Advanced optimizers can be added post-MVP based on user feedback
- Reduces compute costs during development by 90%

### Decision 3: SQLite + JSON for Storage
**What:** Use embedded SQLite database with JSON file fallback
**Why:**
- Zero infrastructure setup (no Docker, no PostgreSQL installation)
- Built into Python standard library
- Perfect for MVP scale (<10k optimizations)
- Clear migration path to PostgreSQL when needed
- Local development identical to production

### Decision 4: OpenAI as Primary LM
**What:** Use OpenAI GPT-4 as default/only language model initially
**Why:**
- Most stable DSPy integration with comprehensive documentation
- Fastest API response times (critical for UX)
- Reliable rate limits and error handling
- Can add Anthropic/local models later based on demand
- 95% of users already have OpenAI API keys

### Decision 5: Monorepo Single-App Structure
**What:** Everything in one Python application with simple module separation
**Why:**
- No microservices complexity or inter-service communication
- Easier debugging and development workflow
- Single deployment artifact
- Faster iteration cycles
- Complexity can be added later when/if needed

---

## Implementation Steps (Detailed)

### Step 1: Setup DSPy + Streamlit Boilerplate [Light - 30 min]

**Tasks:**
- Initialize Python 3.10+ virtual environment
- Install core dependencies via pip/poetry
- Create basic `app.py` with Streamlit "Hello World"
- Configure `.env` file with OpenAI API key
- Test streamlit run and verify OpenAI connectivity

**Code Checkpoint:**
```python
# app.py - Initial version
import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

st.title("🚀 Prompt Optimizer MVP")
st.write("DSPy-powered prompt optimization")

api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    st.success("✅ OpenAI API key configured")
else:
    st.error("❌ Missing OPENAI_API_KEY in .env")
```

**Validation:**
- `streamlit run app.py` launches successfully
- API key detection works
- Page renders without errors

---

### Step 2: Build Minimal DSPy Integration [Medium - 90 min]

**Tasks:**
- Create simple DSPy signature for text classification (easiest to validate)
- Implement BootstrapFewShot optimizer with hardcoded examples
- Test optimization loop with 3 training examples
- Verify optimizer produces different prompt than original
- Capture optimization metrics (accuracy, training time)

**Code Checkpoint:**
```python
# dspy_optimizer.py
import dspy
from dspy.teleprompt import BootstrapFewShot

def setup_dspy(api_key, model="gpt-4"):
    """Initialize DSPy with OpenAI"""
    lm = dspy.OpenAI(model=model, api_key=api_key)
    dspy.settings.configure(lm=lm)

class SimpleClassifier(dspy.Signature):
    """Classify text into categories"""
    text = dspy.InputField()
    category = dspy.OutputField(desc="The category label")

def optimize_prompt(training_examples, max_bootstrapped=3):
    """Run basic optimization"""
    # Create predictor
    predictor = dspy.Predict(SimpleClassifier)

    # Setup optimizer
    optimizer = BootstrapFewShot(
        max_bootstrapped_demos=max_bootstrapped,
        max_labeled_demos=max_bootstrapped
    )

    # Optimize
    optimized = optimizer.compile(
        predictor,
        trainset=training_examples
    )

    return optimized, predictor
```

**Validation:**
- Optimizer runs without errors
- Optimized prompt differs from original
- Training completes in <60 seconds
- Metrics show improvement on training set

---

### Step 3: Create Core UI Flow [Medium - 90 min]

**Tasks:**
- Build input form with prompt text area
- Add task type selector (classification, summarization, Q&A)
- Create configuration sidebar (num examples, temperature, model)
- Implement "Optimize" button with loading state
- Display results in side-by-side columns
- Show optimization metrics

**UI Structure:**
```
┌─────────────────────────────────────────┐
│  🚀 Prompt Optimizer                    │
├─────────────────────────────────────────┤
│ Sidebar:                                │
│  - Task Type dropdown                   │
│  - Num Examples slider (3-10)           │
│  - Model selector                       │
│  - Temperature slider                   │
├─────────────────────────────────────────┤
│ Main Area:                              │
│  [Original Prompt Input]                │
│  [Validation Examples Input]            │
│  [Optimize Button]                      │
│                                         │
│  Results (after optimization):          │
│  ┌──────────────┬──────────────┐       │
│  │   Original   │  Optimized   │       │
│  │   Prompt     │   Prompt     │       │
│  └──────────────┴──────────────┘       │
│  📊 Metrics: Accuracy +15%              │
└─────────────────────────────────────────┘
```

**Code Checkpoint:**
```python
# app.py - UI implementation
st.sidebar.title("⚙️ Configuration")
task_type = st.sidebar.selectbox(
    "Task Type",
    ["Classification", "Summarization", "Q&A"]
)
num_examples = st.sidebar.slider("Training Examples", 3, 10, 5)
model = st.sidebar.selectbox("Model", ["gpt-4", "gpt-3.5-turbo"])

st.header("1️⃣ Original Prompt")
original_prompt = st.text_area("Enter your prompt", height=150)

st.header("2️⃣ Validation Examples")
examples_json = st.text_area(
    "Paste JSON examples",
    value='[{"input": "...", "output": "..."}]',
    height=150
)

if st.button("🚀 Optimize Prompt", type="primary"):
    with st.spinner("Optimizing... this may take 30-60 seconds"):
        # Call optimization logic
        pass

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📝 Original")
        st.code(original_prompt)
    with col2:
        st.subheader("✨ Optimized")
        st.code("optimized_prompt_here")
```

**Validation:**
- All form inputs work correctly
- Button triggers optimization
- Loading spinner displays during processing
- Results render in columns

---

### Step 4: Add Validation Dataset Input [Light - 45 min]

**Tasks:**
- Create JSON parser for validation examples
- Add format validation with helpful error messages
- Provide default examples for each task type
- Add "Load Example" buttons for quick testing
- Validate input/output pairs are properly formatted

**Code Checkpoint:**
```python
# utils.py
import json

DEFAULT_EXAMPLES = {
    "Classification": [
        {"input": "I love this product!", "output": "positive"},
        {"input": "Terrible experience", "output": "negative"},
        {"input": "It's okay I guess", "output": "neutral"}
    ],
    "Summarization": [
        {"input": "Long text here...", "output": "Brief summary..."},
        {"input": "Another long text...", "output": "Another summary..."}
    ],
    "Q&A": [
        {"input": "What is the capital of France?", "output": "Paris"},
        {"input": "Who wrote Hamlet?", "output": "William Shakespeare"}
    ]
}

def parse_examples(json_str):
    """Parse and validate JSON examples"""
    try:
        examples = json.loads(json_str)

        # Validate structure
        if not isinstance(examples, list):
            return None, "Examples must be a JSON array"

        for i, ex in enumerate(examples):
            if "input" not in ex or "output" not in ex:
                return None, f"Example {i+1} missing 'input' or 'output' field"

        return examples, None
    except json.JSONDecodeError as e:
        return None, f"Invalid JSON: {str(e)}"

def convert_to_dspy_examples(examples):
    """Convert to DSPy Example format"""
    return [
        dspy.Example(text=ex["input"], category=ex["output"]).with_inputs("text")
        for ex in examples
    ]
```

**Validation:**
- Valid JSON parses successfully
- Invalid JSON shows clear error messages
- Default examples load correctly
- Examples convert to DSPy format

---

### Step 5: Implement Basic Persistence [Light - 45 min]

**Tasks:**
- Create SQLite database with optimizations table
- Implement save/load functions
- Add history sidebar showing last 10 runs
- Enable clicking history items to reload results
- Auto-save after each optimization

**Database Schema:**
```sql
CREATE TABLE optimizations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_prompt TEXT NOT NULL,
    optimized_prompt TEXT NOT NULL,
    task_type TEXT,
    config JSON,
    metrics JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_created_at ON optimizations(created_at DESC);
```

**Code Checkpoint:**
```python
# database.py
import sqlite3
import json
from datetime import datetime

DB_PATH = "data/optimizations.db"

def init_db():
    """Initialize database"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS optimizations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_prompt TEXT NOT NULL,
            optimized_prompt TEXT NOT NULL,
            task_type TEXT,
            config TEXT,
            metrics TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_optimization(original, optimized, task_type, config, metrics):
    """Save optimization result"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO optimizations (original_prompt, optimized_prompt, task_type, config, metrics) VALUES (?, ?, ?, ?, ?)",
        (original, optimized, task_type, json.dumps(config), json.dumps(metrics))
    )
    conn.commit()
    conn.close()

def get_history(limit=10):
    """Get recent optimizations"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(
        "SELECT id, original_prompt, created_at FROM optimizations ORDER BY created_at DESC LIMIT ?",
        (limit,)
    )
    results = cursor.fetchall()
    conn.close()
    return results
```

**Validation:**
- Database creates on first run
- Optimizations save successfully
- History displays correctly
- Clicking history items loads data

---

### Step 6: Add Comparison Testing [Medium - 60 min]

**Tasks:**
- Add "Test Both" section below optimization results
- User inputs new test cases
- Run both prompts on test cases
- Display side-by-side outputs
- Calculate simple quality metrics (exact match, similarity)

**Code Checkpoint:**
```python
# Add to app.py after optimization results
if 'optimized_result' in st.session_state:
    st.divider()
    st.header("3️⃣ Test & Compare")

    test_input = st.text_input("Enter test input:")

    if st.button("Run Comparison"):
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Original Output")
            original_output = run_prompt(original_prompt, test_input)
            st.write(original_output)

        with col2:
            st.subheader("Optimized Output")
            optimized_output = run_prompt(optimized_prompt, test_input)
            st.write(optimized_output)
```

**Validation:**
- Test inputs processed by both prompts
- Outputs display side-by-side
- Performance metrics calculated
- Results visually distinguishable

---

### Step 7: Basic Error Handling + Loading States [Light - 30 min]

**Tasks:**
- Wrap all API calls in try/catch blocks
- Add specific error messages for common failures
- Implement Streamlit spinners for long operations
- Add rate limiting warnings
- Validate all user inputs before processing

**Error Scenarios:**
```python
# Error handling patterns
try:
    optimized = optimize_prompt(examples)
except dspy.OpenAIRateLimitError:
    st.error("⚠️ OpenAI rate limit reached. Please wait 60 seconds and try again.")
except dspy.OpenAIAuthError:
    st.error("❌ Invalid OpenAI API key. Check your .env file.")
except Exception as e:
    st.error(f"❌ Optimization failed: {str(e)}")
    st.info("Try reducing the number of training examples or using a simpler task.")
```

**Validation:**
- Invalid API keys show clear errors
- Rate limits handled gracefully
- All errors have actionable messages
- App never crashes from exceptions

---

### Step 8: Deployment Configuration [Light - 30 min]

**Tasks:**
- Generate requirements.txt with pinned versions
- Create comprehensive README with setup instructions
- Add .env.example with all required variables
- Configure Streamlit deployment settings
- Test fresh installation in clean environment

**Files to Create:**

```txt
# requirements.txt
streamlit==1.31.0
dspy-ai==2.4.9
openai==1.12.0
python-dotenv==1.0.0
```

```toml
# .streamlit/config.toml
[theme]
primaryColor="#FF4B4B"
backgroundColor="#FFFFFF"
secondaryBackgroundColor="#F0F2F6"
textColor="#262730"
font="sans serif"

[server]
maxUploadSize=5
enableXsrfProtection=true
```

```bash
# .env.example
OPENAI_API_KEY=your_openai_api_key_here
DEFAULT_MODEL=gpt-4
MAX_EXAMPLES=10
```

**Validation:**
- Fresh install works from requirements.txt
- README instructions are complete and accurate
- Deployment to Streamlit Cloud succeeds
- Environment variables load correctly

---

## File Structure (Detailed)

```
prompt-optimizer-mvp/
├── app.py                          # Main streamlit application (300-400 lines)
│   ├── UI layout and components
│   ├── User input handling
│   ├── Optimization trigger logic
│   └── Results display
│
├── dspy_optimizer.py               # DSPy optimization logic (150-200 lines)
│   ├── DSPy configuration
│   ├── Signature definitions
│   ├── BootstrapFewShot setup
│   ├── Optimization execution
│   └── Metrics calculation
│
├── database.py                     # SQLite operations (100-150 lines)
│   ├── Database initialization
│   ├── Save optimization results
│   ├── Load history
│   └── Query utilities
│
├── utils.py                        # Helper functions (100-150 lines)
│   ├── JSON parsing and validation
│   ├── Example format conversion
│   ├── Default templates
│   └── Error formatting
│
├── requirements.txt                # Python dependencies (5-10 lines)
├── .env.example                    # Environment template (3-5 lines)
├── .gitignore                      # Git ignore patterns
│
├── .streamlit/
│   └── config.toml                # Streamlit configuration
│
├── data/                           # Data directory (gitignored)
│   ├── optimizations.db           # SQLite database
│   └── default_examples.json      # Default validation examples
│
└── README.md                       # Setup and usage guide
    ├── Quick start instructions
    ├── Environment setup
    ├── Usage examples
    └── Deployment guide
```

**Total Estimated Lines of Code:** ~700-1000 lines (very manageable for MVP)

---

## Dependencies (Complete List)

### Core Dependencies
```
dspy-ai==2.4.9              # DSPy framework
streamlit==1.31.0            # Web UI framework
openai==1.12.0               # OpenAI API client
python-dotenv==1.0.0         # Environment management
```

### Standard Library (No Install Needed)
```
sqlite3                      # Database
json                         # JSON parsing
os                           # Environment variables
datetime                     # Timestamps
typing                       # Type hints
```

### Optional Future Additions
```
anthropic                    # Claude API support
pandas                       # Better data display
plotly                       # Interactive charts
pytest                       # Testing framework
```

---

## Risks & Mitigations (Expanded)

### Risk 1: DSPy optimization takes too long (>2 min)
**Impact:** High - Users will abandon during loading
**Probability:** Medium - Depends on example count and API latency
**Mitigation:**
- Default to 3 examples (30-45 second optimization)
- Add progress indicators with estimated time
- Implement "Quick Mode" with max_bootstrapped_demos=1
- Cache optimization results to avoid re-running
- Add "Cancel" button for long-running optimizations
- Show sample output after each bootstrap iteration

### Risk 2: OpenAI API rate limits during optimization
**Impact:** High - Breaks core functionality
**Probability:** Medium - Especially for free-tier users
**Mitigation:**
- Implement exponential backoff (wait 10s, 30s, 60s)
- Reduce default example count to 3
- Add clear error messages: "Rate limit hit, retrying in X seconds..."
- Provide "Retry" button instead of forcing page refresh
- Consider adding queue system for multiple users
- Display API usage estimates before optimization

### Risk 3: Users don't understand validation dataset format
**Impact:** Medium - Prevents successful optimization
**Probability:** High - JSON intimidates non-technical users
**Mitigation:**
- Provide 3 pre-loaded templates with "Load Example" buttons
- Show inline format example: `[{"input": "text", "output": "label"}]`
- Real-time JSON validation with specific error highlighting
- Visual form builder as alternative to JSON (future enhancement)
- Tutorial video or GIF showing format
- Allow CSV upload as simpler alternative

### Risk 4: Streamlit session state issues
**Impact:** Medium - Data loss between interactions
**Probability:** Medium - Streamlit reruns on every interaction
**Mitigation:**
- Store everything in SQLite immediately (single source of truth)
- Reload from database on each page load
- Minimize session_state usage (only for UI state)
- Use database IDs for referencing optimizations
- Add "Restore Last Session" button
- Log all operations for debugging

### Risk 5: DSPy output quality not noticeably better
**Impact:** High - Questions product value
**Probability:** Medium - Depends on use case and examples
**Mitigation:**
- Start with use cases where DSPy excels (classification, extraction)
- Show concrete metrics (accuracy improvement %)
- Provide before/after comparison on multiple test cases
- Set realistic expectations: "Typically 10-30% improvement"
- Allow manual editing of optimized prompt
- Add "Re-optimize" button with different parameters

### Risk 6: Deployment complexity on Streamlit Cloud
**Impact:** Low - Delays launch
**Probability:** Low - Streamlit Cloud is usually straightforward
**Mitigation:**
- Test deployment early (during Step 4-5)
- Use Streamlit Cloud's secrets management for API keys
- Keep dependencies minimal and well-documented
- Create deployment checklist in README
- Have fallback: Railway, Render, or Heroku

### Risk 7: Cost of OpenAI API calls during testing
**Impact:** Low-Medium - Development costs
**Probability:** High - Many test runs during development
**Mitigation:**
- Use GPT-3.5-turbo during development (10x cheaper)
- Implement local caching of API responses
- Use small validation sets (3 examples) during testing
- Add cost estimator before optimization runs
- Consider DSPy's built-in caching mechanisms

---

## Success Criteria (Expanded)

### Functional Requirements
- [ ] User can input custom prompt text (any length up to 4000 chars)
- [ ] User can select task type from dropdown (Classification, Summarization, Q&A)
- [ ] User can provide 3-10 validation examples in JSON format
- [ ] Optimization completes in <90 seconds for 5 examples
- [ ] Optimized prompt is visibly different from original
- [ ] Optimization shows measurable improvement metrics (>5% accuracy gain)
- [ ] Results display in clear side-by-side comparison
- [ ] Optimization history persists across sessions
- [ ] User can load previous optimizations from history
- [ ] Side-by-side testing works with new inputs

### Non-Functional Requirements
- [ ] Application loads in <3 seconds
- [ ] No crashes from invalid inputs or API errors
- [ ] Clear error messages for all failure scenarios
- [ ] Mobile-responsive UI (Streamlit default)
- [ ] Deployable to Streamlit Cloud with zero config beyond API key
- [ ] Total codebase <1000 lines
- [ ] README provides complete setup instructions

### Development Timeline
- [ ] Steps 1-2 complete in <2 hours (basic DSPy integration working)
- [ ] Steps 3-5 complete in <4 hours (full UI and persistence)
- [ ] Steps 6-8 complete in <2 hours (polish and deployment)
- [ ] Total development time: <8 hours from zero to deployed MVP

### User Experience
- [ ] First-time user can complete optimization without documentation
- [ ] Loading states prevent confusion during long operations
- [ ] Default examples work out of the box
- [ ] Results are actionable (user understands what changed and why)

### Business Validation
- [ ] At least 3 test users can successfully optimize prompts
- [ ] Optimized prompts show real improvement in user testing
- [ ] User feedback indicates value proposition is clear
- [ ] Deployment costs <$10/month for MVP scale

---

## Tactical Development Tips

### Hour-by-Hour Execution Plan

**Hour 1-2: Foundation**
- 30 min: Setup Python environment, install dependencies
- 30 min: Create basic Streamlit UI skeleton
- 30 min: Implement minimal DSPy integration
- 30 min: Test optimization with hardcoded examples

**Hour 3-4: Core Functionality**
- 60 min: Build complete UI with all input fields
- 30 min: Implement JSON example parsing
- 30 min: Connect UI to DSPy optimizer

**Hour 5-6: Persistence & Polish**
- 45 min: Add SQLite database and history
- 45 min: Implement comparison testing
- 30 min: Error handling and loading states

**Hour 7-8: Deployment**
- 30 min: Create deployment configuration
- 30 min: Write README and documentation
- 60 min: Deploy to Streamlit Cloud and test

### Development Best Practices

1. **Test continuously** - Run `streamlit run app.py` after every major change
2. **Commit often** - Git commit after completing each step
3. **Use st.write() for debugging** - Streamlit's print debugging is excellent
4. **Start with hardcoded data** - Don't build forms until logic works
5. **Deploy early** - Test on Streamlit Cloud by Hour 4-5

### Common Pitfalls to Avoid

- **Don't optimize prematurely** - Get it working, then make it fast
- **Don't build complex UI first** - Start with text inputs, polish later
- **Don't over-engineer database** - Single table is fine for MVP
- **Don't add too many features** - Stick to the 8 core steps
- **Don't skip error handling** - API failures WILL happen

---

## Post-MVP Enhancement Roadmap

Once MVP is validated, consider these additions:

### Phase 2 Enhancements (1-2 weeks)
- Add more DSPy optimizers (MIPRO, BayesianSignatureOptimizer)
- Support multiple LM providers (Anthropic, local models)
- CSV upload for validation examples
- Export optimized prompts (JSON, text file)
- Batch optimization (multiple prompts at once)

### Phase 3 Enhancements (1 month)
- User authentication and workspaces
- Prompt versioning and comparison
- A/B testing framework
- Integration with LangSmith/LangFuse for monitoring
- API endpoints for programmatic access

### Phase 4 Enhancements (2-3 months)
- Collaborative prompt libraries
- Custom DSPy modules and signatures
- Automated prompt testing pipelines
- Analytics dashboard for optimization trends
- Migration to PostgreSQL for scale

---

## Technical Debt Acknowledgments

This MVP intentionally incurs technical debt in these areas:

1. **No user authentication** - Single-user application
2. **Limited LM provider support** - OpenAI only
3. **Simple metrics** - Basic accuracy, no advanced evaluation
4. **No testing suite** - Manual testing only
5. **Minimal input validation** - Basic format checks
6. **SQLite instead of PostgreSQL** - Not production-scale
7. **No API layer** - UI-only access
8. **Limited customization** - Fixed DSPy parameters

These are acceptable tradeoffs for speed-to-market. Each can be addressed post-validation.

---

## Conclusion

This plan delivers a working DSPy prompt optimization tool in under 8 hours of development time. The architecture is intentionally simple, focusing on the fastest path to user validation. Every technical decision prioritizes speed and simplicity over scalability and features.

The result: A functional web application where users can input prompts, provide validation examples, and receive optimized prompts with measurable improvements - all with a clean UI and zero infrastructure complexity.

**Next Action:** Begin Step 1 (Setup DSPy + Streamlit Boilerplate)
