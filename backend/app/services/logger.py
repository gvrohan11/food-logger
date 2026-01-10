import os
from datetime import datetime, date
from typing import Dict, List
from app.database.connection import food_logs_collection, users_collection

async def log_food_entry(
    user_id: str,
    food: str,
    calories: float,
    fat: float,
    carbs: float,
    protein: float,
    time: str = None
) -> Dict:
    """Log food entry to MongoDB"""
    
    # Create timestamp
    if time and isinstance(time, str):
        logged_at = datetime.fromisoformat(time)
    else:
        logged_at = datetime.now()

    # Create food log document
    food_log = {
        "user_id": user_id,
        "food_name": food,
        "calories": calories,
        "fat": fat,
        "carbs": carbs,
        "protein": protein,
        "logged_at": logged_at,
        "created_at": datetime.now()
    }
    
    # Insert into MongoDB
    result = await food_logs_collection.insert_one(food_log)
    
    # Get updated totals
    totals = await get_daily_totals(user_id)
    
    return {
        "success": True,
        "message": "Food logged successfully",
        "id": str(result.inserted_id),
        "totals": totals
    }

async def log_food_entry_for_date(
    user_id: str,
    food: str,
    calories: float,
    fat: float,
    carbs: float,
    protein: float,
    date_str: str
) -> Dict:
    """
    Log food entry for a specific date (not today).
    Useful for backfilling or correcting past entries.
    """
    
    # Parse the date string
    target_date = datetime.fromisoformat(date_str).date()
    logged_at = datetime.combine(target_date, datetime.now().time())
    
    # Create food log document
    food_log = {
        "user_id": user_id,
        "food_name": food,
        "calories": calories,
        "fat": fat,
        "carbs": carbs,
        "protein": protein,
        "logged_at": logged_at,
        "created_at": datetime.now()
    }
    
    # Insert into MongoDB
    result = await food_logs_collection.insert_one(food_log)
    
    # Get updated totals for that date
    totals = await get_daily_totals_for_date(user_id, date_str)
    
    return {
        "success": True,
        "message": f"Food logged for {date_str}",
        "id": str(result.inserted_id),
        "totals": totals
    }

async def get_daily_totals(user_id: str) -> Dict:
    """Get today's nutrition totals for a user"""
    today_start = datetime.combine(date.today(), datetime.min.time())
    today_end = datetime.combine(date.today(), datetime.max.time())
    
    # Aggregate totals for today
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "logged_at": {"$gte": today_start, "$lte": today_end}
            }
        },
        {
            "$group": {
                "_id": None,
                "calories": {"$sum": "$calories"},
                "fat": {"$sum": "$fat"},
                "carbs": {"$sum": "$carbs"},
                "protein": {"$sum": "$protein"}
            }
        }
    ]
    
    result = await food_logs_collection.aggregate(pipeline).to_list(1)
    
    if result:
        return {
            "calories": result[0]["calories"],
            "fat": result[0]["fat"],
            "carbs": result[0]["carbs"],
            "protein": result[0]["protein"]
        }
    
    return {"calories": 0, "fat": 0, "carbs": 0, "protein": 0}

async def get_daily_totals_for_date(user_id: str, date_str: str) -> Dict:
    """Get nutrition totals for a specific date"""
    target_date = datetime.fromisoformat(date_str).date()
    start = datetime.combine(target_date, datetime.min.time())
    end = datetime.combine(target_date, datetime.max.time())
    
    pipeline = [
        {
            "$match": {
                "user_id": user_id,
                "logged_at": {"$gte": start, "$lte": end}
            }
        },
        {
            "$group": {
                "_id": None,
                "calories": {"$sum": "$calories"},
                "fat": {"$sum": "$fat"},
                "carbs": {"$sum": "$carbs"},
                "protein": {"$sum": "$protein"}
            }
        }
    ]
    
    result = await food_logs_collection.aggregate(pipeline).to_list(1)
    
    if result:
        return {
            "calories": result[0]["calories"],
            "fat": result[0]["fat"],
            "carbs": result[0]["carbs"],
            "protein": result[0]["protein"]
        }
    
    return {"calories": 0, "fat": 0, "carbs": 0, "protein": 0}

async def get_daily_log(user_id: str) -> List[Dict]:
    """Get today's food log for a user"""
    today_start = datetime.combine(date.today(), datetime.min.time())
    today_end = datetime.combine(date.today(), datetime.max.time())
    
    cursor = food_logs_collection.find({
        "user_id": user_id,
        "logged_at": {"$gte": today_start, "$lte": today_end}
    }).sort("logged_at", -1)
    
    logs = await cursor.to_list(length=100)
    
    # Convert ObjectId to string for JSON
    for log in logs:
        log["_id"] = str(log["_id"])
        log["logged_at"] = log["logged_at"].isoformat()
        log["created_at"] = log["created_at"].isoformat()
    
    return logs