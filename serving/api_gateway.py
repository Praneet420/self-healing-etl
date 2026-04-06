"""
api_gateway.py
Unified API Gateway for the Self-Healing ETL System using FastAPI

Author: Praneet Patnaik
SRH Hochschule Heidelberg
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import pandas as pd
import logging
from serving.data_quality_score import compute_score
from pipeline.schema.schema_history import run_schema_drift_check
from pipeline.anomaly.adaptive_analyzer import run_anomaly_detection
from pipeline.trust.trust_score_calculator import calculate_trust_score
from pipeline.compliance.opa_policy_handler import enforce_compliance
from pipeline.rl.scheduler_agent import schedule_etl_jobs
from pipeline.autotagging.experiment_tagger import tag_experiment
from pipeline.utils.health_notifier import notify_health_status

app = FastAPI(
    title="Self-Healing ETL API Gateway",
    description="🚀 All-in-one gateway for schema drift, anomaly detection, trust score, compliance, and more.",
    version="1.0.0"
)

logger = logging.getLogger("APIGateway")
logging.basicConfig(level=logging.INFO)


@app.get("/")
def root():
    return {"message": "🌐 Self-Healing ETL Gateway is up and running!"}


@app.post("/score/")
async def score_data(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        df = pd.read_csv(pd.compat.StringIO(contents.decode()))
        score = compute_score(df)
        return {"quality_score": score}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compute data quality score: {str(e)}")


@app.get("/schema/check")
def schema_drift_check():
    try:
        result = run_schema_drift_check()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Schema drift check failed: {str(e)}")


@app.get("/anomaly/detect")
def detect_anomalies():
    try:
        result = run_anomaly_detection()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")


@app.get("/trust/score")
def trust_score():
    try:
        score = calculate_trust_score()
        return {"trust_score": score}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Trust score calculation failed: {str(e)}")


@app.post("/compliance/enforce")
def compliance_check():
    try:
        enforce_compliance()
        return {"status": "compliance enforced"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Compliance enforcement failed: {str(e)}")


@app.post("/scheduler/run")
def run_scheduler():
    try:
        schedule_etl_jobs()
        return {"status": "rl scheduler executed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RL scheduler failed: {str(e)}")


@app.post("/tag/experiment")
def tag():
    try:
        tag_experiment(status="complete")
        return {"status": "experiment tagged"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Experiment tagging failed: {str(e)}")


@app.post("/health/notify")
def notify(success: bool = True, message: str = ""):
    try:
        notify_health_status(success=success, message=message)
        return {"status": "health notification sent"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health notification failed: {str(e)}")
