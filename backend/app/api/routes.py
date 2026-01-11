from fastapi import APIRouter, HTTPException
from app.schemas.nutrition import (
    EstimateFoodRequest,
    EstimateFoodResponse,
    GetNutritionRequest,
    GetNutritionResponse,
    LogFoodRequest,
    LogFoodResponse,
    LogFoodForDateRequest,
    LogFoodForDateResponse,
    DailyTotalsResponse,
    DailyTotalsForDateResponse
)
from app.services.estimator import estimate_food_description
from app.services.nutrition import get_nutrition_data
from app.services.logger import (
    log_food_entry,
    log_food_entry_for_date,
    get_daily_totals,
    get_daily_log,
    get_daily_totals_for_date
)

router = APIRouter()

@router.post("/estimate-food", response_model=EstimateFoodResponse)
async def estimate_food(request: EstimateFoodRequest):
    try:
        result = await estimate_food_description(request.foodDescription)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/get-nutrition", response_model=GetNutritionResponse)
async def get_nutrition(request: GetNutritionRequest):
    try:
        result = await get_nutrition_data(request.normalizedFoods)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/log-food", response_model=LogFoodResponse)
async def log_food(request: LogFoodRequest):
    try:
        result = await log_food_entry(
            user_id=request.userId,
            food=request.food,
            calories=request.calories,
            fat=request.fat,
            carbs=request.carbs,
            protein=request.protein,
            time=request.time
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/log-food-for-date", response_model=LogFoodForDateResponse)
async def log_food_for_date(request: LogFoodForDateRequest, date: str):
    try:
        result = await log_food_entry_for_date(
            user_id=request.userId,
            food=request.food,
            calories=request.calories,
            fat=request.fat,
            carbs=request.carbs,
            protein=request.protein,
            date_str=request.date
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/daily-totals/{user_id}", response_model=DailyTotalsResponse)
async def get_user_daily_totals(user_id: str):
    try:
        result = await get_daily_totals(user_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/daily-totals-for-date/{user_id}/{date}", response_model=DailyTotalsForDateResponse)
async def get_user_daily_totals_for_date(user_id: str, date: str):
    try:
        result = await get_daily_totals_for_date(user_id, date)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/daily-log/{user_id}")
async def get_user_daily_log(user_id: str):
    try:
        result = await get_daily_log(user_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))