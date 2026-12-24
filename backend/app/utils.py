"""通用工具函数"""
import hashlib
import json
import re
from datetime import datetime
from typing import Any

from .models import CrawlLog, CrawlTask, Job, Source


def json_loads(text: str | None, default: Any = None) -> Any:
    if not text:
        return default
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        return default


def json_dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False)


def fmt_dt(value: datetime | None) -> str | None:
    return value.strftime("%Y-%m-%d %H:%M:%S") if value else None


def hash_job(url: str, title: str, company: str) -> str:
    """生成岗位唯一指纹，避免重复入库"""
    raw = "|".join([(url or "").strip(), (title or "").strip(), (company or "").strip()]).lower()
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


EXPERIENCE_OPTIONS = ["不限", "应届生", "1年以内", "1年以上", "2年以上", "3年以上", "5年以上", "10年以上"]


def parse_experience_years(text: str) -> tuple[int, int]:
    """将「1-3年」「1年以上」「1年及以上」「3~5年」等写法解析为（最低年限，最高年限）"""
    value = (text or "").strip()
    if not value:
        return 0, 0
    # 区间：1-3年 / 1~3年 / 1至3年 / 1到3年
    match = re.search(r"(\d{1,2})\s*[-~～—至到]\s*(\d{1,2})\s*年", value)
    if match:
        low, high = int(match.group(1)), int(match.group(2))
        return min(low, high), max(low, high)
    # 下限：1年以上 / 1年及以上 / 至少1年 / ≥1年
    match = re.search(r"(\d{1,2})\s*年(?:以上|及以上|或以上)", value)
    if match:
        return int(match.group(1)), 0
    match = re.search(r"(?:至少|满|≥|>=)\s*(\d{1,2})\s*年", value)
    if match:
        return int(match.group(1)), 0
    # 上限：1年以内 / 1年以下 / 不超过1年
    match = re.search(r"(\d{1,2})\s*年(?:以内|以下|之内|及以内)", value)
    if match:
        return 0, int(match.group(1))
    return 0, 0


def infer_education_level(text: str) -> int:
    """根据招聘要求文本推断最低学历等级"""
    value = text or ""
    if "博士" in value:
        return 4
    if "硕士" in value or "研究生" in value:
        return 3
    if "本科" in value:
        return 2
    if "大专" in value or "专科" in value:
        return 1
    return 0


def job_to_dict(job: Job) -> dict[str, Any]:
    return {
        "id": job.id,
        "hash_key": job.hash_key,
        "title": job.title,
        "company": job.company,
        "category": job.category,
        "source_id": job.source_id,
        "source_name": job.source_name,
        "department": job.department,
        "location": job.location,
        "education": job.education,
        "education_level": job.education_level,
        "major": job.major,
        "experience": job.experience,
        "salary": job.salary,
        "job_type": job.job_type,
        "description": job.description,
        "tags": json_loads(job.tags, []),
        "url": job.url,
        "publish_date": job.publish_date,
        "created_at": fmt_dt(job.created_at),
        "updated_at": fmt_dt(job.updated_at),
    }


def source_to_dict(source: Source) -> dict[str, Any]:
    return {
        "id": source.id,
        "name": source.name,
        "code": source.code,
        "category": source.category,
        "description": source.description,
        "enabled": source.enabled,
        "config": json_loads(source.config, {}),
        "last_crawl_at": fmt_dt(source.last_crawl_at),
        "last_status": source.last_status,
        "last_message": source.last_message,
    }


def task_to_dict(task: CrawlTask) -> dict[str, Any]:
    return {
        "id": task.id,
        "name": task.name,
        "source_ids": json_loads(task.source_ids, []),
        "trigger_type": task.trigger_type,
        "cron_expr": task.cron_expr,
        "interval_minutes": task.interval_minutes,
        "enabled": task.enabled,
        "last_run_at": fmt_dt(task.last_run_at),
        "next_run_at": fmt_dt(task.next_run_at),
    }


def log_to_dict(log: CrawlLog) -> dict[str, Any]:
    return {
        "id": log.id,
        "task_id": log.task_id,
        "source_id": log.source_id,
        "source_name": log.source_name,
        "status": log.status,
        "fetched_count": log.fetched_count,
        "new_count": log.new_count,
        "updated_count": log.updated_count,
        "message": log.message,
        "started_at": fmt_dt(log.started_at),
        "finished_at": fmt_dt(log.finished_at),
    }
