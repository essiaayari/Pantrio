# 🥑 Pantrio — AI-Powered Pantry & Meal Planning Assistant

**From fridge to food plan.** Pantrio is a multimodal meal-planning prototype that turns a fridge or pantry photo into an ingredient inventory, then helps create meal suggestions around dietary preferences, available ingredients, and a budget.

## Features
- Claude Vision image recognition for visible ingredients in fridge/pantry photos.
- Editable ingredient inventory and manual entry.
- CrewAI workflow with Nutrition Analyst, Meal Planning Specialist, and Budget & Grocery Coordinator.
- Personalised meal suggestions based on diet, excluded ingredients, servings, pantry match, and budget.
- Consolidated grocery list and JSON meal-plan export.
- Optional Open Food Facts lookup for packaged-food nutrition.
- Offline demo planner with a local recipe catalogue; no API key required.

## Architecture
```mermaid
flowchart TD
 A[Fridge photo] --> B[Claude Vision]
 B --> C[Ingredient inventory]
 D[Manual entry] --> C
 C --> E[CrewAI orchestrator]
 E --> F[Nutrition analyst]
 F --> G[Meal planner]
 G --> H[Budget and grocery coordinator]
 H --> I[Meal plan and shopping list]
 C --> J[Local demo planner]
 J --> I
 K[Open Food Facts] -. Optional lookup .-> L[Product nutrition]
```

## Tech stack
Python · Streamlit · Anthropic Claude Vision · CrewAI · Open Food Facts API · unittest / pytest

## Run locally
```bash
git clone https://github.com/essiaayari/Pantrio.git
cd Pantrio
python -m venv .venv
```

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:
```bash
source .venv/bin/activate
```

Install and launch:
```bash
python -m pip install --upgrade pip
pip install -e .
streamlit run app.py
```

The local demo planner works without API credentials. For live Claude Vision and CrewAI, install the optional AI dependencies and configure your key:
```bash
pip install -e ".[ai]"
```

Copy `.env.example` to `.env` and set:
```env
ANTHROPIC_API_KEY=your_anthropic_api_key_here
PANTRIO_USE_CREWAI=1
```

Never commit your API key. Live API usage may incur provider charges.

## Tests
```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs unit tests on pushes and pull requests to `main`.

## Limitations
- Vision can miss or misidentify items; review the inventory.
- Demo meals come from a small hand-written catalogue, not a live generative model.
- Demo nutrition and prices are illustrative estimates, not verified nutrition advice or live supermarket prices.
- Open Food Facts entries may be incomplete or user-contributed.
- This is an educational portfolio prototype, not a medical, allergy-safety, or food-safety service. Always verify labels and preparation guidance.

## Roadmap
- [x] Streamlit UI and editable pantry
- [x] Claude Vision integration
- [x] CrewAI multi-agent workflow
- [x] Offline demo mode
- [x] Budget-aware grocery list
- [x] Open Food Facts helper
- [x] Unit tests and GitHub Actions
- [ ] Persistent inventory and expiry tracking
- [ ] Expanded recipe/nutrition sources
- [ ] Deployment with secure secrets

## License
MIT. See [LICENSE](LICENSE).
