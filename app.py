from __future__ import annotations
import json, os
import streamlit as st
from dotenv import load_dotenv
from pantrio.agents import generate_with_crewai
from pantrio.models import Ingredient
from pantrio.open_food_facts import search_food_products
from pantrio.planner import generate_demo_plan
from pantrio.vision import identify_ingredients
load_dotenv()
st.set_page_config(page_title="Pantrio | Your kitchen, intelligently planned",page_icon="🥑",layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}.stApp{background:linear-gradient(180deg,#f8faf6,#f5f7f2)}
h1,h2,h3{font-family:'Manrope',sans-serif;color:#20352b}.hero{padding:1.4rem 1.6rem;border-radius:22px;background:linear-gradient(115deg,#183f32,#356b4e);color:white;margin-bottom:1.2rem}
.hero h1{color:white;font-size:2.2rem;margin:0}.hero p{color:#e4f0e7;margin:.4rem 0 0}.meal-card{background:white;border:1px solid #e5ebe3;border-radius:18px;padding:1rem;margin-bottom:.85rem}
div[data-testid="stMetric"]{background:white;border:1px solid #e6ece4;padding:12px;border-radius:14px}[data-testid="stSidebar"]{background:#eef3eb}
</style>""",unsafe_allow_html=True)
if "ingredients" not in st.session_state: st.session_state.ingredients=[]
if "plan" not in st.session_state: st.session_state.plan=None
api_ready=bool(os.getenv("ANTHROPIC_API_KEY")); crew_enabled=os.getenv("PANTRIO_USE_CREWAI","0").strip()=="1"
with st.sidebar:
 st.markdown("## 🥑 Pantrio");st.caption("From fridge to food plan.");st.markdown("---");st.markdown("**AI connections**")
 st.write("🟢 Claude API connected" if api_ready else "⚪ Claude API not configured")
 st.write("🟢 CrewAI enabled" if api_ready and crew_enabled else "⚪ CrewAI demo fallback")
 st.caption("Local demo mode works without API credentials.")
 st.caption("Educational prototype: verify allergens, food safety, nutrition and prices.")
st.markdown('<div class="hero"><h1>Make the most of what’s in your fridge.</h1><p>Recognise ingredients, reduce food waste, and plan meals around your preferences and budget.</p></div>',unsafe_allow_html=True)
left,right=st.columns([1.05,.95],gap="large")
with left:
 st.subheader("1. Build your pantry")
 photo=st.file_uploader("Upload a fridge or pantry photo",type=["jpg","jpeg","png","webp"])
 if photo:
  st.image(photo,caption="Your uploaded kitchen photo",use_container_width=True)
  if st.button("✨ Analyse photo with Claude Vision",disabled=not api_ready,use_container_width=True):
   with st.spinner("Looking for visible ingredients…"):
    try:
     st.session_state.ingredients=identify_ingredients(photo.getvalue(),photo.type);st.session_state.plan=None
     st.success(f"Found {len(st.session_state.ingredients)} ingredient(s). Review the list.")
    except Exception as e: st.error(f"Image analysis failed: {e}")
 if photo and not api_ready: st.info("Photo recognition requires an Anthropic API key. Manual entry and demo planning remain available.")
 manual=st.text_input("Or enter ingredients, separated by commas",placeholder="eggs, spinach, tomatoes, rice")
 if st.button("Add ingredients",use_container_width=True):
  names=[x.strip() for x in manual.split(",") if x.strip()]
  existing={x.name.casefold() for x in st.session_state.ingredients}
  st.session_state.ingredients.extend(Ingredient(x,category="Manually added") for x in names if x.casefold() not in existing)
  st.session_state.plan=None
 if st.button("Load sample pantry",use_container_width=True):
  st.session_state.ingredients=[Ingredient("eggs","6","Dairy & eggs",1),Ingredient("spinach","1 bag","Vegetables",1),Ingredient("tomatoes","4","Vegetables",1),Ingredient("chickpeas","1 can","Canned goods",1),Ingredient("rice","500 g","Grains",1),Ingredient("onion","2","Vegetables",1),Ingredient("garlic","1 bulb","Vegetables",1)]
  st.session_state.plan=None
 if st.session_state.ingredients:
  st.markdown("**Current inventory**")
  for i,item in enumerate(st.session_state.ingredients):
   c1,c2=st.columns([4,1]);c1.write(f"{item.name} · {item.quantity}" if item.quantity else item.name)
   if c2.button("✕",key=f"remove_{i}"): st.session_state.ingredients.pop(i);st.session_state.plan=None;st.rerun()
  if st.button("Clear inventory"): st.session_state.ingredients=[];st.session_state.plan=None;st.rerun()
with right:
 st.subheader("2. Set your preferences")
 diet=st.selectbox("Dietary preference",["No restrictions","Vegetarian","Vegan","Pescatarian","Gluten-free","Dairy-free"])
 excluded=st.text_input("Ingredients to avoid",placeholder="peanuts, mushrooms")
 servings=st.number_input("Servings per meal",1,8,2)
 budget=st.slider("Budget for suggested meals (€)",5,60,18)
 use_ai=st.toggle("Use CrewAI multi-agent planning",value=api_ready and crew_enabled,disabled=not(api_ready and crew_enabled))
 st.caption("CrewAI sends your pantry and preferences to the configured model.")
 if st.button("🍽️ Generate my meal plan",type="primary",use_container_width=True):
  if not st.session_state.ingredients: st.warning("Add ingredients or load the sample pantry first.")
  else:
   with st.spinner("Your meal-planning team is at work…"):
    try:
     exclusions=[x.strip() for x in excluded.split(",") if x.strip()]
     st.session_state.plan=generate_with_crewai(st.session_state.ingredients,diet,exclusions,float(budget),int(servings)) if use_ai else generate_demo_plan(st.session_state.ingredients,diet,exclusions,float(budget),int(servings))
    except Exception as e: st.error(f"Could not generate the plan: {e}")
if st.session_state.plan:
 p=st.session_state.plan;st.markdown("---");st.subheader("3. Your personalised meal plan");st.caption(f"Planning method: {p.planning_method}")
 m=st.columns(3);m[0].metric("Meal ideas",len(p.meals));m[1].metric("Estimated total",f"€{p.estimated_total_eur:.2f}");m[2].metric("Shopping items",len(p.grocery_list))
 cols=st.columns(2)
 for i,meal in enumerate(p.meals):
  with cols[i%2]:
   st.markdown('<div class="meal-card">',unsafe_allow_html=True);st.markdown(f"### {meal.name}");st.write(meal.description)
   st.caption(f"⏱ {meal.prep_minutes} min · {meal.calories_per_serving} kcal/serving · {meal.protein_g:g} g protein · €{meal.estimated_cost_eur:.2f} estimated")
   st.progress(max(0,min(1,meal.match_score)),text=f"Pantry match: {meal.match_score:.0%}")
   with st.expander("Ingredients and preparation"):
    for x in meal.ingredients: st.write(("＋ " if x in meal.missing_ingredients else "✓ ")+x)
    for n,step in enumerate(meal.instructions,1): st.write(f"{n}. {step}")
   st.markdown("</div>",unsafe_allow_html=True)
 a,b=st.columns(2)
 with a:
  st.markdown("### 🛒 Grocery list")
  if p.grocery_list:
   for item in p.grocery_list: st.checkbox(item,key=f"grocery_{item}")
  else: st.success("Suggested meals use ingredients already in your pantry.")
 with b:
  st.markdown("### ℹ️ Planning notes")
  for note in p.notes: st.caption("• "+note)
 st.download_button("Download meal plan (JSON)",data=json.dumps(p.to_dict(),ensure_ascii=False,indent=2),file_name="pantrio-meal-plan.json",mime="application/json")
with st.expander("🔎 Optional: packaged-food nutrition lookup (Open Food Facts)"):
 q=st.text_input("Search a packaged food",placeholder="plain Greek yogurt")
 if st.button("Search Open Food Facts"):
  try:
   rows=search_food_products(q)
   st.dataframe(rows,use_container_width=True,hide_index=True) if rows else st.info("No matching products found.")
  except Exception as e: st.error(f"Lookup failed: {e}")
st.markdown("---");st.caption("Pantrio · AI-assisted kitchen planning · Educational portfolio project")
