# 🥑 Pantrio — AI-Powered Pantry & Meal Planning Assistant

**From fridge to food plan.** Pantrio is a multimodal meal-planning prototype that turns a fridge or pantry photo into an ingredient inventory, then helps create meal suggestions around dietary preferences, available ingredients, and a budget.

## What it does

- **Fridge image recognition:** sends an uploaded image to Claude Vision and extracts visible ingredients into a structured inventory.
- **Editable pantry inventory:** lets users review recognised ingredients or add items manually.
- **Multi-agent meal planning:** uses CrewAI to coordinate three specialised roles: Nutrition Analyst, Meal Planning Specialist, and Budget & Grocery Coordinator.
- **Personalised suggestions:** considers dietary preference, excluded ingredients, servings, pantry match, and budget.
- **Consolidated shopping list:** identifies ingredients missing from the pantry.
- **Food product lookup:** optionally queries Open Food Facts for packaged-food nutrition information.
- **Offline demo mode:** includes a small local recipe catalogue, so the app can be explored without API credentials.

## Application preview

The Streamlit interface is organised into three steps:

1. Build a pantry by uploading a fridge photo or entering ingredients.
2. Choose dietary preferences, exclusions, servings, and budget.
3. Generate meal suggestions and a consolidated shopping list.

## Architecture

```mermaid
flowchart TD
    A[Fridge / Pantry Photo] --> B[Claude Vision]
    B --> C[Structured Ingredient Inventory]
    D[Manual Ingredient Entry] --> C
    C --> E[CrewAI Orchestrator]
    E --> F[Nutrition Analyst]
    F --> G[Meal Planning Specialist]
    G --> H[Budget & Grocery Coordinator]
    H --> I[Meal Plan + Shopping List]
    C --> J[Local Demo Planner]
    J --> I
    K[Open Food Facts API] -. Optional product lookup .-> L[Food Nutrition Details]
```

### Multi-agent roles

| Agent | Responsibility |
|---|---|
| Nutrition Analyst | Reviews dietary preferences and provides cautious nutrition context. |
| Meal Planning Specialist | Proposes practical meals that prioritise ingredients already available. |
| Budget & Grocery Coordinator | Consolidates missing ingredients and checks the requested budget. |

CrewAI runs these tasks sequentially. If AI credentials are not configured, Pantrio uses a deterministic local planner instead.

## Tech stack

- **Python** — application logic and services
- **Streamlit** — interactive web interface
- **Anthropic Claude API / Vision** — image-based ingredient recognition
- **CrewAI** — multi-agent orchestration
- **Open Food Facts API** — optional packaged-food product lookup
- **unittest / pytest** — automated tests

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/essiaayari/Pantrio.git
cd Pantrio
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -e .
```

For live Claude Vision and CrewAI features, install the AI extra as well:

```bash
pip install -e ".[ai]"
```

### 4. Configure API access (optional)

Copy `.env.example` to `.env` and add your Anthropic API key:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
PANTRIO_USE_CREWAI=1
```

The local demo planner works without an API key. Claude Vision image analysis and CrewAI-powered planning require a valid Anthropic API key. API usage may incur charges according to the provider's pricing.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Configuration

| Variable | Description | Default |
|---|---|---|
| `ANTHROPIC_API_KEY` | Anthropic API key for live AI features | Not set |
| `PANTRIO_VISION_MODEL` | Claude model used for image recognition | `claude-3-5-sonnet-latest` |
| `PANTRIO_CREW_MODEL` | LLM identifier used by CrewAI | `anthropic/claude-3-5-sonnet-latest` |
| `PANTRIO_USE_CREWAI` | Enables CrewAI mode in the app | `0` |

## Important limitations

- Image recognition depends on the configured Anthropic API and can miss or misidentify items. Review the inventory before planning.
- The built-in demo planner uses a small hand-written recipe catalogue; it is not an AI-generated recommendation engine.
- Nutrition and cost values in the demo catalogue are illustrative estimates, not verified dietary advice or live supermarket prices.
- Open Food Facts data may be incomplete or user-contributed and is intended for packaged-product lookup.
- Pantrio is an educational portfolio prototype, not a medical, allergy-safety, or food-safety service. Always verify labels and preparation guidance.

## Roadmap

- [x] Streamlit application and editable pantry inventory
- [x] Claude Vision image-recognition integration
- [x] CrewAI multi-agent planning workflow
- [x] Local demo planner without API credentials
- [x] Budget-aware grocery list generation
- [x] Open Food Facts product lookup helper
- [x] Unit tests and GitHub Actions workflow
- [ ] Persistent user pantry and expiry-date tracking
- [ ] More extensive recipe and nutrition data sources
- [ ] Deployment with secure secrets management

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
