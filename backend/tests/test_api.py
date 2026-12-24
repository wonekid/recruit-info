"""接口端到端测试：使用独立临时 SQLite 数据库"""
import os
import re
import tempfile
import unittest
from pathlib import Path

TMP_DIR = tempfile.TemporaryDirectory(prefix="zhaopin_test_")
os.environ["ZHAOPIN_DB_PATH"] = str(Path(TMP_DIR.name) / "test.db")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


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

        # 首次启动种子数据：30 条岗位、9 个数据源、1 个定时任务
        stats = client.get("/api/jobs/stats").json()
        self.assertEqual(stats["total"], 30)
        self.assertEqual(stats["by_category"]["大厂"], 12)
        sources = client.get("/api/sources").json()
        self.assertEqual(len(sources), 9)
        tasks = client.get("/api/tasks").json()
        self.assertEqual(len(tasks), 1)
        self.assertIsNotNone(tasks[0]["next_run_at"])

        # 岗位筛选：关键词、学历、专业、分页
        kw = client.get("/api/jobs", params={"keyword": "Java"}).json()
        self.assertGreater(kw["total"], 0)
        edu = client.get("/api/jobs", params={"my_education": "本科"}).json()
        self.assertGreater(edu["total"], 0)
        self.assertTrue(all(item["education_level"] <= 2 for item in edu["items"]))
        major = client.get("/api/jobs", params={"major": "临床医学"}).json()
        self.assertGreater(major["total"], 0)
        paged = client.get("/api/jobs", params={"page": 1, "page_size": 5}).json()
        self.assertEqual(len(paged["items"]), 5)
        self.assertEqual(paged["total"], 30)
        detail = client.get(f"/api/jobs/{paged['items'][0]['id']}").json()
        self.assertTrue(detail["title"])
        self.assertIsInstance(detail["tags"], list)
        options = client.get("/api/jobs/options").json()
        self.assertIn("大厂", options["categories"])

        # 手动抓取单源：验证去重（新增 0、更新 12）
        demo_source = next(s for s in sources if s["code"] == "demo_bigtech")
        crawl = client.post(f"/api/sources/{demo_source['id']}/crawl").json()
        self.assertEqual(crawl["fetched"], 12)
        self.assertEqual(crawl["created"], 0)
        self.assertEqual(crawl["updated"], 12)
        self.assertEqual(client.get("/api/jobs/stats").json()["total"], 30)

        # 新增 / 编辑 / 删除数据源
        created = client.post(
            "/api/sources",
            json={"name": "自定义站点", "code": "custom_site", "category": "大厂", "config": {"mode": "demo"}},
        ).json()
        self.assertEqual(created["code"], "custom_site")
        updated = client.put(f"/api/sources/{created['id']}", json={"name": "自定义站点2"}).json()
        self.assertEqual(updated["name"], "自定义站点2")
        self.assertEqual(client.delete(f"/api/sources/{created['id']}").status_code, 200)

        # 定时任务：立即执行、新建 interval 任务、删除
        run = client.post(f"/api/tasks/{tasks[0]['id']}/run").json()
        self.assertEqual(run["fetched"], 30)
        self.assertEqual(run["created"], 0)
        new_task = client.post(
            "/api/tasks",
            json={"name": "每两小时抓取", "trigger_type": "interval", "interval_minutes": 120, "source_ids": [demo_source["id"]]},
        ).json()
        self.assertIsNotNone(new_task["next_run_at"])
        self.assertEqual(client.delete(f"/api/tasks/{new_task['id']}").status_code, 200)

        # 非法 cron 应返回 400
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
