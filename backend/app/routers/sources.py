"""数据源管理接口"""
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..crawler.runner import crawl_source, crawl_sources
from ..database import get_db
from ..models import Source
from ..schemas import SourceCreate, SourceUpdate
from ..utils import json_dumps, json_loads, source_to_dict

router = APIRouter(prefix="/api/sources", tags=["数据源"])


@router.get("")
def list_sources(db: Session = Depends(get_db)):
    items = db.query(Source).order_by(Source.id).all()
    return [source_to_dict(item) for item in items]


@router.post("")
def create_source(payload: SourceCreate, db: Session = Depends(get_db)):
    if db.query(Source).filter(Source.code == payload.code).first():
        raise HTTPException(status_code=400, detail=f"数据源编码已存在：{payload.code}")
    source = Source(
        name=payload.name,
        code=payload.code,
        category=payload.category,
        description=payload.description,
        enabled=payload.enabled,
        config=json_dumps(payload.config),
    )
    db.add(source)
    db.commit()
    db.refresh(source)
    return source_to_dict(source)


@router.put("/{source_id}")
def update_source(source_id: int, payload: SourceUpdate, db: Session = Depends(get_db)):
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    data = payload.model_dump(exclude_unset=True)
    if "config" in data:
        data["config"] = json_dumps(data["config"] or {})
    for key, value in data.items():
        setattr(source, key, value)
    db.commit()
    db.refresh(source)
    return source_to_dict(source)


@router.delete("/{source_id}")
def delete_source(source_id: int, db: Session = Depends(get_db)):
    """删除数据源配置，已抓取的历史岗位会保留"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    db.delete(source)
    db.commit()
    return {"message": "数据源已删除，历史岗位已保留"}


@router.post("/crawl-all")
def crawl_all_sources(db: Session = Depends(get_db)):
    sources = db.query(Source).filter(Source.enabled.is_(True)).all()
    result = crawl_sources(db, sources)
    return {**result, "messages": "\n".join(result["messages"])}


@router.post("/{source_id}/crawl")
def crawl_one_source(source_id: int, db: Session = Depends(get_db)):
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    return crawl_source(db, source)


@router.get("/{source_id}/config")
def get_source_config(source_id: int, db: Session = Depends(get_db)):
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="数据源不存在")
    return json_loads(source.config, {})
