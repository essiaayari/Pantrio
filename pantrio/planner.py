from __future__ import annotations
import re
from collections import Counter
from typing import Iterable
from pantrio.catalog import RECIPES
from pantrio.models import Ingredient, MealPlan, MealSuggestion

_SYNONYMS = {"tomatoes":"tomato","garbanzo beans":"chickpeas","chicken breast":"chicken","chicken thighs":"chicken","carrots":"carrot","potatoes":"potato","spinach leaves":"spinach","red onion":"onion","yellow onion":"onion","spring onion":"onion"}
def normalize_food_name(name: str) -> str:
    value = re.sub(r"\\s+", " ", name.lower().strip())
    return _SYNONYMS.get(value, value)
def _normalised_inventory(items: Iterable[str | Ingredient]) -> set[str]:
    return {normalize_food_name(item.name if isinstance(item, Ingredient) else str(item)) for item in items if (item.name if isinstance(item, Ingredient) else str(item)).strip()}
def _diet_is_compatible(recipe: dict, diet: str) -> bool:
    tags = set(recipe["dietary_tags"])
    if diet == "No restrictions": return True
    if diet == "Vegan": return "vegan" in tags
    if diet == "Vegetarian": return "vegetarian" in tags
    if diet == "Pescatarian": return "vegetarian" in tags or "pescatarian" in tags
    if diet == "Gluten-free": return "gluten-free" in tags
    if diet == "Dairy-free": return "dairy-free" in tags
    return True
def generate_demo_plan(ingredients: Iterable[str | Ingredient], dietary_preference: str = "No restrictions", excluded_ingredients: Iterable[str] | None = None, budget_eur: float = 12.0, servings: int = 2, max_meals: int = 3) -> MealPlan:
    inventory = _normalised_inventory(ingredients)
    if not inventory: raise ValueError("Add at least one ingredient before generating a meal plan.")
    excluded = {normalize_food_name(item) for item in (excluded_ingredients or []) if item.strip()}
    candidates = []
    for recipe in RECIPES:
        if not _diet_is_compatible(recipe, dietary_preference): continue
        recipe_ingredients = [normalize_food_name(item) for item in recipe["ingredients"]]
        if any(item in recipe_ingredients for item in excluded): continue
        missing = [item for item in recipe_ingredients if item not in inventory]
        candidates.append((len(recipe_ingredients)-len(missing), recipe, missing))
    if not candidates: raise ValueError("No demo recipes match these dietary restrictions. Try another preference or remove an exclusion.")
    candidates.sort(key=lambda row: (-row[0]/max(len(row[1]["ingredients"]),1), row[1]["estimated_cost_eur"], row[1]["prep_minutes"]))
    chosen, grocery, spent = [], Counter(), 0.0
    for matched, recipe, missing in candidates:
        cost = round(recipe["estimated_cost_eur"] * servings, 2)
        if chosen and spent + cost > budget_eur: continue
        score = matched / max(len(recipe["ingredients"]),1)
        chosen.append(MealSuggestion(recipe["name"],recipe["description"],recipe["ingredients"],missing,recipe["instructions"],recipe["prep_minutes"],recipe["calories_per_serving"],recipe["protein_g"],cost,round(score,2),recipe["dietary_tags"]))
        spent += cost; grocery.update(missing)
        if len(chosen) >= max_meals: break
    return MealPlan(chosen, sorted(grocery), round(spent,2), "Local demo planner", ["Demo mode: meals are selected from a small local recipe catalogue; no AI model was called.","Nutrition and cost figures are illustrative estimates; verify product labels and local prices.",f"Costs are estimated for {servings} serving(s) per suggested meal."])
