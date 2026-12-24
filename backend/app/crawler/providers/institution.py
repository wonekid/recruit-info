"""事业单位公开招聘官网适配器"""
import re
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from ..base import ConfigurableCrawler, JobItem
from .helpers import build_item, clean_text, parse_date


def crawl_institution_mohrss(config: dict[str, Any]) -> list[JobItem]:
    """中国公共招聘网（人社部）事业单位公开招聘公告"""
    crawler = ConfigurableCrawler(config)
    base_url = "http://job.mohrss.gov.cn/cjobs/institution/listInstitution"
    max_pages = int(config.get("max_pages", 2))
    max_jobs = int(config.get("max_jobs", 60))
    results: list[JobItem] = []

    for page in range(1, max_pages + 1):
        resp = crawler.fetch(base_url, params={"pageNo": page})
        resp.encoding = "utf-8"
        soup = BeautifulSoup(resp.text, "lxml")
        seen = set()
        for a in soup.find_all("a", href=True):
            title = clean_text(a.get_text(" ", strip=True))
            href = urljoin(base_url, a["href"])
            if "招聘" not in title or len(title) < 10 or href in seen:
                continue
            if "mohrss.gov.cn" not in href or "/zpgg/" not in href:
                continue
            seen.add(href)
            # 公告标题通常形如「单位名称 + 年度 + 公开招聘...公告」
            company = re.split(r"20\d{2}年度?|20\d{2}年", title)[0].strip("（）() ")
            company = company[:60] or "事业单位公开招聘"
            row_text = clean_text(a.find_parent("tr").get_text(" ", strip=True)) if a.find_parent("tr") else ""
            date_match = re.search(r"20\d{2}-\d{2}-\d{2}", row_text)
            results.append(
                build_item(
                    title=title,
                    company=company,
                    category="事业单位",
                    job_type="事业编制",
                    description=f"来源：中国公共招聘网事业单位公开招聘公告\n{title}",
                    url=href,
                    publish_date=date_match.group(0) if date_match else "",
                )
            )
        if not seen:
            break
    return results[:max_jobs] if max_jobs > 0 else results
