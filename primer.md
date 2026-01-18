# Project Primer

## Concept
A prompt optimization tool that uses DSPy to automatically optimize the language in prompts to get the best results. The tool should have an easy-to-use web interface where users can input prompts, configure optimization parameters, and view optimized results.

### Key Requirements
- DSPy integration for prompt optimization
- Web interface for ease of use
- Ability to input and test prompts
- View optimization results and metrics
- Compare original vs optimized prompts

## Status
Phase: COMPLETE
Selected Plan: #1 Speed-Optimized (85% success probability)

## Last Updated
2026-01-18

## Completed Work
- [x] Generated 5 implementation plans (Speed, Security, Scalability, UX, Maintainability)
- [x] Judge evaluation complete - selected Speed-Optimized plan
- [x] Phase 1: Project setup complete (requirements.txt, .env.example, .gitignore, .streamlit)
- [x] Phase 2: Core DSPy integration complete (dspy_optimizer.py)
- [x] Phase 3: Streamlit UI complete (app.py with templates, validation, results display)
- [x] Phase 4: Database module complete and integrated (database.py wired into app.py)
- [x] Phase 6: Deployment config complete (README, docs, config)
- [x] Test files created (test_optimizer.py, test_database_utils.py, test_integration.py)

## Remaining Work
All tasks complete!
- [x] Integrate database.py caching into app.py
- [x] Add history sidebar showing recent optimizations
- [x] Add comparison testing section (run both prompts on new inputs)

## Architecture Decisions

### Selected Stack
- **Frontend/Backend:** Streamlit (Python-native, single-file deployment)
- **DSPy Optimizer:** BootstrapFewShot (fast, 20-60 sec optimization)
- **Database:** SQLite (zero infrastructure, local persistence)
- **LLM Provider:** OpenAI GPT-4/GPT-3.5-turbo (via DSPy)
- **Configuration:** python-dotenv for environment variables

### Key Design Decisions
1. **Streamlit over React:** Eliminates 70% development overhead, no separate frontend build
2. **BootstrapFewShot only:** Fastest optimizer, completes in 20-60 seconds
3. **SQLite + JSON:** Zero infrastructure setup, perfect for MVP scale
4. **Monorepo single-app:** Simple debugging, single deployment artifact

### File Structure (Planned)
```
prompt-optimizer-mvp/
├── app.py                # Main Streamlit application
├── dspy_optimizer.py     # DSPy optimization logic
├── database.py           # SQLite operations
├── utils.py              # Helper functions
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── .streamlit/config.toml # Streamlit configuration
└── data/
    └── optimizations.db  # SQLite database
```

## How to Resume
If context is cleared:
1. Read this primer.md for project state
2. Read todo.md for pending tasks
3. Check tasks/ for completed work details
4. Resume from first incomplete task
