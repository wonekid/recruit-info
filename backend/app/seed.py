"""首次启动初始化真实招聘数据源、定时任务与岗位数据"""
import json
import os

from sqlalchemy.orm import Session

from .crawler.presets import DEFAULT_SOURCES, DEFAULT_TASK
from .crawler.runner import crawl_sources
from .models import CrawlTask, Job, Source
from .utils import json_loads, parse_experience_years


def _cleanup_demo_data(db: Session) -> None:
    """清理旧版本内置的演示数据源与演示岗位，保留用户自定义数据源"""
    # 旧版本内置数据源（演示源与已下线的官网模板）
    obsolete_codes = ["demo_bigtech", "demo_guopin", "demo_institution", "institution_official"]
    demo_sources = db.query(Source).filter(Source.code.in_(obsolete_codes)).all()
    if demo_sources:
        demo_ids = [s.id for s in demo_sources]
        db.query(Job).filter(Job.source_id.in_(demo_ids)).delete(synchronize_session=False)
        for source in demo_sources:
            db.delete(source)

    # 内置预设中同编码的旧模板升级为真实适配器配置
    presets = {item["code"]: item for item in DEFAULT_SOURCES}
    for source in db.query(Source).all():
        preset = presets.get(source.code)
        if not preset:
            continue
        config = json_loads(source.config, {})
        if config.get("mode") == "provider":
            # 同步新增的默认运行参数（如超时、重试），同时保留用户调整过的抓取量
            override_keys = ("keyword", "max_pages", "max_jobs", "timeout", "retries",
                             "page_size", "job_type", "org_id", "site_id", "company")
            merged = {**preset["config"], **{k: config[k] for k in override_keys if k in config}}
            if merged != config:
                source.config = json.dumps(merged, ensure_ascii=False)
            continue
        source.config = json.dumps(preset["config"], ensure_ascii=False)
        source.description = preset["description"]
        source.enabled = preset["enabled"]

    db.query(Job).filter(Job.url.like("%/demo/job/%")).delete(synchronize_session=False)
    db.commit()


def _backfill_experience(db: Session) -> None:
    """兼容旧库：为已入库岗位补充解析后的经验年限"""
    jobs = db.query(Job).filter(Job.experience_min == 0, Job.experience_max == 0).all()
    changed = False
    for job in jobs:
        low, high = parse_experience_years(job.experience or "")
        if low == 0 and high == 0:
            low, high = parse_experience_years(job.description or "")
        if low or high:
            job.experience_min, job.experience_max = low, high
            changed = True
    if changed:
        db.commit()


def seed_data(db: Session) -> None:
    _cleanup_demo_data(db)
    _backfill_experience(db)

    existing = {s.code: s for s in db.query(Source).all()}
    created: list[Source] = []
    for item in DEFAULT_SOURCES:
        if item["code"] in existing:
            continue
        source = Source(
            name=item["name"],
            code=item["code"],
            category=item["category"],
            description=item["description"],
            enabled=item["enabled"],
            config=json.dumps(item["config"], ensure_ascii=False),
        )
        db.add(source)
        created.append(source)
    db.commit()

    if db.query(CrawlTask).count() == 0:
        db.add(
            CrawlTask(
                name=DEFAULT_TASK["name"],
                source_ids=json.dumps(DEFAULT_TASK["source_ids"]),
                trigger_type=DEFAULT_TASK["trigger_type"],
                cron_expr=DEFAULT_TASK["cron_expr"],
                interval_minutes=DEFAULT_TASK["interval_minutes"],
                enabled=DEFAULT_TASK["enabled"],
            )
        )
        db.commit()

    # 首次运行或新增内置数据源时立即抓取一次，确保页面展示真实岗位
    if os.getenv("ZHAOPIN_SKIP_SEED_CRAWL") == "1":
        return
    targets = created or db.query(Source).filter(
        Source.enabled.is_(True), Source.last_crawl_at.is_(None)
    ).all()
    if targets:
        crawl_sources(db, targets)
