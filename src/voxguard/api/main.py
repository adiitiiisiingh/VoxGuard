import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from voxguard.ingestion.schemas import CallRecord, CallEvent
from voxguard.engine.audit_pipeline import AuditPipeline


def create_app(db_path=None):

    database_path = db_path or os.getenv("VOXGUARD_DB_PATH", "voxguard.db")

    pipeline = AuditPipeline(database_path)

    app = FastAPI(
        title="VoxGuard API",
        description="AI Voice Agent Safety and Invariant Verification",
        version="1.0.0"
    )

    @app.get("/health")
    def health():
        return {
            "status": "healthy",
            "service": "VoxGuard"
        }

    @app.post("/audit")
    def audit_call(call: CallRecord):

        try:
            if any(event.call_id != call.call_id for event in call.events):
                raise HTTPException(
                    status_code=400,
                    detail="Event call_id does not match the parent call_id."
                )

            result = pipeline.audit_call(call.events)

            return {
                "status": "audited",
                "report": result
            }

        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error))

    @app.get("/audit/logs")
    def get_all_logs():
        return {
            "logs": pipeline.audit_logger.get_all_logs()
        }

    @app.get("/audit/logs/{call_id}")
    def get_call_logs(call_id: str):

        logs = pipeline.audit_logger.get_call_logs(call_id)

        return {
            "call_id": call_id,
            "logs": logs
        }

    return app


app = create_app()