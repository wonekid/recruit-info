"""岗位查询与筛选接口"""
import re
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CrawlLog, Job
from ..utils import job_to_dict

router = APIRouter(prefix="/api/jobs", tags=["岗位"])

EDUCATION_LEVELS = {"大专": 1, "本科": 2, "硕士": 3, "博士": 4}
SORT_COLUMNS = {
    "publish_date": Job.publish_date,
    "created_at": Job.created_at,
    "updated_at": Job.updated_at,
    "company": Job.company,
}


def _split_keywords(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"[,，、;；\s]+", text or "") if part.strip()]


@router.get("")
def list_jobs(
    keyword: str = "",
    category: str = "",
    company: str = "",
    source_id: Optional[int] = None,
    location: str = "",
    education: str = "",
    my_education: str = "",
    major: str = "",
    experience: str = "",
    sort: str = "publish_date",
    order: str = "desc",
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """分页查询岗位，支持关键词、类别、学历、专业、城市等多条件筛选"""
    query = db.query(Job)

    if keyword.strip():
        kw = f"%{keyword.strip()}%"
        query = query.filter(
            or_(
                Job.title.like(kw),
                Job.company.like(kw),
                Job.department.like(kw),
                Job.major.like(kw),
                Job.description.like(kw),
                Job.tags.like(kw),
            )
        )
    if category:
        query = query.filter(Job.category == category)
    if company:
        query = query.filter(Job.company == company)
    if source_id:
        query = query.filter(Job.source_id == source_id)
    if location:
        query = query.filter(Job.location.like(f"%{location}%"))
    if experience:
        query = query.filter(Job.experience.like(f"%{experience}%"))
    if education:
        if education == "不限":
            query = query.filter(Job.education_level == 0)
        else:
            query = query.filter(Job.education.like(f"%{education}%"))
    if my_education and my_education in EDUCATION_LEVELS:
        level = EDUCATION_LEVELS[my_education]
        query = query.filter(or_(Job.education_level == 0, Job.education_level <= level))

    major_keywords = _split_keywords(major)
    if major_keywords:
        conditions = [Job.major.like(f"%{word}%") for word in major_keywords]
        conditions.append(Job.major.like("%不限%"))
        query = query.filter(or_(*conditions))

    total = query.count()
    column = SORT_COLUMNS.get(sort, Job.publish_date)
    query = query.order_by(column.desc() if order == "desc" else column.asc(), Job.id.desc())
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [job_to_dict(item) for item in items],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/stats")
def job_stats(db: Session = Depends(get_db)):
    """岗位统计概览"""
    total = db.query(func.count(Job.id)).scalar() or 0
    by_category = {
        row[0] or "其他": row[1]
        for row in db.query(Job.category, func.count(Job.id)).group_by(Job.category).all()
    }
    by_education = {
        row[0] or "不限": row[1]
        for row in db.query(Job.education, func.count(Job.id)).group_by(Job.education).all()
    }
    by_source = {
        row[0] or "未知来源": row[1]
        for row in db.query(Job.source_name, func.count(Job.id)).group_by(Job.source_name).all()
    }
    last_log = db.query(CrawlLog).order_by(CrawlLog.id.desc()).first()
    return {
        "total": total,
        "by_category": by_category,
        "by_education": by_education,
        "by_source": by_source,
        "last_crawl_at": last_log.finished_at.strftime("%Y-%m-%d %H:%M:%S") if last_log and last_log.finished_at else None,
    }


@router.get("/options")
def filter_options(db: Session = Depends(get_db)):
    """筛选下拉选项"""
    def distinct(field):
        return [row[0] for row in db.query(field).distinct().all() if row[0]]

    return {
        "categories": distinct(Job.category),
        "companies": distinct(Job.company),
        "locations": distinct(Job.location),
        "educations": distinct(Job.education),
        "experiences": distinct(Job.experience),
    }


@router.get("/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    """岗位详情"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return job_to_dict(job)
