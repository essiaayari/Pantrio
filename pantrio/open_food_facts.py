import requests
API_URL = "https://world.openfoodfacts.org/cgi/search.pl"
def search_food_products(query: str, limit: int = 5, timeout: int = 8) -> list[dict]:
    if not query.strip(): return []
    response = requests.get(API_URL,params={"search_terms":query.strip(),"search_simple":1,"action":"process","json":1,"page_size":max(1,min(int(limit),10)),"fields":"product_name,brands,nutriscore_grade,nutriments,quantity"},headers={"User-Agent":"Pantrio/1.0 (personal educational project)"},timeout=timeout)
    response.raise_for_status()
    results=[]
    for p in response.json().get("products",[]):
        n=p.get("nutriments") or {}
        results.append({"name":p.get("product_name") or "Unnamed product","brand":p.get("brands") or "","quantity":p.get("quantity") or "","nutriscore":p.get("nutriscore_grade") or "unknown","energy_kcal_100g":n.get("energy-kcal_100g"),"proteins_100g":n.get("proteins_100g"),"carbohydrates_100g":n.get("carbohydrates_100g"),"fat_100g":n.get("fat_100g")})
    return results
