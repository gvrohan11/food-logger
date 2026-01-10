import httpx
import os
from typing import List, Dict

USDA_API_KEY = os.getenv("USDA_API_KEY")
USDA_BASE_URL = "https://api.nal.usda.gov/fdc/v1"

async def get_nutrition_data(normalized_foods: List[str]) -> Dict:
    """
    Get nutrition data from USDA API
    Returns: list of foods with nutrition info
    """
    foods_data = []
    
    for food in normalized_foods:
        # Try to get from USDA API
        nutrition = await search_usda(food)
        
        if nutrition:
            foods_data.append(nutrition)
        else:
            # Fallback to generic estimates if API fails
            foods_data.append(generic_estimate(food))
    
    return {"foods": foods_data}


async def search_usda(food_name: str) -> Dict:
    """Search USDA FoodData Central API"""
    if not USDA_API_KEY:
        return None
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{USDA_BASE_URL}/foods/search",
                params={
                    "api_key": USDA_API_KEY,
                    "query": food_name,
                    "pageSize": 1
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("foods") and len(data["foods"]) > 0:
                    food = data["foods"][0]
                    return parse_usda_food(food, food_name)
    except Exception as e:
        print(f"USDA API error: {e}")
    
    return None


def parse_usda_food(food_data: Dict, original_name: str) -> Dict:
    """Parse USDA API response"""
    nutrients = {}
    
    for nutrient in food_data.get("foodNutrients", []):
        name = nutrient.get("nutrientName", "").lower()
        value = nutrient.get("value", 0)
        
        if "energy" in name or "calorie" in name:
            nutrients["calories"] = value
        elif "protein" in name:
            nutrients["protein"] = value
        elif "carbohydrate" in name:
            nutrients["carbs"] = value
        elif "total lipid" in name or "fat" in name:
            nutrients["fat"] = value
    
    return {
        "name": original_name,
        "calories": nutrients.get("calories", 0),
        "protein": nutrients.get("protein", 0),
        "carbs": nutrients.get("carbs", 0),
        "fat": nutrients.get("fat", 0)
    }


def generic_estimate(food_name: str) -> Dict:
    """
    Fallback: Generic estimates for common foods
    (For hackathon - replace with better data later)
    """
    # Super basic estimates for demo
    estimates = {
        "chicken": {"calories": 165, "protein": 31, "carbs": 0, "fat": 3.6},
        "rice": {"calories": 130, "protein": 2.7, "carbs": 28, "fat": 0.3},
        "broccoli": {"calories": 55, "protein": 3.7, "carbs": 11, "fat": 0.6},
        "egg": {"calories": 78, "protein": 6, "carbs": 0.6, "fat": 5},
        "bread": {"calories": 265, "protein": 9, "carbs": 49, "fat": 3.2},
    }
    
    # Try to match food name
    for key, values in estimates.items():
        if key in food_name.lower():
            return {
                "name": food_name,
                **values
            }
    
    # Default if no match
    return {
        "name": food_name,
        "calories": 100,
        "protein": 5,
        "carbs": 10,
        "fat": 3
    }