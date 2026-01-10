from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class EstimateFoodRequest(BaseModel):
    foodDescription: str = Field(..., description="Natural language food description")

class EstimateFoodResponse(BaseModel):
    normalizedFoods: List[str]
    confidence: float = Field(..., ge=0, le=1)
    assumptions: List[str]

class GetNutritionRequest(BaseModel):
    normalizedFoods: List[str]

class NutritionData(BaseModel):
    name: str
    calories: float
    fat: float
    carbs: float
    protein: float

class GetNutritionResponse(BaseModel):
    foods: List[NutritionData]

class LogFoodRequest(BaseModel):
    userId: str
    food: str
    calories: float
    fat: float
    carbs: float
    protein: float
    time: Optional[datetime] = None

class LogFoodForDateRequest(BaseModel):
    userId: str
    food: str
    calories: float
    fat: float
    carbs: float
    protein: float
    date: str  # ISO format: "2025-01-10"

class LogFoodResponse(BaseModel):
    success: bool
    message: str
    totals: dict

class LogFoodForDateResponse(BaseModel):
    success: bool
    message: str
    totals: dict

class DailyTotalsResponse(BaseModel):
    calories: float
    fat: float
    carbs: float
    protein: float

class DailyTotalsForDateResponse(BaseModel):
    calories: float
    fat: float
    carbs: float
    protein: float