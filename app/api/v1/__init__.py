"""API v1 routes."""

from fastapi import APIRouter

from app.api.v1 import auth, mess, meals, expenses, duties, inventory, dashboard

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(mess.router, prefix="/mess", tags=["Mess Management"])
api_router.include_router(meals.router, prefix="/meals", tags=["Meal Attendance"])
api_router.include_router(expenses.router, prefix="/expenses", tags=["Expenses"])
api_router.include_router(duties.router, prefix="/duties", tags=["Duty Rotation"])
api_router.include_router(inventory.router, prefix="/inventory", tags=["Inventory"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
