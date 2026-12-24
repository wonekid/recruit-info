"""真实招聘官网专用适配器注册表"""
from typing import Any, Callable

from ..base import JobItem

ProviderFunc = Callable[[dict[str, Any]], list[JobItem]]


def get_provider(name: str) -> ProviderFunc:
    from .bigtech import crawl_alibaba, crawl_baidu, crawl_bytedance, crawl_jd, crawl_meituan, crawl_tencent
    from .guopin import crawl_guopin
    from .huawei import crawl_huawei
    from .institution import crawl_institution_mohrss
    from .moka import crawl_moka

    providers: dict[str, ProviderFunc] = {
        "tencent": crawl_tencent,
        "bytedance": crawl_bytedance,
        "baidu": crawl_baidu,
        "meituan": crawl_meituan,
        "alibaba": crawl_alibaba,
        "jd": crawl_jd,
        "moka": crawl_moka,
        "huawei": crawl_huawei,
        "guopin": crawl_guopin,
        "institution_mohrss": crawl_institution_mohrss,
    }
    if name not in providers:
        raise ValueError(f"未注册的抓取适配器: {name}")
    return providers[name]
