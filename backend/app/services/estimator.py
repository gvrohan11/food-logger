import re
from typing import Dict, List, Any

async def estimate_food_description(food_description: str) -> Dict[str, Any]:
    """
    Parse natural language food description.
    Returns: normalized foods, confidence, assumptions
    """

    # Extract portion size
    portion = extract_portion(food_description)

    # Normalize food name
    food_name = normalize_food_name(food_description)

    # Calculate confidence based on how much info we have
    confidence = calculate_confidence(food_description, portion)

    # Generate assumptions
    assumptions = generate_assumptions(food_description, portion)
    
    normalized = f"{food_name} {portion}" if portion else food_name
    
    return {
        "normalizedFoods": [normalized],
        "confidence": confidence,
        "assumptions": assumptions
    }

def extract_portion(description: str) -> str:
    """Extract portion size from description"""
    description = description.lower()

    # Pattern for numbers + units
    patterns = [
        r'(\d+\.?\d*)\s*(oz|ounce|ounces)',
        r'(\d+\.?\d*)\s*(g|gram|grams)',
        r'(\d+\.?\d*)\s*(lb|lbs|pound|pounds)',
        r'(\d+\.?\d*)\s*(cup|cups)',
        r'(\d+\.?\d*)\s*(tbsp|tablespoon|tablespoons)',
        r'(\d+\.?\d*)\s*(tsp|teaspoon|teaspoons)',
    ]

    for pattern in patterns:
        match = re.search(pattern, description)
        if match:
            amount = match.group(1)
            unit = match.group(2)
            return f"{amount}{unit}"
    
    # Check for word numbers
    word_numbers = {
        'one': '1', 
        'two': '2', 
        'three': '3', 
        'four': '4',
        'a': '1', 
        'an': '1', 
        'half': '0.5'
    }

    for word, num in word_numbers.items():
        if word in description:
            return f"{num} serving"

    return ""

def normalize_food_name(description: str) -> str:
    """Extract and normalize the food name"""
    description = description.lower()
    
    # Remove common cooking methods (we'll add them to assumptions)
    cooking_methods = ['grilled', 'fried', 'baked', 'boiled', 'steamed', 'roasted']
    for method in cooking_methods:
        description = description.replace(method, '')
    
    # Remove portion words
    description = re.sub(r'\d+\.?\d*\s*(oz|g|gram|cup|tbsp|tsp|lb|pound|ounce)', '', description)
    
    # Clean up extra spaces
    description = ' '.join(description.split())
    
    return description.strip()

def calculate_confidence(description: str, portion: str) -> float:
    # calculate confidence 0-1

    confidence = 0.5 # start at 0.5

    # Has portion size
    if portion:
        confidence += 0.3
    
    # Has cooking method
    cooking_methods = ['grilled', 'fried', 'baked', 'boiled', 'steamed', 'roasted']
    if any(method in description.lower() for method in cooking_methods):
        confidence += 0.1
    
    # Length check - more detail = higher confidence
    word_count = len(description.split())
    if word_count >= 3:
        confidence += 0.1

    return min(confidence, 1.0)  # Cap at 1.0

def generate_assumptions(description: str, portion: str) -> List[str]:
    """Generate list of assumptions made"""
    assumptions = []
    
    if not portion:
        assumptions.append("Assumed standard serving size")
    
    cooking_methods = ['grilled', 'fried', 'baked', 'boiled', 'steamed', 'roasted']
    has_cooking_method = any(method in description.lower() for method in cooking_methods)
    
    if not has_cooking_method:
        assumptions.append("Assumed plain/unseasoned preparation")
    
    if 'chicken' in description.lower() and 'skin' not in description.lower():
        assumptions.append("Assumed skinless")
    
    return assumptions