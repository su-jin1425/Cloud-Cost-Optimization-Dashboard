from fastapi import APIRouter

from app.api.v1 import auth, cloud_accounts, costs, optimization, forecasts, monitoring

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(cloud_accounts.router, prefix="/cloud/accounts", tags=["Cloud Accounts"])
api_router.include_router(costs.router, prefix="/costs", tags=["Cost Analytics"])
api_router.include_router(optimization.router, prefix="/optimization", tags=["Optimization"])
api_router.include_router(forecasts.router, prefix="/forecast", tags=["Forecasting"])
api_router.include_router(monitoring.router, prefix="/monitoring", tags=["Monitoring"])
