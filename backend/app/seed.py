"""首次启动初始化内置数据源、默认定时任务与演示岗位"""
import json

from sqlalchemy.orm import Session

from .crawler.presets import DEFAULT_SOURCES, DEFAULT_TASK
from .crawler.runner import crawl_sources
from .models import CrawlTask, Job, Source


def seed_data(db: Session) -> None:
    created_sources: list[Source] = []
    if db.query(Source).count() == 0:
        for item in DEFAULT_SOURCES:
            source = Source(
                name=item["name"],
                code=item["code"],
                category=item["category"],
                description=item["description"],
                enabled=item["enabled"],
                config=json.dumps(item["config"], ensure_ascii=False),
            )
            db.add(source)
            created_sources.append(source)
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

    # 首次启动时抓取一次启用数据源，保证页面有可展示的数据
    if db.query(Job).count() == 0:
        sources = created_sources or db.query(Source).filter(Source.enabled.is_(True)).all()
        sources = [s for s in sources if s.enabled]
        if sources:
            crawl_sources(db, sources)
