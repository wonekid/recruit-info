"""API 请求与响应模型"""
from typing import Any, Optional

from pydantic import BaseModel, Field


class JobOut(BaseModel):
    id: int
    hash_key: str
    title: str
    company: str
    category: str
    source_id: Optional[int]
    source_name: str
    department: str
    location: str
    education: str
    education_level: int
    major: str
    experience: str
    salary: str
    job_type: str
    description: str
    tags: list[str] = Field(default_factory=list)
    url: str
    publish_date: str
    created_at: Optional[str]
    updated_at: Optional[str]


class JobListOut(BaseModel):
    items: list[JobOut]
    total: int
    page: int
    page_size: int


class JobStatsOut(BaseModel):
    total: int
    by_category: dict[str, int]
    by_education: dict[str, int]
    by_source: dict[str, int]
    last_crawl_at: Optional[str]


class SourceCreate(BaseModel):
    name: str
    code: str
    category: str = "大厂"
    description: str = ""
    enabled: bool = True
    config: dict[str, Any] = Field(default_factory=dict)


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    config: Optional[dict[str, Any]] = None


class SourceOut(BaseModel):
    id: int
    name: str
    code: str
    category: str
    description: str
    enabled: bool
    config: dict[str, Any]
    last_crawl_at: Optional[str]
    last_status: str
    last_message: str


class TaskCreate(BaseModel):
    name: str
    source_ids: list[int] = Field(default_factory=list)
    trigger_type: str = "interval"
    cron_expr: str = ""
    interval_minutes: int = 60
    enabled: bool = True


class TaskUpdate(BaseModel):
    name: Optional[str] = None
    source_ids: Optional[list[int]] = None
    trigger_type: Optional[str] = None
    cron_expr: Optional[str] = None
    interval_minutes: Optional[int] = None
    enabled: Optional[bool] = None


class TaskOut(BaseModel):
    id: int
    name: str
    source_ids: list[int]
    trigger_type: str
    cron_expr: str
    interval_minutes: int
    enabled: bool
    last_run_at: Optional[str]
    next_run_at: Optional[str]


class LogOut(BaseModel):
    id: int
    task_id: Optional[int]
    source_id: Optional[int]
    source_name: str
    status: str
    fetched_count: int
    new_count: int
    updated_count: int
    message: str
    started_at: Optional[str]
    finished_at: Optional[str]


class CrawlResultOut(BaseModel):
    fetched: int
    created: int
    updated: int
    message: str
