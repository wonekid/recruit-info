"""定时任务与执行日志接口"""
from apscheduler.triggers.cron import CronTrigger
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CrawlLog, CrawlTask
from ..scheduler import execute_task, sync_tasks
from ..schemas import TaskCreate, TaskUpdate
from ..utils import json_dumps, json_loads, log_to_dict, task_to_dict

router = APIRouter(tags=["定时任务"])


def _validate_cron(expr: str) -> None:
    try:
        CronTrigger.from_crontab(expr)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"cron 表达式不合法：{exc}") from exc


@router.get("/api/tasks")
def list_tasks(db: Session = Depends(get_db)):
    return [task_to_dict(item) for item in db.query(CrawlTask).order_by(CrawlTask.id).all()]


@router.post("/api/tasks")
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    if payload.trigger_type == "cron":
        _validate_cron(payload.cron_expr)
    task = CrawlTask(
        name=payload.name,
        source_ids=json_dumps(payload.source_ids),
        trigger_type=payload.trigger_type,
        cron_expr=payload.cron_expr,
        interval_minutes=max(1, payload.interval_minutes),
        enabled=payload.enabled,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    sync_tasks()
    db.refresh(task)
    return task_to_dict(task)


@router.put("/api/tasks/{task_id}")
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(CrawlTask).filter(CrawlTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    data = payload.model_dump(exclude_unset=True)
    if "source_ids" in data:
        data["source_ids"] = json_dumps(data["source_ids"] or [])
    if "interval_minutes" in data:
        data["interval_minutes"] = max(1, int(data["interval_minutes"] or 60))
    trigger_type = data.get("trigger_type", task.trigger_type)
    cron_expr = data.get("cron_expr", task.cron_expr)
    if trigger_type == "cron":
        _validate_cron(cron_expr)
    for key, value in data.items():
        setattr(task, key, value)
    db.commit()
    sync_tasks()
    db.refresh(task)
    return task_to_dict(task)


@router.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(CrawlTask).filter(CrawlTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    db.delete(task)
    db.commit()
    sync_tasks()
    return {"message": "任务已删除"}


@router.post("/api/tasks/{task_id}/run")
def run_task(task_id: int, db: Session = Depends(get_db)):
    """立即执行一次定时任务"""
    if not db.query(CrawlTask).filter(CrawlTask.id == task_id).first():
        raise HTTPException(status_code=404, detail="任务不存在")
    result = execute_task(task_id)
    sync_tasks()
    return {
        "fetched": result.get("fetched", 0),
        "created": result.get("created", 0),
        "updated": result.get("updated", 0),
        "failed": result.get("failed", 0),
        "message": "\n".join(result.get("messages", [])) or result.get("error", ""),
    }


@router.get("/api/logs")
def list_logs(
    task_id: int | None = None,
    source_id: int | None = None,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(CrawlLog)
    if task_id is not None:
        query = query.filter(CrawlLog.task_id == task_id)
    if source_id is not None:
        query = query.filter(CrawlLog.source_id == source_id)
    items = query.order_by(CrawlLog.id.desc()).limit(limit).all()
    return [log_to_dict(item) for item in items]
