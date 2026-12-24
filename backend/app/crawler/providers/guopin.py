"""国聘网真实招聘接口适配器（还原官网前端签名）"""
import hashlib
import hmac
import time
import uuid
from datetime import datetime
from typing import Any

from ..base import ConfigurableCrawler, JobItem
from .helpers import TZ_CN, build_item, clean_text, parse_date

API_HOST = "https://gp-api.iguopin.com"
API_PATH = "/api/jobs/v1/recom-job"
# 官网前端内置的签名密钥与时间片长度（每 180 秒轮换一次派生密钥）
SIGN_SECRET = "cu4&dYe*feF8t$E9m"
SIGN_STEP = 180


def build_sign_headers(path: str, method: str = "POST") -> dict[str, str]:
    """按国聘网前端算法生成请求签名"""
    timestamp = int(time.time())
    nonce = uuid.uuid4().hex[:8]
    step = timestamp // SIGN_STEP
    day = datetime.fromtimestamp(timestamp, TZ_CN).strftime("%Y%m%d")
    derived_key = hmac.new(
        SIGN_SECRET.encode("utf-8"),
        f"{day}:{step}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    message = f"{timestamp}|{nonce}|{method.upper()}|{path}|pc"
    sign = hmac.new(derived_key.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).hexdigest()
    return {
        "Device": "pc",
        "Version": "5.2.300",
        "Subsite": "iguopin",
        "T": str(timestamp),
        "Nonce": nonce,
        "Sign": sign,
    }


def crawl_guopin(config: dict[str, Any]) -> list[JobItem]:
    """抓取国聘网公开推荐岗位列表"""
    crawler = ConfigurableCrawler(config)
    # 服务端每页最多返回 20 条
    page_size = min(20, int(config.get("page_size", 20)))
    max_pages = int(config.get("max_pages", 2))
    max_jobs = int(config.get("max_jobs", 100))
    keyword = config.get("keyword", "")
    results: list[JobItem] = []

    for page in range(1, max_pages + 1):
        body: dict[str, Any] = {
            "search": {"page": page, "page_size": page_size},
            "recom": {"update_time": True, "company_nature": True, "hot_job": True},
        }
        if keyword:
            body["search"]["keyword"] = keyword
        resp = crawler.fetch(
            API_HOST + API_PATH,
            method="POST",
            headers={
                "Accept": "application/json, text/plain, */*",
                "Origin": "https://www.iguopin.com",
                "Referer": "https://www.iguopin.com/job",
                **build_sign_headers(API_PATH),
            },
            json=body,
        )
        payload = resp.json()
        if payload.get("code") != 200:
            raise RuntimeError(f"国聘网接口返回异常：{payload.get('msg') or payload.get('code')}")
        posts = ((payload.get("data") or {}).get("list")) or []
        if not posts:
            break
        for p in posts:
            title = clean_text(p.get("job_name"))
            if not title:
                continue
            job_id = clean_text(p.get("job_id"))
            districts = p.get("district_list") or []
            locations = [clean_text(d.get("area_cn")) for d in districts if isinstance(d, dict) and d.get("area_cn")]
            tags = [clean_text(t) for t in (p.get("job_custom_tags_cn") or []) if t]
            category = clean_text(p.get("category_cn"))
            if category:
                tags.append(category)
            results.append(
                build_item(
                    title=title,
                    company=clean_text(p.get("company_name")),
                    category="国聘网",
                    department=clean_text(p.get("department_cn")),
                    location="/".join(locations),
                    education=clean_text(p.get("education_cn")),
                    experience=clean_text(p.get("experience_cn")),
                    major=clean_text(p.get("major_cn")),
                    job_type=clean_text(p.get("recruitment_type_cn")),
                    description=p.get("contents") or "",
                    url=f"https://www.iguopin.com/job/detail?id={job_id}",
                    publish_date=parse_date(p.get("update_time") or p.get("refresh_time")),
                    tags=tags,
                )
            )
        if len(posts) < page_size:
            break
        if max_jobs > 0 and len(results) >= max_jobs:
            break
    return results[:max_jobs] if max_jobs > 0 else results
