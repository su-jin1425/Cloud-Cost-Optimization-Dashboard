import pandas as pd
from prophet import Prophet
from sqlalchemy.orm import Session
from app.models.cloud_costs import CloudCost
from app.models.cost_forecasts import CostForecast
from app.core.celery_app import celery_app
from app.db.session import SessionLocal

@celery_app.task(name="app.analytics.generate_forecasts")
def generate_forecasts():
    db = SessionLocal()
    try:
        # Fetch historical data
        costs = db.query(CloudCost.billing_date, CloudCost.cost_amount, CloudCost.account_id).all()
        if not costs:
            return
            
        df = pd.DataFrame(costs, columns=["ds", "y", "account_id"])
        
        # Group by account
        for account_id, group in df.groupby("account_id"):
            # Aggregate daily costs
            daily_costs = group.groupby("ds")["y"].sum().reset_index()
            daily_costs["ds"] = pd.to_datetime(daily_costs["ds"]).dt.tz_localize(None)
            
            if len(daily_costs) < 30:
                continue # Not enough data for forecasting
                
            model = Prophet(yearly_seasonality=True, weekly_seasonality=True, daily_seasonality=False)
            model.fit(daily_costs)
            
            future = model.make_future_dataframe(periods=30)
            forecast = model.predict(future)
            
            # Save forecast for the next 30 days
            last_date = daily_costs["ds"].max()
            future_forecast = forecast[forecast["ds"] > last_date]
            
            for _, row in future_forecast.iterrows():
                db.add(CostForecast(
                    account_id=account_id,
                    forecast_period=row["ds"].strftime("%Y-%m-%d"),
                    predicted_cost=row["yhat"],
                    confidence_score=1.0 - ((row["yhat_upper"] - row["yhat_lower"]) / row["yhat"]) if row["yhat"] > 0 else 0
                ))
                
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
