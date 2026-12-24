"""华为招聘官网适配器（career.huawei.com）"""
from typing import Any

from ..base import ConfigurableCrawler, JobItem
from .helpers import build_item, clean_text, parse_date

API = "https://apigw-dgg-b0.huawei.com/api/apig/channelhw/recruitmentPosition/pub/getJobPage?X-HW-ID=app_000000035886"


def crawl_huawei(config: dict[str, Any]) -> list[JobItem]:
    """抓取华为社招/校招真实岗位"""
    crawler = ConfigurableCrawler(config)
    page_size = min(20, int(config.get("page_size", 20)))
    max_pages = int(config.get("max_pages", 3))
    max_jobs = int(config.get("max_jobs", 80))
    job_type = config.get("job_type", "SR")
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "Origin": "https://career.huawei.com",
        "Referer": "https://career.huawei.com/",
        "X-HW-ID": "app_000000035886",
        "x-jalor-tenantAlias": "hcm",
        "x-alb-gray": "prod",
        "x-language": "zh_CN",
        "x-Referer": "https://career.huawei.com/cn",
        "X-Csrf-Token": "",
    }
    results: list[JobItem] = []
    for page in range(1, max_pages + 1):
        resp = crawler.fetch(
            API,
            method="POST",
            headers=headers,
            json={"curPage": page, "pageSize": page_size, "jobType": job_type},
        )
        payload = resp.json()
        if payload.get("status") != "SUCCESS":
            raise RuntimeError(f"华为招聘接口返回异常：{payload.get('message') or payload.get('status')}")
        posts = ((payload.get("data") or {}).get("result")) or []
        if not posts:
            break
        for p in posts:
            title = clean_text(p.get("jobName") or p.get("jobNameNew"))
            if not title:
                continue
            job_id = clean_text(p.get("jobId"))
            work_year = p.get("workYear")
            experience = f"{work_year}年以上" if isinstance(work_year, (int, float)) and work_year > 0 else ""
            results.append(
                build_item(
                    title=title,
                    company="华为",
                    category="大厂",
                    department=clean_text(p.get("firstDeptName") or p.get("deptName")),
                    location=clean_text(p.get("workPlace") or p.get("cityName")),
                    education=clean_text(p.get("degree")),
                    experience=experience,
                    job_type=clean_text(p.get("jobFamilyName")),
                    description=p.get("mainBusiness") or "",
                    requirement=p.get("jobRequire") or "",
                    url=f"https://career.huawei.com/cn/job-details?jobId={job_id}",
                    publish_date=parse_date(p.get("lastUpdateDate") or p.get("releaseDate")),
                    tags=[t for t in [clean_text(p.get("jobFamilyName")), clean_text(p.get("jobClass"))] if t],
                )
            )
        if len(posts) < page_size:
            break
        if max_jobs > 0 and len(results) >= max_jobs:
            break
    return results[:max_jobs] if max_jobs > 0 else results
