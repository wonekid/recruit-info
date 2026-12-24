"""招聘抓取基类与通用配置化抓取器"""
import re
from dataclasses import asdict, dataclass, field
from typing import Any
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "zh-CN,zh;q=0.9",
}


@dataclass
class JobItem:
    """抓取到的单条岗位数据（入库前的中间结构）"""

    title: str = ""
    company: str = ""
    category: str = ""
    department: str = ""
    location: str = ""
    education: str = ""
    major: str = ""
    experience: str = ""
    salary: str = ""
    job_type: str = ""
    description: str = ""
    tags: list[str] = field(default_factory=list)
    url: str = ""
    publish_date: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def get_by_path(data: Any, path: str) -> Any:
    """按点号路径读取嵌套字典，例如 data.result.items"""
    current = data
    for key in str(path).split("."):
        if not key:
            continue
        if isinstance(current, dict):
            current = current.get(key)
        elif isinstance(current, list) and key.isdigit():
            index = int(key)
            current = current[index] if index < len(current) else None
        else:
            return None
        if current is None:
            return None
    return current


def clean_text(value: Any) -> str:
    """清理标签与多余空白"""
    if value is None:
        return ""
    if isinstance(value, list):
        return "、".join(clean_text(v) for v in value if v)
    text = str(value).strip()
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


class BaseCrawler:
    """所有抓取适配器的基类"""

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    def fetch(self, url: str, **kwargs: Any) -> requests.Response:
        """带超时、重试与默认请求头的 HTTP 请求"""
        headers = {**DEFAULT_HEADERS, **self.config.get("headers", {}), **kwargs.pop("headers", {})}
        timeout = self.config.get("timeout", 15)
        retries = self.config.get("retries", 2)
        method = kwargs.pop("method", "GET").upper()
        body = kwargs.pop("json", None)
        form = kwargs.pop("data", None)
        last_error: Exception | None = None
        for attempt in range(retries + 1):
            try:
                response = requests.request(
                    method,
                    url,
                    headers=headers,
                    timeout=timeout,
                    json=body,
                    data=form,
                    **kwargs,
                )
                response.raise_for_status()
                return response
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt == retries:
                    break
        raise RuntimeError(f"请求失败: {url} ({last_error})")

    def crawl(self) -> list[JobItem]:
        raise NotImplementedError


class ConfigurableCrawler(BaseCrawler):
    """通过数据源 config 驱动的通用抓取器，支持 json / html / demo 三种模式"""

    def crawl(self) -> list[JobItem]:
        mode = self.config.get("mode", "provider")
        if mode == "provider":
            from .providers import get_provider

            provider = get_provider(self.config.get("provider", ""))
            return provider(self.config)
        if mode == "demo":
            from .demo_data import generate_demo_jobs

            return generate_demo_jobs(self.config)
        if mode == "json":
            return self._crawl_json()
        if mode == "html":
            return self._crawl_html()
        raise ValueError(f"不支持的抓取模式: {mode}")

    @staticmethod
    def _apply_static(item: JobItem, static_fields: dict[str, Any]) -> None:
        for key, value in static_fields.items():
            if hasattr(item, key):
                setattr(item, key, clean_text(value) if key != "tags" else value)

    def _extract_json_field(self, record: dict[str, Any], expr: Any) -> str:
        if isinstance(expr, list):
            for sub in expr:
                value = self._extract_json_field(record, sub)
                if value:
                    return value
            return ""
        if isinstance(expr, dict):
            expr = expr.get("path", "")
        value = get_by_path(record, str(expr))
        return clean_text(value)

    def _crawl_json(self) -> list[JobItem]:
        url = self.config.get("url")
        if not url:
            raise ValueError("JSON 模式必须配置 url")
        list_path = self.config.get("list_path", "")
        field_map = self.config.get("field_map", {})
        static_fields = self.config.get("static_fields", {})
        page_param = self.config.get("page_param")
        page_start = int(self.config.get("page_start", 1))
        max_pages = int(self.config.get("max_pages", 1))
        params = dict(self.config.get("params", {}))
        request_kwargs: dict[str, Any] = {"params": params}
        if self.config.get("method") == "POST":
            request_kwargs["method"] = "POST"
            request_kwargs["json"] = self.config.get("body", {})

        results: list[JobItem] = []
        for page in range(page_start, page_start + max_pages):
            if page_param:
                params[page_param] = page
            response = self.fetch(url, **request_kwargs)
            payload = response.json()
            records = get_by_path(payload, list_path) if list_path else payload
            if not isinstance(records, list):
                raise ValueError(f"list_path 未指向数组: {list_path}")
            if not records:
                break
            for record in records:
                if not isinstance(record, dict):
                    continue
                data = {key: self._extract_json_field(record, expr) for key, expr in field_map.items()}
                if not data.get("title"):
                    continue
                data.setdefault("tags", [])
                item = JobItem(**data)
                self._apply_static(item, static_fields)
                if item.url and not item.url.startswith("http"):
                    item.url = urljoin(url, item.url)
                results.append(item)
            if len(records) < int(self.config.get("page_size", len(records))):
                break
        return results

    @staticmethod
    def _extract_html_field(node: Any, rule: Any, base_url: str) -> str:
        if isinstance(rule, str):
            rule = {"selector": rule, "attr": "text"}
        selector = rule.get("selector", "")
        if not selector:
            return ""
        target = node.select_one(selector) if selector != ":self" else node
        if target is None:
            return ""
        attr = rule.get("attr", "text")
        if attr == "text":
            value = clean_text(target.get_text(" ", strip=True))
        else:
            value = clean_text(target.get(attr, ""))
        if value and attr == "href" and not value.startswith("http"):
            value = urljoin(base_url, value)
        regex = rule.get("regex")
        if regex and value:
            match = re.search(regex, value)
            value = match.group(1) if match and match.lastindex else (match.group(0) if match else "")
        return value

    def _crawl_html(self) -> list[JobItem]:
        url = self.config.get("url")
        item_selector = self.config.get("item_selector")
        if not url or not item_selector:
            raise ValueError("HTML 模式必须配置 url 与 item_selector")
        field_map = self.config.get("field_map", {})
        static_fields = self.config.get("static_fields", {})
        page_param = self.config.get("page_param")
        page_start = int(self.config.get("page_start", 1))
        max_pages = int(self.config.get("max_pages", 1))
        params = dict(self.config.get("params", {}))
        detail = self.config.get("detail", {})

        results: list[JobItem] = []
        for page in range(page_start, page_start + max_pages):
            if page_param:
                params[page_param] = page
            response = self.fetch(url, params=params)
            response.encoding = response.apparent_encoding or response.encoding
            soup = BeautifulSoup(response.text, "lxml")
            nodes = soup.select(item_selector)
            if not nodes:
                break
            for node in nodes:
                data = {
                    key: self._extract_html_field(node, rule, url)
                    for key, rule in field_map.items()
                }
                if not data.get("title"):
                    continue
                data.setdefault("tags", [])
                item = JobItem(**data)
                self._apply_static(item, static_fields)
                if detail and item.url:
                    try:
                        detail_resp = self.fetch(item.url)
                        detail_resp.encoding = detail_resp.apparent_encoding or detail_resp.encoding
                        detail_soup = BeautifulSoup(detail_resp.text, "lxml")
                        value = self._extract_html_field(detail_soup, detail.get("selector", ""), item.url)
                        if value:
                            setattr(item, detail.get("field", "description"), value)
                    except Exception:  # noqa: BLE001
                        # 详情页抓取失败不影响列表结果
                        pass
                results.append(item)
            if max_pages == 1:
                break
        return results


def build_crawler(config: dict[str, Any]) -> BaseCrawler:
    """根据配置构造抓取器"""
    return ConfigurableCrawler(config)
