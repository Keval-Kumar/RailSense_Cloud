"""Background Worker for scheduled ingestion, cleanup, and model evaluation."""
import time
import logging
from datetime import datetime, timezone
from app.core.database import SessionLocal, Base, engine
from app.models.db_models import CrowdObservation, IngestionJob
from app.ml.train_models import train_and_save_all_models

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("railsense-worker")


def run_maintenance_cycle():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        expired = db.query(CrowdObservation).filter(CrowdObservation.expires_at < now).delete()
        metrics = train_and_save_all_models()
        db.add(IngestionJob(
            job_name="scheduled_ml_eval_and_cleanup",
            status="COMPLETED",
            records_processed=expired,
            details=f"Cleaned {expired} expired reports; Crowd RF accuracy={metrics['crowd_random_forest']['accuracy']}",
            finished_at=now,
        ))
        db.commit()
        logger.info("Worker maintenance cycle completed: expired=%s", expired)
    except Exception as exc:
        logger.error("Worker cycle failed: %s", exc)
    finally:
        db.close()


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    logger.info("RailSense Background Worker started.")
    while True:
        run_maintenance_cycle()
        time.sleep(300)
