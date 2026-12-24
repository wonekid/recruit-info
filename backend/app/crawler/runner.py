"""抓取执行器：调用适配器 -> 去重入库 -> 记录执行日志"""
import json
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from ..models import CrawlLog, Job, Source
from ..utils import hash_job, infer_education_level, json_loads, parse_experience_years
from .base import build_crawler


def crawl_source(db: Session, source: Source, task_id: int | None = None) -> dict[str, Any]:
    """执行单个数据源的抓取，并写入岗位表与日志表"""
    started_at = datetime.now()
    fetched = created = updated = 0
    status = "success"
    message = ""

    try:
        config = json_loads(source.config, {})
        items = build_crawler(config).crawl()
        fetched = len(items)
        prepared: list[tuple[str, dict[str, Any]]] = []
        seen_keys: set[str] = set()
        for item in items:
            title = (item.title or "").strip()
            company = (item.company or config.get("company", "")).strip()
            if not title or not company:
                continue
            key = hash_job(item.url, title, company)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            education = item.education or ""
            experience = item.experience or ""
            exp_min, exp_max = parse_experience_years(experience)
            if exp_min == 0 and exp_max == 0:
                exp_min, exp_max = parse_experience_years(item.description or "")
            values = {
                "title": title,
                "company": company,
                "category": item.category or source.category,
                "source_id": source.id,
                "source_name": source.name,
                "department": item.department,
                "location": item.location,
                "education": education,
                "education_level": infer_education_level(education),
                "major": item.major,
                "experience": experience,
                "experience_min": exp_min,
                "experience_max": exp_max,
                "salary": item.salary,
                "job_type": item.job_type,
                "description": item.description,
                "tags": json.dumps(item.tags, ensure_ascii=False) if isinstance(item.tags, list) else str(item.tags),
                "url": item.url,
                "publish_date": item.publish_date,
            }
            prepared.append((key, values))

        keys = list(seen_keys)
        existing_map: dict[str, Job] = {}
        for start in range(0, len(keys), 500):
            rows = db.query(Job).filter(Job.hash_key.in_(keys[start:start + 500])).all()
            for row in rows:
                existing_map[row.hash_key] = row

        for key, values in prepared:
            existing = existing_map.get(key)
            if existing:
                for field_name, value in values.items():
                    setattr(existing, field_name, value)
                existing.updated_at = datetime.now()
                updated += 1
            else:
                obj = Job(hash_key=key, **values)
                db.add(obj)
                existing_map[key] = obj
                created += 1
        db.commit()
        message = f"抓取完成：{fetched} 条，新增 {created} 条，更新 {updated} 条"
    except Exception as exc:  # noqa: BLE001
        db.rollback()
        status = "failed"
        message = f"抓取失败：{exc}"
        # rollback 会使已加载对象脱离会话，重新关联后再更新数据源状态
        source = db.merge(source)

    source.last_crawl_at = started_at
    source.last_status = status
    source.last_message = message
    db.add(
        CrawlLog(
            task_id=task_id,
            source_id=source.id,
            source_name=source.name,
            status=status,
            fetched_count=fetched,
            new_count=created,
            updated_count=updated,
            message=message,
            started_at=started_at,
            finished_at=datetime.now(),
        )
    )
    db.commit()

    return {
        "fetched": fetched,
        "created": created,
        "updated": updated,
        "status": status,
        "message": message,
    }


def crawl_sources(db: Session, sources: list[Source], task_id: int | None = None) -> dict[str, Any]:
    """批量抓取多个数据源，单个源失败不影响其他源"""
    total = {"fetched": 0, "created": 0, "updated": 0, "failed": 0, "messages": []}
    for source in sources:
        result = crawl_source(db, source, task_id=task_id)
        total["fetched"] += result["fetched"]
        total["created"] += result["created"]
        total["updated"] += result["updated"]
        if result["status"] == "failed":
            total["failed"] += 1
        total["messages"].append(f"{source.name}: {result['message']}")
    return total
