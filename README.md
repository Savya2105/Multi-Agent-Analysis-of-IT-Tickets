# IT Ticket Analysis System

A multi-agent system for automated analysis of IT support tickets, featuring sentiment analysis, root cause identification, solution quality evaluation, and comprehensive reporting. Includes a Streamlit dashboard for interactive analytics.

## Features

- **Sentiment Analysis**: Detects customer sentiment using transformer models.
- **Root Cause Analysis**: Identifies likely root causes with NLP, RAG, and LLMs.
- **Solution Quality Evaluation**: Scores solution effectiveness, timeliness, and customer satisfaction.
- **Comprehensive Reporting**: Generates PDF/HTML reports with analytics, insights, and visualizations.
- **Streamlit Dashboard**: Interactive dashboard for exploring ticket analytics and trends.
- **Batch & Individual Processing**: Supports both single-ticket and batch workflows.
- **Extensible Orchestration**: Modular controllers (simple and LangGraph-based).

## Project Structure

```
.
├── main.py                  # Main script (simple controller)
├── langmain.py              # Main script (LangGraph orchestrator)
├── streamlit_app.py         # Streamlit dashboard
├── requirements.txt         # Python dependencies
├── setup.py                 # Setup script (installs deps, downloads models)
├── agents/
│   ├── base_agent.py
│   ├── sentiment_agent.py
│   ├── root_cause_agent.py
│   ├── solution_evaluator.py
│   └── report_generator.py
├── memory/
│   └── shared_memory.py
├── orchestration/
│   ├── simple_controller.py
│   └── langgraph_orchestrator.py
└── reports/
    └── generated/           # Generated PDF/HTML reports
```

## Quickstart

### 1. Install Requirements

```sh
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Or use the setup script (recommended):

```sh
python setup.py
```

### 2. Download Required Models

The setup script will attempt to download spaCy and HuggingFace models. If needed, run:

```sh
python -m spacy download en_core_web_sm
python -c "from transformers import pipeline; pipeline('sentiment-analysis', model='siebert/sentiment-roberta-large-english')"
```

### 3. Set Environment Variables

For LLM-powered features (optional):

```sh
export GEMINI_API_KEY=your_google_gemini_api_key
```

### 4. Run Main Analysis Script

To process sample tickets and generate reports:

```sh
python main.py
```

Or to use the LangGraph orchestrator:

```sh
python langmain.py
```

### 5. Launch the Dashboard

```sh
streamlit run streamlit_app.py
```

## Usage

- **main.py**: Processes sample tickets, generates reports, and prints summary statistics.
- **langmain.py**: Uses advanced LangGraph orchestration for ticket analysis.
- **streamlit_app.py**: Interactive dashboard for exploring analytics, processing new tickets, and generating reports.

## Reports

Generated reports are saved in `reports/generated/` as PDF and (optionally) HTML files.

## Customization

- Add or modify agents in the `agents/` directory.
- Adjust orchestration logic in `orchestration/simple_controller.py` or `orchestration/langgraph_orchestrator.py`.
- Extend the dashboard in `streamlit_app.py`.

## Requirements

See [requirements.txt](requirements.txt) for all dependencies.

## Troubleshooting

- Ensure all required models are downloaded.
- Set environment variables for LLM features.
- Check `logs/` for detailed logs if errors occur.
- Database and vector store files are in `db/`.

## License

MIT License

---

**Authors:**  
- [Savya Mishra](https://github.com/Savya2105)
