"""数据库配置与会话管理"""
import os
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 支持通过环境变量覆盖数据库路径，方便部署与测试
DB_PATH = os.getenv("ZHAOPIN_DB_PATH", str(DATA_DIR / "recruit.db"))
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """FastAPI 依赖注入：获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """建表并兼容旧库补充新增列"""
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    # 兼容已存在的数据库：为 jobs 表补充经验年限解析列
    columns = {col["name"] for col in inspect(engine).get_columns("jobs")}
    with engine.begin() as conn:
        for column in ("experience_min", "experience_max"):
            if column not in columns:
                conn.execute(text(f"ALTER TABLE jobs ADD COLUMN {column} INTEGER DEFAULT 0"))
