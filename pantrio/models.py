from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Any

@dataclass
class Ingredient:
    name: str
    quantity: str = ""
    category: str = "Other"
    confidence: float | None = None
    expiry_hint: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Ingredient":
        confidence = data.get("confidence")
        try: confidence = float(confidence) if confidence is not None else None
        except (TypeError, ValueError): confidence = None
        if confidence is not None: confidence = max(0.0, min(1.0, confidence))
        return cls(str(data.get("name", "")).strip(), str(data.get("quantity", "") or "").strip(), str(data.get("category", "Other") or "Other").strip(), confidence, str(data.get("expiry_hint", "") or "").strip())
    def to_dict(self): return asdict(self)

@dataclass
class MealSuggestion:
    name: str
    description: str
    ingredients: list[str]
    missing_ingredients: list[str]
    instructions: list[str]
    prep_minutes: int
    calories_per_serving: int
    protein_g: float
    estimated_cost_eur: float
    match_score: float
    dietary_tags: list[str] = field(default_factory=list)
    def to_dict(self): return asdict(self)

@dataclass
class MealPlan:
    meals: list[MealSuggestion]
    grocery_list: list[str]
    estimated_total_eur: float
    planning_method: str
    notes: list[str] = field(default_factory=list)
    def to_dict(self):
        return {"meals": [m.to_dict() for m in self.meals], "grocery_list": self.grocery_list, "estimated_total_eur": self.estimated_total_eur, "planning_method": self.planning_method, "notes": self.notes}
