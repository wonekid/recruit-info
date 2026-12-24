"""互联网大厂真实招聘接口适配器"""
import time
from typing import Any

from ..base import ConfigurableCrawler, JobItem
from .helpers import build_item, clean_text, parse_date

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
}


def _cfg(config: dict[str, Any], key: str, default: Any) -> Any:
    return config.get(key, default)


def _cap(items: list[JobItem], config: dict[str, Any]) -> list[JobItem]:
    limit = int(_cfg(config, "max_jobs", 100))
    return items[:limit] if limit > 0 else items


def crawl_tencent(config: dict[str, Any]) -> list[JobItem]:
    """腾讯招聘：careers.tencent.com 公开岗位接口"""
    crawler = ConfigurableCrawler(config)
    api = "https://careers.tencent.com/tencentcareer/api/post/Query"
    page_size = int(_cfg(config, "page_size", 50))
    max_pages = int(_cfg(config, "max_pages", 2))
    keyword = _cfg(config, "keyword", "")
    results: list[JobItem] = []
    for page in range(1, max_pages + 1):
        resp = crawler.fetch(
            api,
            headers=HEADERS,
            params={
                "timestamp": int(time.time() * 1000),
                "keyword": keyword,
                "pageIndex": page,
                "pageSize": page_size,
                "language": "zh-cn",
            },
        )
        posts = (resp.json().get("Data") or {}).get("Posts") or []
        if not posts:
            break
        for p in posts:
            title = clean_text(p.get("RecruitPostName"))
            if not title:
                continue
            url = clean_text(p.get("PostURL")).replace("http://", "https://")
            location = "/".join(x for x in [clean_text(p.get("CountryName")), clean_text(p.get("LocationName"))] if x)
            results.append(
                build_item(
                    title=title,
                    company="腾讯",
                    category="大厂",
                    department=clean_text(p.get("BGName")),
                    location=location,
                    job_type=clean_text(p.get("CategoryName")),
                    experience=clean_text(p.get("RequireWorkYearsName")),
                    description=clean_text(p.get("Responsibility")),
                    url=url,
                    publish_date=parse_date(p.get("LastUpdateTime")),
                    tags=[t for t in [clean_text(p.get("CategoryName")), clean_text(p.get("BGName"))] if t],
                )
            )
        if len(posts) < page_size:
            break
    return _cap(results, config)


def crawl_bytedance(config: dict[str, Any]) -> list[JobItem]:
    """字节跳动招聘：jobs.bytedance.com 公开岗位搜索接口"""
    crawler = ConfigurableCrawler(config)
    api = "https://jobs.bytedance.com/api/v1/search/job/posts"
    limit = int(_cfg(config, "page_size", 50))
    max_pages = int(_cfg(config, "max_pages", 2))
    keyword = _cfg(config, "keyword", "")
    results: list[JobItem] = []
    for page in range(max_pages):
        resp = crawler.fetch(
            api,
            method="POST",
            headers={**HEADERS, "Referer": "https://jobs.bytedance.com/"},
            json={"keyword": keyword, "limit": limit, "offset": page * limit},
        )
        posts = ((resp.json().get("data") or {}).get("job_post_list")) or []
        if not posts:
            break
        for p in posts:
            title = clean_text(p.get("title"))
            if not title:
                continue
            job_id = clean_text(p.get("id"))
            city = clean_text(p.get("city_info")) or clean_text(p.get("city_list"))
            job_info = p.get("job_post_info") or {}
            results.append(
                build_item(
                    title=title,
                    company="字节跳动",
                    category="大厂",
                    department=clean_text(p.get("job_category")),
                    location=city,
                    job_type=clean_text(p.get("recruit_type")),
                    experience=clean_text(job_info.get("experience")),
                    description=p.get("description") or "",
                    requirement=p.get("requirement") or "",
                    url=f"https://jobs.bytedance.com/experienced/position/{job_id}/detail",
                    publish_date=parse_date(p.get("publish_time")),
                    tags=[clean_text(p.get("code"))] if p.get("code") else [],
                )
            )
        if len(posts) < limit:
            break
    return _cap(results, config)


def crawl_baidu(config: dict[str, Any]) -> list[JobItem]:
    """百度招聘：talent.baidu.com 社招岗位接口"""
    crawler = ConfigurableCrawler(config)
    api = "https://talent.baidu.com/httservice/getPostListNew"
    # 百度接口 pageSize 上限为 20，超过会返回 Illegal argument
    page_size = min(20, int(_cfg(config, "page_size", 20)))
    max_pages = int(_cfg(config, "max_pages", 4))
    keyword = _cfg(config, "keyword", "")
    recruit_type = _cfg(config, "recruit_type", "SOCIAL")
    results: list[JobItem] = []
    for page in range(1, max_pages + 1):
        resp = crawler.fetch(
            api,
            method="POST",
            headers={**HEADERS, "Referer": "https://talent.baidu.com/jobs/social-list"},
            params={
                "recruitType": recruit_type,
                "pageSize": page_size,
                "keyWord": keyword,
                "curPage": page,
                "projectType": "",
            },
        )
        posts = ((resp.json().get("data") or {}).get("list")) or []
        if not posts:
            break
        for p in posts:
            title = clean_text(p.get("name"))
            if not title:
                continue
            post_id = clean_text(p.get("postId"))
            results.append(
                build_item(
                    title=title,
                    company="百度",
                    category="大厂",
                    department=clean_text(p.get("bgShortName")),
                    location=clean_text(p.get("workPlace")),
                    education=clean_text(p.get("education")),
                    experience=clean_text(p.get("workYears")),
                    job_type=clean_text(p.get("postType")),
                    description=p.get("workContent") or "",
                    requirement=p.get("serviceCondition") or "",
                    url=f"https://talent.baidu.com/jobs/social-list?postId={post_id}",
                    publish_date=parse_date(p.get("publishDate")),
                )
            )
        if len(posts) < page_size:
            break
    return _cap(results, config)


def crawl_meituan(config: dict[str, Any]) -> list[JobItem]:
    """美团招聘：zhaopin.meituan.com 社招岗位接口"""
    crawler = ConfigurableCrawler(config)
    api = "https://zhaopin.meituan.com/api/official/job/getJobList"
    page_size = int(_cfg(config, "page_size", 50))
    max_pages = int(_cfg(config, "max_pages", 2))
    keyword = _cfg(config, "keyword", "")
    results: list[JobItem] = []
    for page in range(1, max_pages + 1):
        resp = crawler.fetch(
            api,
            method="POST",
            headers={**HEADERS, "Referer": "https://zhaopin.meituan.com/web/social"},
            json={
                "page": {"pageNo": page, "pageSize": page_size},
                "keywords": keyword,
                "jobShareType": "1",
                "jobType": [{"code": "3", "subCode": []}],
                "cityList": [], "department": [], "jfJgList": [], "typeCode": [], "specialCode": [],
            },
        )
        posts = ((resp.json().get("data") or {}).get("list")) or []
        if not posts:
            break
        for p in posts:
            title = clean_text(p.get("name"))
            if not title:
                continue
            job_id = clean_text(p.get("jobUnionId"))
            department = clean_text(p.get("department"))
            results.append(
                build_item(
                    title=title,
                    company="美团",
                    category="大厂",
                    department=department,
                    location=clean_text(p.get("cityList")),
                    job_type=clean_text(p.get("jobFamily")),
                    description=p.get("jobDuty") or "",
                    requirement=p.get("jobRequirement") or "",
                    url=f"https://zhaopin.meituan.com/web/position/detail?jobUnionId={job_id}",
                    publish_date=parse_date(p.get("refreshTime") or p.get("firstPostTime")),
                )
            )
        if len(posts) < page_size:
            break
    return _cap(results, config)


DEGREE_MAP = {"bachelor": "本科及以上", "master": "硕士及以上", "phd": "博士", "doctor": "博士", "college": "大专及以上"}


def crawl_alibaba(config: dict[str, Any]) -> list[JobItem]:
    """阿里巴巴招聘：talent.alibaba.com 岗位搜索接口"""
    crawler = ConfigurableCrawler(config)
    api = "https://talent.alibaba.com/position/search"
    token = "8f3c2b1a-4d5e-6f70-8192-a3b4c5d6e7f8"
    page_size = int(_cfg(config, "page_size", 50))
    max_pages = int(_cfg(config, "max_pages", 2))
    keyword = _cfg(config, "keyword", "")
    results: list[JobItem] = []
    for page in range(1, max_pages + 1):
        resp = crawler.fetch(
            api,
            method="POST",
            headers={
                **HEADERS,
                "Content-Type": "application/json",
                "Cookie": f"XSRF-TOKEN={token}",
                "X-XSRF-TOKEN": token,
                "Origin": "https://talent.alibaba.com",
                "Referer": "https://talent.alibaba.com/off-campus-position",
            },
            json={
                "channel": "group_official_site",
                "language": "zh",
                "batchId": "",
                "categories": "",
                "deptCodes": [],
                "key": keyword,
                "pageIndex": page,
                "pageSize": page_size,
                "regions": "",
                "subCategories": "",
            },
        )
        payload = resp.json()
        posts = ((payload.get("content") or {}).get("datas")) or []
        if not posts:
            break
        for p in posts:
            title = clean_text(p.get("name"))
            if not title:
                continue
            position_id = clean_text(p.get("id"))
            exp = p.get("experience") or {}
            exp_from, exp_to = exp.get("from"), exp.get("to")
            experience = ""
            if exp_from is not None and exp_to is not None:
                experience = f"{exp_from}-{exp_to}年"
            elif exp_from is not None:
                experience = f"{exp_from}年以上"
            results.append(
                build_item(
                    title=title,
                    company="阿里巴巴",
                    category="大厂",
                    department=clean_text(p.get("categories")),
                    location=clean_text(p.get("workLocations")),
                    education=DEGREE_MAP.get(str(p.get("degree") or "").lower(), ""),
                    experience=experience,
                    description=p.get("description") or "",
                    requirement=p.get("requirement") or "",
                    url=f"https://talent.alibaba.com/off-campus/position-detail?positionId={position_id}",
                    publish_date=parse_date(p.get("publishTime")),
                    tags=[t for t in (p.get("tags") or []) if isinstance(t, str)],
                )
            )
        if len(posts) < page_size:
            break
    return _cap(results, config)


def crawl_jd(config: dict[str, Any]) -> list[JobItem]:
    """京东招聘：zhaopin.jd.com 社招岗位接口"""
    crawler = ConfigurableCrawler(config)
    api = "https://zhaopin.jd.com/web/job/job_list"
    page_size = int(_cfg(config, "page_size", 50))
    max_pages = int(_cfg(config, "max_pages", 2))
    keyword = _cfg(config, "keyword", "")
    results: list[JobItem] = []
    for page in range(1, max_pages + 1):
        resp = crawler.fetch(
            api,
            method="POST",
            headers={**HEADERS, "Referer": "https://zhaopin.jd.com/web/job/job_info_list/3"},
            data={
                "pageIndex": page,
                "pageSize": page_size,
                "workCityJson": "[]",
                "jobTypeJson": "[]",
                "jobSearch": keyword,
                "depTypeJson": "[]",
            },
        )
        posts = resp.json()
        if not isinstance(posts, list) or not posts:
            break
        for p in posts:
            title = clean_text(p.get("positionNameOpen") or p.get("positionName"))
            if not title:
                continue
            req_id = clean_text(p.get("requirementId"))
            results.append(
                build_item(
                    title=title,
                    company="京东",
                    category="大厂",
                    department=clean_text(p.get("positionDeptName")),
                    location=clean_text(p.get("workCity")),
                    job_type=clean_text(p.get("jobType")),
                    description=p.get("workContent") or "",
                    requirement=p.get("qualification") or "",
                    url=f"https://zhaopin.jd.com/web/job/job_info_list/3?requirementId={req_id}",
                    publish_date=parse_date(p.get("publishTime") or p.get("formatPublishTime")),
                )
            )
        if len(posts) < page_size:
            break
    return _cap(results, config)
