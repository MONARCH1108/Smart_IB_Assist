> **Future stock market data integration:** [Equibles](https://equibles.com) - a stock market data API planned for richer, more reliable real-time and historical market data.

# Smart-IB-Assist

Smart-IB-Assist is an AI-powered, agentic research and decision-support platform for investment bankers, venture capitalists, private equity teams, corporate development professionals, and other users who need fast, structured company analysis.

The project combines company profiles, financial statements, market data, and recent news in a cached company-state model. It then uses a Gemini-powered agent to identify a user's intent and answer single-company or multi-company research questions from relevant stored context.

## Features

- **Intent-aware chat:** Routes requests as general chat, a single-company research task, a multi-company comparison, or a clarification prompt.
- **Company research pipeline:** Builds a consolidated company profile from public and market data sources.
- **Single-company analysis:** Retrieves relevant sections from a cached company state and generates a grounded response.
- **Multi-company comparisons:** Loads multiple company states and compares the retrieved context.
- **Seven-day cache:** Reuses saved company data and refreshes it after the configured staleness period.
- **JSON-safe company memory:** Persists research results as portable JSON with normalized and safe serialized values.
- **Market risk summaries:** Calculates daily and annualized volatility, maximum drawdown, and recent trading activity.
- **News collection:** Deduplicates recent articles from supported news providers.

## How It Works

1. The agent in `Backend/orchestrator.py` receives a user prompt.
2. Gemini classifies the prompt as `CHAT`, `COMPANY:<name>`, `MULTI_COMPANY:<name1>,<name2>`, or `CLARIFY`.
3. For company research, the pipeline collects:
   - Company identity and profile information from Wikipedia
   - Normalized financial and valuation data from Yahoo Finance
   - Historical prices and risk metrics from Yahoo Finance market data
   - Recent English-language news from NewsAPI and GNews
4. The resulting company state is saved under `Backend/company_agents/memory/storage/companies/`.
5. The query engine loads the relevant company state, retrieves context related to the question, and asks Gemini to produce the answer.

## Technology Stack

- **Language:** Python
- **LLM:** Google Gemini
- **Agent and orchestration:** LangGraph and LangChain
- **Financial data:** Yahoo Finance through `yfinance`
- **Company profiles:** Wikipedia
- **News:** NewsAPI and GNews
- **Data processing:** Pandas and NumPy
- **Persistence:** JSON company-state files
- **Optional services:** FastAPI and Uvicorn

## Data Sources

| Source | Current use |
| --- | --- |
| Wikipedia | Company profile, summary, founding details, headquarters, industry, products, and key people |
| Yahoo Finance | Ticker resolution, financial statements, valuations, historical prices, volatility, and drawdowns |
| NewsAPI | Recent company news |
| GNews | Recent company news |
| Google Gemini | Intent classification and generated analysis |
| [Equibles](https://equibles.com) | Planned integration for enhanced stock market data |

Equibles is not yet connected to the research pipeline. The planned integration is intended to add more consistent API-based real-time and historical stock market data while preserving existing fallback and cached behavior.

## Project Structure

```text
Smart_IB_Assist/
├── Backend/
│   ├── orchestrator.py
│   ├── utils/
│   └── company_agents/
│       ├── agent.py
│       ├── llm/
│       ├── memory/
│       │   └── storage/
│       │       └── companies/
│       ├── query_engine/
│       ├── multi_query_engine/
│       └── research/
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.10 or newer
- A Google Gemini API key
- Optional NewsAPI and GNews API keys
- Internet access for company, market, and news data

## Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/MONARCH1108/Smart_IB_Assist.git
cd Smart_IB_Assist

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
NEWS_API_KEY=your_newsapi_key
GNEWS_API_KEY=your_gnews_api_key
```

`GEMINI_API_KEY` is required. News keys are optional; if one is omitted or unavailable, that provider is skipped.

Before running on a machine with a different path layout, update the `COMPANIES_STORAGE_PATH` constants in:

- `Backend/company_agents/query_engine/pipeline.py`
- `Backend/company_agents/multi_query_engine/multi_pipeline.py`

The configured path should point to `Backend/company_agents/memory/storage/companies`.

## Usage

Run the interactive agent from the `Backend` directory:

```bash
cd Backend
python orchestrator.py
```

Example prompts:

```text
Give me an overview of Microsoft
Compare Apple and Microsoft
What are Google's recent growth and profitability trends?
Explain the risks for Nvidia
```

The agent prints a response for each prompt and can be stopped with `exit`.

## Future Roadmap

- Integrate [Equibles](https://equibles.com) for stock market data
- Add configurable Equibles API credentials
- Support real-time quotes and richer historical datasets
- Add a web or desktop interface
- Add valuation models and scenario analysis
- Improve source citations and traceability
- Add automated tests and CI
- Add private-company data support

## Security and API Limits

- Do not commit API keys or `.env` files.
- Yahoo Finance, Wikipedia, NewsAPI, GNews, and Equibles may impose usage or availability limits.
- News and market data can be delayed or incomplete.
- Cached company states are refreshed after seven days.
- Generated investment research is decision support, not financial advice.

## Contributing

Contributions are welcome. For focused changes:

1. Fork the repository.
2. Create a feature branch.
3. Make the implementation and documentation changes.
4. Run targeted tests or manual checks.
5. Open a pull request describing the data sources and behavior affected.
