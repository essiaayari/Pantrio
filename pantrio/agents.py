from __future__ import annotations
import json, os, re
from typing import Any
from pantrio.models import MealPlan, MealSuggestion
def _extract_json(text: str) -> dict[str,Any]:
    cleaned=re.sub(r"^\x60\x60\x60(?:json)?\\s*|\\s*\x60\x60\x60$","",text.strip(),flags=re.I)
    try: data=json.loads(cleaned)
    except json.JSONDecodeError:
        a,b=cleaned.find("{"),cleaned.rfind("}")
        if a<0 or b<=a: raise ValueError("The CrewAI output did not contain a JSON object.")
        data=json.loads(cleaned[a:b+1])
    if not isinstance(data,dict): raise ValueError("The CrewAI output must be a JSON object.")
    return data
def generate_with_crewai(ingredients, dietary_preference, excluded_ingredients, budget_eur, servings, max_meals=3) -> MealPlan:
    if not os.getenv("ANTHROPIC_API_KEY"): raise RuntimeError("ANTHROPIC_API_KEY is required for CrewAI mode.")
    try: from crewai import Agent,Crew,LLM,Process,Task
    except ImportError as exc: raise RuntimeError('Install AI dependencies with: pip install -e ".[ai]"') from exc
    model=os.getenv("PANTRIO_CREW_MODEL","anthropic/claude-3-5-sonnet-latest")
    llm=LLM(model=model,temperature=0.2)
    inventory=json.dumps([x.to_dict() for x in ingredients],ensure_ascii=False)
    excluded=", ".join(excluded_ingredients) or "None"
    nutrition=Agent(role="Nutrition Analyst",goal="Assess dietary fit and give cautious nutrition context.",backstory="A careful analyst who avoids medical claims and flags uncertainty.",llm=llm,verbose=False,allow_delegation=False)
    planner=Agent(role="Meal Planning Specialist",goal="Design practical meals using available ingredients.",backstory="A resourceful home cook who prioritises pantry ingredients.",llm=llm,verbose=False,allow_delegation=False)
    grocery=Agent(role="Budget and Grocery Coordinator",goal="Consolidate missing items and respect the budget.",backstory="An economical shopping planner.",llm=llm,verbose=False,allow_delegation=False)
    t1=Task(description=f"Review inventory and dietary constraints. Avoid medical or allergy guarantees. Inventory: {inventory}. Diet: {dietary_preference}. Exclusions: {excluded}. Servings: {servings}.",expected_output="A concise compatibility assessment.",agent=nutrition)
    t2=Task(description=f"Design up to {max_meals} meals using the inventory. Include ingredients, missing items, steps, prep time, approximate nutrition and cost, match score. Inventory: {inventory}. Diet: {dietary_preference}. Exclusions: {excluded}. Budget EUR: {budget_eur}. Servings: {servings}.",expected_output="A structured draft of meal suggestions.",agent=planner,context=[t1])
    schema='{"meals":[{"name":string,"description":string,"ingredients":[string],"missing_ingredients":[string],"instructions":[string],"prep_minutes":integer,"calories_per_serving":integer,"protein_g":number,"estimated_cost_eur":number,"match_score":number,"dietary_tags":[string]}],"grocery_list":[string],"estimated_total_eur":number,"notes":[string]}'
    t3=Task(description=f"Return ONLY valid JSON matching this schema: {schema}. Consolidate grocery items and do not invent precision. Budget EUR: {budget_eur}; servings: {servings}.",expected_output="Only a valid JSON object.",agent=grocery,context=[t1,t2])
    result=Crew(agents=[nutrition,planner,grocery],tasks=[t1,t2,t3],process=Process.sequential,verbose=False).kickoff()
    payload=_extract_json(str(getattr(result,"raw",result)))
    meals=[]
    for x in payload.get("meals",[]):
        if isinstance(x,dict) and x.get("name"):
            meals.append(MealSuggestion(str(x["name"]),str(x.get("description","")),[str(v) for v in x.get("ingredients",[])],[str(v) for v in x.get("missing_ingredients",[])],[str(v) for v in x.get("instructions",[])],max(0,int(x.get("prep_minutes",0))),max(0,int(x.get("calories_per_serving",0))),max(0,float(x.get("protein_g",0))),max(0,float(x.get("estimated_cost_eur",0))),max(0,min(1,float(x.get("match_score",0)))),[str(v) for v in x.get("dietary_tags",[])]))
    if not meals: raise ValueError("CrewAI returned no usable meal suggestions. Try demo mode or run again.")
    groceries=sorted({str(v) for v in payload.get("grocery_list",[]) if str(v).strip()})
    notes=[str(v) for v in payload.get("notes",[])]
    notes.append("AI estimates may be inaccurate; verify ingredients, allergens, prices and nutrition.")
    return MealPlan(meals[:max_meals],groceries,round(max(0,float(payload.get("estimated_total_eur",sum(m.estimated_cost_eur for m in meals)))),2),f"CrewAI multi-agent workflow ({model})",notes)
