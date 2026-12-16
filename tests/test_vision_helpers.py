import unittest
from pantrio.models import Ingredient
from pantrio.vision import _extract_json
class VisionHelperTests(unittest.TestCase):
 def test_plain_json(self):
  self.assertEqual(_extract_json('{"ingredients":[{"name":"tomato"}]}')["ingredients"][0]["name"],"tomato")
 def test_markdown_fenced_json(self):
  self.assertEqual(_extract_json('```json\n{"ingredients":[]}\n```')["ingredients"],[])
 def test_confidence_clamped(self):
  self.assertEqual(Ingredient.from_dict({"name":"apple","confidence":1.8}).confidence,1.0)
if __name__=="__main__": unittest.main()
