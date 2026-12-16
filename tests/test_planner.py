import unittest
from pantrio.models import Ingredient
from pantrio.planner import generate_demo_plan, normalize_food_name
class PlannerTests(unittest.TestCase):
 def test_normalizes_common_variants(self):
  self.assertEqual(normalize_food_name("tomatoes"),"tomato");self.assertEqual(normalize_food_name("red onion"),"onion")
 def test_generates_meals(self):
  p=generate_demo_plan(["eggs","spinach","onion","olive oil"],dietary_preference="Vegetarian",budget_eur=20,servings=2)
  self.assertTrue(any(x.name=="Spinach & herb omelette" for x in p.meals))
 def test_vegan_excludes_omelette(self):
  p=generate_demo_plan(["eggs","spinach","chickpeas","tomato","onion","garlic","rice","coconut milk","curry powder"],dietary_preference="Vegan",budget_eur=50,servings=1,max_meals=5)
  self.assertTrue(all("vegan" in x.dietary_tags for x in p.meals));self.assertFalse(any("omelette" in x.name.lower() for x in p.meals))
 def test_excluded_ingredient(self):
  p=generate_demo_plan(["chickpeas","tomato","onion","garlic","coconut milk","rice","curry powder","eggs","spinach"],excluded_ingredients=["eggs"],budget_eur=40,servings=1,max_meals=5)
  self.assertFalse(any("eggs" in x.ingredients for x in p.meals))
 def test_empty_inventory(self):
  with self.assertRaises(ValueError): generate_demo_plan([])
if __name__=="__main__": unittest.main()
