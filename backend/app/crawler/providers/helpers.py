"""真实岗位字段解析辅助函数"""
import re
from datetime import datetime, timezone, timedelta
from typing import Any

from bs4 import BeautifulSoup

from ..base import JobItem

TZ_CN = timezone(timedelta(hours=8))


def clean_html(value: Any) -> str:
    """将 HTML 岗位描述转为纯文本"""
    if not value:
        return ""
    text = str(value)
    if "<" in text and ">" in text:
        text = BeautifulSoup(text, "lxml").get_text("\n", strip=True)
    text = re.sub(r"[\u00a0\u3000]+", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        parts = [clean_text(v) for v in value]
        return "/".join(p for p in parts if p)
    if isinstance(value, dict):
        return clean_text(value.get("name") or value.get("en_name") or "")
    return re.sub(r"\s+", " ", str(value)).strip()


def parse_date(value: Any) -> str:
    """兼容毫秒时间戳、中文日期与 ISO 日期"""
    if value is None or value == "":
        return ""
    if isinstance(value, (int, float)):
        ts = value / 1000 if value > 1e11 else value
        return datetime.fromtimestamp(ts, TZ_CN).strftime("%Y-%m-%d")
    text = str(value).strip()
    m = re.search(r"(\d{4})[年/\-.](\d{1,2})[月/\-.](\d{1,2})", text)
    if m:
        return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    if text.isdigit():
        return parse_date(int(text))
    return text[:32]


def parse_education(text: str) -> str:
    """从任职要求中提取最低学历要求"""
    if not text:
        return ""
    patterns = [
        (r"博士(?:研究生|学位|及以上)?", "博士"),
        (r"硕士(?:研究生|学位|及以上)?|研究生及以上", "硕士及以上"),
        (r"本科(?:及以上|以上学历|学历及以上)?", "本科及以上"),
        (r"大专(?:及以上|以上学历)?|专科(?:及以上|以上学历)?", "大专及以上"),
    ]
    for pattern, label in patterns:
        if re.search(pattern, text):
            return label
    return ""


def parse_experience(text: str) -> str:
    """从任职要求中提取工作经验"""
    if not text:
        return ""
    m = re.search(r"(\d{1,2})\s*[-~至—]\s*(\d{1,2})\s*年", text)
    if m:
        return f"{m.group(1)}-{m.group(2)}年"
    m = re.search(r"(\d{1,2})\s*年以上", text)
    if m:
        return f"{m.group(1)}年以上"
    if "经验不限" in text or "不限工作经验" in text:
        return "经验不限"
    return ""


def parse_major(text: str) -> str:
    """从任职要求中提取专业要求"""
    if not text:
        return ""
    m = re.search(r"(?:专业(?:要求|方向|背景)?|所学专业)[：:是为]?\s*([^\n。；;]{2,80})", text)
    if m:
        return clean_text(m.group(1))[:120]
    m = re.search(r"([一-龥A-Za-z/、，,\s]{2,50})(?:等相关)?专业", text)
    if m:
        return clean_text(m.group(1))[:120]
    return ""


def build_item(
    *,
    title: str,
    company: str,
    category: str,
    description: str = "",
    requirement: str = "",
    education: str = "",
    experience: str = "",
    major: str = "",
    tags: list[str] | None = None,
    **extra: Any,
) -> JobItem:
    """统一构造岗位对象，自动从描述文本补全学历/经验/专业"""
    desc = clean_html(description)
    req = clean_html(requirement)
    full_text = f"{desc}\n{req}"
    return JobItem(
        title=clean_text(title),
        company=clean_text(company),
        category=category,
        description=full_text[:8000],
        education=clean_text(education) or parse_education(req or full_text),
        experience=clean_text(experience) or parse_experience(req or full_text),
        major=clean_text(major) or parse_major(req or full_text),
        tags=tags or [],
        **extra,
    )
