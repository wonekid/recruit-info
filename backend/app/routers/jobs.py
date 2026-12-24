"""岗位查询与筛选接口"""
import re
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CrawlLog, Job
from ..utils import EXPERIENCE_OPTIONS, job_to_dict

router = APIRouter(prefix="/api/jobs", tags=["岗位"])

EDUCATION_LEVELS = {"大专": 1, "本科": 2, "硕士": 3, "博士": 4}
CITY_SUFFIXES = (
    "特别行政区", "维吾尔自治区", "回族自治区", "壮族自治区", "自治区",
    "自治州", "地区", "盟", "省", "市",
)
SORT_COLUMNS = {
    "publish_date": Job.publish_date,
    "created_at": Job.created_at,
    "updated_at": Job.updated_at,
    "company": Job.company,
}


def _split_keywords(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"[,，、;；\s]+", text or "") if part.strip()]


def _normalize_city(text: str) -> str:
    """去掉行政区后缀，得到可匹配多工作地点字段的城市关键词"""
    value = (text or "").strip()
    for suffix in CITY_SUFFIXES:
        if value.endswith(suffix) and len(value) > len(suffix):
            return value[: -len(suffix)]
    return value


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
        query = query.filter(Job.category.like(f"%{category}%"))
    if company:
        query = query.filter(Job.company.like(f"%{company}%"))
    if source_id:
        query = query.filter(Job.source_id == source_id)
    if location.strip():
        # 按城市关键词包含匹配，兼容「上海市」「上海」「中国/上海」以及「北京/上海/杭州/深圳」等多地点写法
        loc = location.strip()
        core = _normalize_city(loc)
        conditions = [Job.location.like(f"%{loc}%")]
        if core and core != loc:
            conditions.append(Job.location.like(f"%{core}%"))
        query = query.filter(or_(*conditions))
    if experience.strip():
        exp = experience.strip()
        if exp == "应届生":
            query = query.filter(or_(
                Job.experience.like("%应届%"), Job.experience.like("%在校%"),
                Job.experience.like("%实习%"), Job.experience.like("%无经验%"),
            ))
        elif exp == "1年以内":
            query = query.filter(or_(
                Job.experience_max == 1,
                Job.experience.like("%1年以内%"), Job.experience.like("%1年以下%"),
            ))
        elif exp.endswith("年以上") and exp[:-3].isdigit():
            # 选「1年以上」时，要求最低年限 >= 1 年且写法各异的岗位均应命中
            years = int(exp[:-3])
            query = query.filter(or_(
                Job.experience_min >= years,
                Job.experience.like(f"%{years}年以上"),
                Job.experience.like(f"%{years}年及以上"),
                Job.experience.like(f"%{years}-"),
                Job.experience.like(f"%{years}~"),
            ))
        else:
            query = query.filter(Job.experience.like(f"%{exp}%"))
    if education:
        if education == "不限经验":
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
        "experiences": EXPERIENCE_OPTIONS,
    }


@router.get("/{job_id}")
def get_job(job_id: int, db: Session = Depends(get_db)):
    """岗位详情"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="岗位不存在")
    return job_to_dict(job)
