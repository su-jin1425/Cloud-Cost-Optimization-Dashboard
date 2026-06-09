import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sqlalchemy.orm import Session
from app.models.cloud_costs import CloudCost
from app.models.anomaly_events import AnomalyEvent
from app.core.celery_app import celery_app
from app.db.session import SessionLocal

@celery_app.task(name="app.analytics.detect_anomalies")
def detect_anomalies():
    db = SessionLocal()
    try:
        costs = db.query(CloudCost.billing_date, CloudCost.cost_amount, CloudCost.account_id).all()
        if not costs:
            return
            
        df = pd.DataFrame(costs, columns=["ds", "y", "account_id"])
        
        for account_id, group in df.groupby("account_id"):
            daily_costs = group.groupby("ds")["y"].sum().reset_index()
            if len(daily_costs) < 10:
                continue
                
            X = daily_costs[["y"]].values
            model = IsolationForest(contamination=0.05, random_state=42)
            model.fit(X)
            
            predictions = model.predict(X)
            scores = model.score_samples(X)
            
            daily_costs["anomaly"] = predictions
            daily_costs["score"] = scores
            
            # -1 indicates anomaly
            anomalies = daily_costs[daily_costs["anomaly"] == -1]
            
            for _, row in anomalies.iterrows():
                # Check if anomaly event already exists for this date
                existing = db.query(AnomalyEvent).filter(
                    AnomalyEvent.account_id == account_id,
                    AnomalyEvent.detected_at == row["ds"]
                ).first()
                
                if not existing:
                    db.add(AnomalyEvent(
                        account_id=account_id,
                        anomaly_type="Spend Spike",
                        anomaly_score=float(row["score"]),
                        detected_at=row["ds"]
                    ))
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
