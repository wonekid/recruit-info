"""接口端到端测试：使用独立临时 SQLite 数据库，不依赖外网"""
import os
import re
import tempfile
import unittest
from pathlib import Path

TMP_DIR = tempfile.TemporaryDirectory(prefix="zhaopin_test_")
os.environ["ZHAOPIN_DB_PATH"] = str(Path(TMP_DIR.name) / "test.db")
os.environ["ZHAOPIN_SKIP_SEED_CRAWL"] = "1"

from fastapi.testclient import TestClient  # noqa: E402

from app.crawler.providers import get_provider  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Job  # noqa: E402
from app.utils import EXPERIENCE_OPTIONS, hash_job, infer_education_level, parse_experience_years  # noqa: E402


class ApiEndToEndTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)
        TMP_DIR.cleanup()

    def test_full_flow(self):
        client = self.client

        # 健康检查与前端首页、静态资源
        self.assertEqual(client.get("/api/health").json()["status"], "ok")
        index_html = client.get("/").text
        self.assertIn("招聘助手", index_html)
        asset_match = re.search(r'src="(/assets/[^"]+)"', index_html)
        self.assertIsNotNone(asset_match)
        self.assertEqual(client.get(asset_match.group(1)).status_code, 200)

        # 内置真实数据源与默认定时任务
        sources = client.get("/api/sources").json()
        self.assertEqual(len(sources), 12)
        self.assertTrue(all(s["enabled"] for s in sources))
        self.assertTrue(all("provider" in s["config"] for s in sources))
        tasks = client.get("/api/tasks").json()
        self.assertEqual(len(tasks), 1)
        self.assertIsNotNone(tasks[0]["next_run_at"])

        # 所有已注册适配器可加载
        for provider in ["tencent", "bytedance", "baidu", "meituan", "alibaba", "jd",
                         "huawei", "moka", "guopin", "institution_mohrss"]:
            self.assertTrue(callable(get_provider(provider)))

        # 学历等级推断与去重指纹
        self.assertEqual(infer_education_level("硕士及以上"), 3)
        self.assertEqual(infer_education_level("本科及以上"), 2)
        self.assertEqual(hash_job("https://a", "X", "Y"), hash_job("https://a", "X", "Y"))

        # 用离线数据源验证抓取、去重与岗位筛选
        created = client.post(
            "/api/sources",
            json={"name": "离线测试源", "code": "offline_test", "category": "大厂",
                  "config": {"mode": "demo", "source_code": "demo_bigtech"}},
        ).json()
        crawl = client.post(f"/api/sources/{created['id']}/crawl").json()
        self.assertEqual(crawl["fetched"], 12)
        self.assertEqual(crawl["created"], 12)
        again = client.post(f"/api/sources/{created['id']}/crawl").json()
        self.assertEqual(again["created"], 0)
        self.assertEqual(again["updated"], 12)
        self.assertEqual(client.get("/api/jobs/stats").json()["total"], 12)

        # 全国地市筛选：选「上海市」应命中「中国/上海」「上海市」及多工作地点「北京/上海/杭州/深圳」
        db = SessionLocal()
        try:
            db.add_all([
                Job(hash_key=hash_job("https://a/1", "岗位A", "上海某公司"), title="岗位A",
                    company="上海某公司", category="大厂", location="中国/上海",
                    education="本科及以上", education_level=2),
                Job(hash_key=hash_job("https://a/2", "岗位B", "上海另一公司"), title="岗位B",
                    company="上海另一公司", category="大厂", location="上海市",
                    education="本科及以上", education_level=2),
                Job(hash_key=hash_job("https://a/3", "岗位C", "多地点公司"), title="岗位C",
                    company="多地点公司", category="大厂", location="北京/上海/杭州/深圳",
                    education="本科及以上", education_level=2),
            ])
            db.commit()
        finally:
            db.close()
        sh = client.get("/api/jobs", params={"location": "上海市"}).json()
        sh_locations = {item["location"] for item in sh["items"]}
        self.assertIn("中国/上海", sh_locations)
        self.assertIn("上海市", sh_locations)
        self.assertIn("北京/上海/杭州/深圳", sh_locations)
        hz = client.get("/api/jobs", params={"location": "杭州"}).json()
        self.assertIn("北京/上海/杭州/深圳", {item["location"] for item in hz["items"]})
        comp = client.get("/api/jobs", params={"company": "上海某"}).json()
        self.assertEqual(comp["total"], 1)

        # 统一经验档位：选「1年以上」应命中 1-3年、1年以上、1年及以上、3~5年 等不同写法
        self.assertEqual(parse_experience_years("1-3年"), (1, 3))
        self.assertEqual(parse_experience_years("1年及以上"), (1, 0))
        self.assertEqual(parse_experience_years("3~5年"), (3, 5))
        self.assertEqual(parse_experience_years("1年以内"), (0, 1))
        self.assertEqual(client.get("/api/jobs/options").json()["experiences"], EXPERIENCE_OPTIONS)
        exp_samples = [
            ("1-3年", 1, 3), ("1年以上", 1, 0), ("1年及以上", 1, 0),
            ("3~5年", 3, 5), ("经验不限", 0, 0), ("应届生", 0, 0),
        ]
        db = SessionLocal()
        try:
            for idx, (text, low, high) in enumerate(exp_samples):
                db.add(Job(
                    hash_key=hash_job(f"https://exp/{idx}", f"经验岗位{idx}", "经验测试公司"),
                    title=f"经验岗位{idx}", company="经验测试公司", category="大厂",
                    experience=text, experience_min=low, experience_max=high,
                ))
            db.commit()
        finally:
            db.close()
        over1 = client.get("/api/jobs", params={"experience": "1年以上", "page_size": 100}).json()
        self.assertEqual(
            {item["experience"] for item in over1["items"] if item["company"] == "经验测试公司"},
            {"1-3年", "1年以上", "1年及以上", "3~5年"},
        )
        over3 = client.get("/api/jobs", params={"experience": "3年以上", "page_size": 100}).json()
        self.assertEqual(
            {item["experience"] for item in over3["items"] if item["company"] == "经验测试公司"},
            {"3~5年"},
        )
        fresh = client.get("/api/jobs", params={"experience": "应届生", "page_size": 100}).json()
        self.assertEqual(
            {item["experience"] for item in fresh["items"] if item["company"] == "经验测试公司"},
            {"应届生"},
        )

        kw = client.get("/api/jobs", params={"keyword": "Java"}).json()
        self.assertGreater(kw["total"], 0)
        edu = client.get("/api/jobs", params={"my_education": "本科"}).json()
        self.assertGreater(edu["total"], 0)
        self.assertTrue(all(item["education_level"] <= 2 for item in edu["items"]))
        major = client.get("/api/jobs", params={"major": "计算机"}).json()
        self.assertGreater(major["total"], 0)
        paged = client.get("/api/jobs", params={"page": 1, "page_size": 5}).json()
        self.assertEqual(len(paged["items"]), 5)
        detail = client.get(f"/api/jobs/{paged['items'][0]['id']}").json()
        self.assertTrue(detail["title"])
        self.assertIsInstance(detail["tags"], list)
        self.assertIn("大厂", client.get("/api/jobs/options").json()["categories"])

        # 编辑数据源
        updated = client.put(f"/api/sources/{created['id']}", json={"name": "离线测试源2"}).json()
        self.assertEqual(updated["name"], "离线测试源2")

        # 定时任务：限定离线数据源后立即执行，避免测试依赖外网
        client.put(f"/api/tasks/{tasks[0]['id']}", json={"source_ids": [created['id']]})
        run = client.post(f"/api/tasks/{tasks[0]['id']}/run").json()
        self.assertEqual(run["fetched"], 12)
        self.assertEqual(run["created"], 0)
        client.put(f"/api/tasks/{tasks[0]['id']}", json={"source_ids": []})

        # 删除数据源（历史岗位保留）
        self.assertEqual(client.delete(f"/api/sources/{created['id']}").status_code, 200)
        self.assertEqual(client.get("/api/jobs/stats").json()["total"], 21)

        # 新建 interval 任务、删除、非法 cron 校验
        new_task = client.post(
            "/api/tasks",
            json={"name": "每两小时抓取", "trigger_type": "interval", "interval_minutes": 120,
                  "source_ids": [sources[0]["id"]]},
        ).json()
        self.assertIsNotNone(new_task["next_run_at"])
        self.assertEqual(client.delete(f"/api/tasks/{new_task['id']}").status_code, 200)
        self.assertEqual(
            client.post("/api/tasks", json={"name": "非法", "trigger_type": "cron", "cron_expr": "bad expr"}).status_code,
            400,
        )

        # 执行日志
        logs = client.get("/api/logs", params={"limit": 20}).json()
        self.assertGreater(len(logs), 0)
        self.assertIn("抓取完成", logs[0]["message"])


if __name__ == "__main__":
    unittest.main()
