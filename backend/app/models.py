"""数据库模型定义"""
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text

from .database import Base


class Job(Base):
    """岗位信息表"""

    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    # 由 url + title + company 生成的唯一哈希，用于抓取去重
    hash_key = Column(String(64), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False, index=True)
    company = Column(String(255), nullable=False, index=True)
    category = Column(String(64), default="", index=True)  # 大厂 / 国聘网 / 事业单位
    source_id = Column(Integer, index=True)
    source_name = Column(String(128), default="")
    department = Column(String(255), default="")
    location = Column(String(255), default="")
    education = Column(String(128), default="")
    # 学历等级：0 不限，1 大专，2 本科，3 硕士，4 博士（用于按学历门槛筛选）
    education_level = Column(Integer, default=0)
    major = Column(String(512), default="")
    experience = Column(String(128), default="")
    # 由经验要求文本解析出的最低/最高年限（0 表示未明确），用于统一档位筛选
    experience_min = Column(Integer, default=0)
    experience_max = Column(Integer, default=0)
    salary = Column(String(128), default="")
    job_type = Column(String(64), default="")
    description = Column(Text, default="")
    tags = Column(Text, default="")  # JSON 字符串数组
    url = Column(String(1024), default="")
    publish_date = Column(String(64), default="")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Source(Base):
    """招聘数据源配置表"""

    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    code = Column(String(128), unique=True, index=True, nullable=False)
    category = Column(String(64), default="大厂")  # 大厂 / 国聘网 / 事业单位
    description = Column(Text, default="")
    enabled = Column(Boolean, default=True)
    config = Column(Text, default="{}")  # JSON 字符串，抓取适配器配置
    last_crawl_at = Column(DateTime)
    last_status = Column(String(32), default="")
    last_message = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class CrawlTask(Base):
    """定时任务配置表"""

    __tablename__ = "crawl_tasks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), nullable=False)
    source_ids = Column(Text, default="[]")  # JSON 字符串数组，空数组表示全部启用的数据源
    trigger_type = Column(String(32), default="interval")  # interval / cron
    cron_expr = Column(String(128), default="")  # 5 段 cron：分 时 日 月 周
    interval_minutes = Column(Integer, default=60)
    enabled = Column(Boolean, default=True)
    last_run_at = Column(DateTime)
    next_run_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class CrawlLog(Base):
    """抓取执行日志表"""

    __tablename__ = "crawl_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, index=True)
    source_id = Column(Integer, index=True)
    source_name = Column(String(128), default="")
    status = Column(String(32), default="success")  # success / failed / partial
    fetched_count = Column(Integer, default=0)
    new_count = Column(Integer, default=0)
    updated_count = Column(Integer, default=0)
    message = Column(Text, default="")
    started_at = Column(DateTime, default=datetime.now)
    finished_at = Column(DateTime)
