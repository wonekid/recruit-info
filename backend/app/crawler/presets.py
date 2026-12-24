"""内置真实招聘官网数据源预设"""

DEFAULT_SOURCES: list[dict] = [
    {
        "name": "腾讯招聘", "code": "tencent_careers", "category": "大厂",
        "description": "腾讯招聘官网 careers.tencent.com 公开岗位接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "tencent", "page_size": 50, "max_pages": 2, "max_jobs": 80},
    },
    {
        "name": "字节跳动招聘", "code": "bytedance_careers", "category": "大厂",
        "description": "字节跳动招聘官网 jobs.bytedance.com 公开岗位接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "bytedance", "page_size": 50, "max_pages": 2, "max_jobs": 80},
    },
    {
        "name": "百度招聘", "code": "baidu_careers", "category": "大厂",
        "description": "百度招聘官网 talent.baidu.com 社招岗位接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "baidu", "page_size": 20, "max_pages": 4, "max_jobs": 80},
    },
    {
        "name": "美团招聘", "code": "meituan_careers", "category": "大厂",
        "description": "美团招聘官网 zhaopin.meituan.com 社招岗位接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "meituan", "page_size": 50, "max_pages": 2, "max_jobs": 80},
    },
    {
        "name": "阿里巴巴招聘", "code": "alibaba_careers", "category": "大厂",
        "description": "阿里巴巴招聘官网 talent.alibaba.com 岗位搜索接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "alibaba", "page_size": 50, "max_pages": 2, "max_jobs": 80},
    },
    {
        "name": "京东招聘", "code": "jd_careers", "category": "大厂",
        "description": "京东招聘官网 zhaopin.jd.com 社招岗位接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "jd", "page_size": 50, "max_pages": 2, "max_jobs": 80},
    },
    {
        "name": "DeepSeek 招聘", "code": "deepseek_careers", "category": "大厂",
        "description": "DeepSeek 官方招聘站 talent.deepseek.com（Moka 招聘系统）",
        "enabled": True,
        "config": {
            "mode": "provider", "provider": "moka", "org_id": "high-flyer", "site_id": 140576,
            "company": "DeepSeek", "category": "大厂", "page_size": 50, "max_pages": 2, "max_jobs": 60,
        },
    },
    {
        "name": "月之暗面招聘", "code": "moonshot_careers", "category": "大厂",
        "description": "月之暗面 Kimi 官方招聘（Moka 招聘系统）",
        "enabled": True,
        "config": {
            "mode": "provider", "provider": "moka", "org_id": "moonshot", "site_id": 148506,
            "company": "月之暗面", "category": "大厂", "page_size": 50, "max_pages": 1, "max_jobs": 50,
        },
    },
    {
        "name": "智谱 AI 招聘", "code": "zhipu_careers", "category": "大厂",
        "description": "智谱 AI 官方招聘（Moka 招聘系统）",
        "enabled": True,
        "config": {
            "mode": "provider", "provider": "moka", "org_id": "zphz", "site_id": 148983,
            "company": "智谱 AI", "category": "大厂", "page_size": 50, "max_pages": 1, "max_jobs": 50,
        },
    },
    {
        "name": "华为招聘", "code": "huawei_careers", "category": "大厂",
        "description": "华为招聘官网 career.huawei.com 社招岗位接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "huawei", "job_type": "SR", "page_size": 20, "max_pages": 3, "max_jobs": 80},
    },
    {
        "name": "国聘网", "code": "guopin_official", "category": "国聘网",
        "description": "国聘网 iguopin.com 央企国企与校招岗位公开接口",
        "enabled": True,
        "config": {"mode": "provider", "provider": "guopin", "page_size": 20, "max_pages": 3, "max_jobs": 100},
    },
    {
        "name": "中国公共招聘网·事业单位公开招聘", "code": "mohrss_institution", "category": "事业单位",
        "description": "人力资源和社会保障部中国公共招聘网事业单位公开招聘公告",
        "enabled": True,
        "config": {"mode": "provider", "provider": "institution_mohrss", "max_pages": 2, "max_jobs": 40, "timeout": 30, "retries": 3},
    },
]

DEFAULT_TASK = {
    "name": "每日自动抓取所有启用数据源",
    "source_ids": [],
    "trigger_type": "cron",
    "cron_expr": "0 9 * * *",
    "interval_minutes": 60,
    "enabled": True,
}
