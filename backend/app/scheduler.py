"""定时任务调度：基于 APScheduler，配置持久化在 SQLite"""
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from .crawler.runner import crawl_sources
from .database import SessionLocal
from .models import CrawlLog, CrawlTask, Source
from .utils import json_loads

TIMEZONE = "Asia/Shanghai"
scheduler = BackgroundScheduler(timezone=TIMEZONE)


def build_trigger(task: CrawlTask):
    """根据任务配置构造 APScheduler 触发器"""
    if task.trigger_type == "cron":
        return CronTrigger.from_crontab(task.cron_expr or "0 9 * * *", timezone=TIMEZONE)
    minutes = max(1, int(task.interval_minutes or 60))
    return IntervalTrigger(minutes=minutes, timezone=TIMEZONE)


def execute_task(task_id: int) -> dict:
    """执行指定定时任务（供调度器与手动触发共用）"""
    db = SessionLocal()
    try:
        task = db.query(CrawlTask).filter(CrawlTask.id == task_id).first()
        if not task:
            return {"error": "任务不存在"}

        ids = json_loads(task.source_ids, [])
        query = db.query(Source).filter(Source.enabled.is_(True))
        if ids:
            query = query.filter(Source.id.in_(ids))
        sources = query.all()

        summary = crawl_sources(db, sources, task_id=task.id)
        task.last_run_at = datetime.now()
        db.add(
            CrawlLog(
                task_id=task.id,
                source_id=None,
                source_name=task.name,
                status="failed" if summary["failed"] else "success",
                fetched_count=summary["fetched"],
                new_count=summary["created"],
                updated_count=summary["updated"],
                message="；".join(summary["messages"]) or "没有启用的数据源",
                started_at=task.last_run_at,
                finished_at=datetime.now(),
            )
        )
        db.commit()
        return summary
    finally:
        db.close()


def sync_tasks() -> None:
    """从数据库同步任务到调度器"""
    scheduler.remove_all_jobs()
    db = SessionLocal()
    try:
        tasks = db.query(CrawlTask).all()
        for task in tasks:
            job = None
            if task.enabled:
                try:
                    trigger = build_trigger(task)
                    job = scheduler.add_job(
                        execute_task,
                        trigger=trigger,
                        args=[task.id],
                        id=f"task_{task.id}",
                        replace_existing=True,
                        max_instances=1,
                        coalesce=True,
                    )
                except Exception:  # noqa: BLE001
                    # cron 表达式非法时跳过调度，但仍保留数据库配置供前端修改
                    job = None
            next_run = getattr(job, "next_run_time", None) if job else None
            task.next_run_at = next_run.replace(tzinfo=None) if next_run else None
        db.commit()
    finally:
        db.close()


def start_scheduler() -> None:
    if not scheduler.running:
        scheduler.start()
        sync_tasks()


def shutdown_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
