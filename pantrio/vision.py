from __future__ import annotations
import base64, json, os, re
from typing import Any
from pantrio.models import Ingredient
_ALLOWED_MEDIA_TYPES = {"image/jpeg","image/png","image/webp","image/gif"}
def _extract_json(text: str) -> dict[str, Any]:
    cleaned = re.sub(r"^\x60\x60\x60(?:json)?\\s*|\\s*\x60\x60\x60$", "", text.strip(), flags=re.IGNORECASE)
    try: value = json.loads(cleaned)
    except json.JSONDecodeError:
        start,end = cleaned.find("{"),cleaned.rfind("}")
        if start < 0 or end <= start: raise ValueError("Claude returned no valid JSON object.")
        value = json.loads(cleaned[start:end+1])
    if not isinstance(value,dict): raise ValueError("Expected a JSON object from Claude.")
    return value
def identify_ingredients(image_bytes: bytes, media_type: str, api_key: str | None = None, model: str | None = None) -> list[Ingredient]:
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not key: raise RuntimeError("Add ANTHROPIC_API_KEY to your .env file to analyse fridge photos.")
    if media_type not in _ALLOWED_MEDIA_TYPES: raise ValueError(f"Unsupported image type: {media_type}")
    if not image_bytes: raise ValueError("The uploaded image is empty.")
    try: import anthropic
    except ImportError as exc: raise RuntimeError("Install AI dependencies with: pip install -e ".[ai]"") from exc
    response = anthropic.Anthropic(api_key=key).messages.create(model=model or os.getenv("PANTRIO_VISION_MODEL","claude-3-5-sonnet-latest"),max_tokens=1400,temperature=0,system='Identify only visible food items; do not infer hidden items or expiry dates. Return JSON: {"ingredients":[{"name":string,"quantity":string,"category":string,"confidence":number,"expiry_hint":string}]}',messages=[{"role":"user","content":[{"type":"image","source":{"type":"base64","media_type":media_type,"data":base64.b64encode(image_bytes).decode("ascii")}},{"type":"text","text":"Inspect this fridge or pantry photo. List each distinct visible ingredient once, with cautious quantity and confidence estimates. Return JSON only."}]}])
    payload = _extract_json("\n".join(b.text for b in response.content if getattr(b,"type",None)=="text"))
    items = payload.get("ingredients",[])
    if not isinstance(items,list): raise ValueError("Claude's response did not contain an ingredients list.")
    return [Ingredient.from_dict(x) for x in items if isinstance(x,dict) and str(x.get("name","")).strip()]
