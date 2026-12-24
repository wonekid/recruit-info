"""Moka 招聘系统适配器（DeepSeek、月之暗面、智谱 AI 等）"""
import base64
import json
from typing import Any

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from ..base import ConfigurableCrawler, JobItem
from .helpers import build_item, clean_text, parse_date

API = "https://app.mokahr.com/api/outer/ats-apply/website/jobs/v2"
DEFAULT_IV = b"de7c21ed8d6f50fe"


def decrypt_payload(payload: dict[str, Any], iv: bytes = DEFAULT_IV) -> dict[str, Any]:
    """解密 Moka 返回的 AES-128-CBC 密文"""
    key = payload["necromancer"].encode("utf-8")
    ciphertext = base64.b64decode(payload["data"])
    decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    raw = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    plain = (unpadder.update(raw) + unpadder.finalize()).decode("utf-8")
    return json.loads(plain)


def crawl_moka(config: dict[str, Any]) -> list[JobItem]:
    """抓取单个 Moka 租户的公开岗位"""
    org_id = config.get("org_id", "high-flyer")
    site_id = int(config.get("site_id", 140576))
    company = config.get("company", "DeepSeek")
    category = config.get("category", "大厂")
    locale = config.get("locale", "zh-CN")
    iv = config.get("aes_iv", DEFAULT_IV.decode("utf-8")).encode("utf-8")
    page_size = min(50, int(config.get("page_size", 50)))
    max_pages = int(config.get("max_pages", 2))
    max_jobs = int(config.get("max_jobs", 100))

    crawler = ConfigurableCrawler(config)
    results: list[JobItem] = []
    for page in range(max_pages):
        resp = crawler.fetch(
            API,
            method="POST",
            headers={"Accept": "application/json, text/plain, */*", "Referer": f"https://app.mokahr.com/social-recruitment/{org_id}/{site_id}"},
            json={"siteId": site_id, "orgId": org_id, "locale": locale, "limit": page_size, "offset": page * page_size},
        )
        payload = resp.json()
        if "necromancer" in payload:
            payload = decrypt_payload(payload, iv)
        jobs = ((payload.get("data") or {}).get("jobs")) or []
        if not jobs:
            break
        for p in jobs:
            title = clean_text(p.get("title"))
            if not title:
                continue
            job_id = clean_text(p.get("id"))
            dept = p.get("department") or {}
            if isinstance(dept, dict):
                dept_name = clean_text(dept.get("name"))
            else:
                dept_name = clean_text(dept)
            results.append(
                build_item(
                    title=title,
                    company=company,
                    category=category,
                    department=dept_name,
                    location=clean_text(p.get("locations") or p.get("locationName")),
                    description=p.get("jobDescription") or "",
                    url=f"https://app.mokahr.com/social-recruitment/{org_id}/{site_id}#/job/{job_id}",
                    publish_date=parse_date(p.get("updatedAt") or p.get("createdAt")),
                )
            )
        if len(jobs) < page_size:
            break
        if max_jobs > 0 and len(results) >= max_jobs:
            break
    return results[:max_jobs] if max_jobs > 0 else results
