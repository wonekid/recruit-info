# 招聘助手

用 vue + python + fastapi + sqlite 实现了一个大厂招聘助手，并实现了以下功能：

* 实现各个大厂、国聘网、事业单位官网招聘岗位抓取；
* 可以配置定时任务，自动抓取最新的岗位信息；
* 页面可以展示岗位 jobs、按照招聘要求筛选（专业、学历等要求）。

## 技术栈

| 层 | 技术 |
| --- | --- |
| 前端 | Vue 3 + Vite |
| 后端 | Python 3.10+ + FastAPI + SQLAlchemy + APScheduler + requests + BeautifulSoup4 + cryptography |
| 数据库 | SQLite（默认 `backend/data/recruit.db`，可用环境变量 `ZHAOPIN_DB_PATH` 覆盖） |

## 目录结构

```
zhaopin-clawer/
├── backend/
│   ├── requirements.txt          # Python 依赖
│   ├── data/                     # SQLite 数据库文件（首次启动自动生成）
│   ├── tests/test_api.py         # 离线接口端到端测试
│   └── app/
│       ├── main.py               # FastAPI 入口，自动初始化并挂载前端构建产物
│       ├── database.py           # 数据库引擎与会话
│       ├── models.py             # 岗位、数据源、定时任务、抓取日志 4 张表
│       ├── schemas.py            # 请求/响应模型
│       ├── utils.py              # 去重哈希、学历等级推断、序列化
│       ├── seed.py               # 初始化内置真实数据源、定时任务与首次抓取
│       ├── scheduler.py          # APScheduler 定时任务调度
│       ├── crawler/
│       │   ├── base.py           # 抓取基类与 provider/json/html 配置化抓取器
│       │   ├── runner.py         # 抓取执行器：去重入库 + 执行日志
│       │   ├── presets.py        # 内置真实数据源预设
│       │   ├── demo_data.py      # 可选离线测试数据源（默认不启用）
│       │   └── providers/        # 各官网专用真实适配器
│       │       ├── bigtech.py    # 腾讯、字节、百度、美团、阿里、京东
│       │       ├── huawei.py     # 华为招聘官网
│       │       ├── moka.py       # Moka 招聘系统（DeepSeek、月之暗面、智谱 AI）
│       │       ├── guopin.py     # 国聘网（含官网签名还原）
│       │       ├── institution.py# 中国公共招聘网事业单位公开招聘
│       │       └── helpers.py    # 字段与学历/专业/经验解析
│       └── routers/
│           ├── jobs.py           # 岗位查询、筛选、统计、详情
│           ├── sources.py        # 数据源管理与抓取
│           └── tasks.py          # 定时任务与执行日志
└── frontend/
    ├── package.json
    ├── vite.config.js            # 开发代理 /api -> 127.0.0.1:8000
    ├── dist/                     # 前端构建产物
    └── src/
        ├── api.js
        ├── App.vue
        ├── style.css
        └── components/
            ├── JobBoard.vue      # 岗位展示与筛选
            ├── SourceManager.vue # 数据源管理
            └── TaskManager.vue   # 定时任务与日志
```

## 已接入的真实招聘数据源

内置 12 个数据源均直连对应官网公开接口，默认启用，首次启动会自动抓取真实岗位（约 700 条，可通过各数据源配置的 `max_pages` / `max_jobs` 调整抓取量）：

| 数据源 | 类别 | 官网来源 |
| --- | --- | --- |
| 腾讯招聘 | 大厂 | `careers.tencent.com` 岗位查询接口 |
| 字节跳动招聘 | 大厂 | `jobs.bytedance.com` 岗位搜索接口 |
| 百度招聘 | 大厂 | `talent.baidu.com` 社招岗位接口 |
| 美团招聘 | 大厂 | `zhaopin.meituan.com` 社招岗位接口 |
| 阿里巴巴招聘 | 大厂 | `talent.alibaba.com` 岗位搜索接口 |
| 京东招聘 | 大厂 | `zhaopin.jd.com` 社招岗位接口 |
| 华为招聘 | 大厂 | `career.huawei.com` 社招岗位分页接口 |
| DeepSeek 招聘 | 大厂 | `talent.deepseek.com`（Moka 招聘系统，AES 解密） |
| 月之暗面招聘 | 大厂 | Moka 招聘系统 |
| 智谱 AI 招聘 | 大厂 | Moka 招聘系统 |
| 国聘网 | 国聘网 | `iguopin.com` 岗位推荐接口（还原官网签名） |
| 中国公共招聘网·事业单位公开招聘 | 事业单位 | 人社部 `job.mohrss.gov.cn` 公开招聘公告 |

系统升级时会自动清理旧版本内置的演示数据源与演示岗位，并保留用户自定义数据源与历史岗位。

## 环境准备与安装

需要 Python 3.10+ 与 Node.js 18+。

```bash
# 后端：创建虚拟环境并安装依赖
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 前端：安装依赖
cd ../frontend
npm install
```

如果 `pip install` 提示 `externally-managed-environment`，可使用项目虚拟环境，或改用 `uv pip install --python backend/.venv/bin/python -r backend/requirements.txt`。

## 启动方式

### 方式一：单服务运行（推荐）

先构建前端，再启动后端，只需访问 `http://127.0.0.1:8000`：

```bash
cd frontend && npm run build
cd ../backend && .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

接口文档：`http://127.0.0.1:8000/docs`

首次启动会执行建表、写入内置数据源与默认定时任务，并抓取一次所有启用的真实数据源，因此页面打开后即可看到真实岗位。抓取耗时取决于网络，通常在 20 秒内完成。

### 方式二：前后端分别开发

```bash
# 终端 1：后端（支持热重载）
cd backend && .venv/bin/uvicorn app.main:app --reload --port 8000

# 终端 2：前端（Vite 自动将 /api 代理到后端）
cd frontend && npm run dev
```

访问 `http://127.0.0.1:5173`。

## 使用说明

### 1. 岗位广场

* 顶部展示岗位总数、按类别（大厂 / 国聘网 / 事业单位）统计以及最近抓取时间。
* 筛选条件：关键词（职位、公司、描述、标签）、招聘类别、公司/单位、工作地点、岗位学历要求、我的学历（只看可投递岗位，即岗位要求不高于所选学历）、专业要求（多个用逗号分隔，命中任一即可）、经验要求、排序方式；各下拉框均支持输入关键字搜索与模糊选中。
* 工作地点下拉为全国 342 个标准地市（见 `frontend/src/cities.js`），与岗位实际地点无关；选中「上海市」等标准地市时，后端按城市关键词做包含匹配，因此「上海」「上海市」「中国/上海」以及「北京/上海/杭州/深圳」等多工作地点岗位都会出现在结果中。类别、单位、学历同样按「包含」匹配。
* 经验要求下拉为统一标准档位（`不限 / 应届生 / 1年以内 / 1年以上 / 2年以上 / 3年以上 / 5年以上 / 10年以上`），不从岗位经验文本生成选项；入库时由 `parse_experience_years` 将「1-3年」「1年以上」「1年及以上」「3~5年」等写法解析为最低/最高年限，选「1年以上」即命中所有最低年限不低于 1 年的岗位，兼容旧库会自动回填。
* 点击「查看详情」可查看完整岗位描述与原始招聘页链接；支持分页。

### 2. 数据源管理

* 支持启用/停用、立即抓取、编辑抓取配置、新增与删除数据源；删除数据源会保留已抓取的历史岗位。
* 顶部「立即抓取全部」会执行所有已启用数据源，并展示每个数据源的抓取状态、最近抓取时间与结果消息。
* 学历等级（大专 1、本科 2、硕士 3、博士 4、不限 0）由任职要求文本自动推断，用于「我的学历」可投递筛选；岗位按 `url + title + company` 去重。

### 3. 定时任务

* 默认内置「每日自动抓取所有启用数据源」（Cron `0 9 * * *`，每天 09:00 执行）。
* 支持新建/编辑/启停/删除任务，触发方式可选 Cron（5 段：分 时 日 月 周）或固定间隔（分钟）；可指定目标数据源，不选则覆盖全部已启用数据源。
* 支持「立即执行」，页面下方展示抓取执行日志（时间、来源/任务、状态、抓取/新增/更新条数、详情）。
* 任务配置持久化在 SQLite，服务启动时自动恢复调度并计算下次执行时间。

## 数据源抓取配置说明

每个数据源的 `config` 为 JSON，支持三种模式：

### provider 模式（内置官网适配器）

按 `provider` 名称调用 `backend/app/crawler/providers/` 中的专用适配器，可配置抓取页数与条数：

```json
{
  "mode": "provider",
  "provider": "tencent",
  "page_size": 50,
  "max_pages": 2,
  "max_jobs": 80,
  "keyword": ""
}
```

已注册适配器：`tencent`、`bytedance`、`baidu`、`meituan`、`alibaba`、`jd`、`huawei`、`moka`、`guopin`、`institution_mohrss`。其中 `moka` 还支持配置 `org_id` / `site_id` / `company` 接入其他 Moka 租户。

招聘官网的页面结构、接口字段与风控策略可能调整；若某个数据源抓取失败，可在执行日志中查看原因，并更新对应适配器或改用 json / html 模式配置。

### json 模式（自定义 JSON 接口）

```json
{
  "mode": "json",
  "url": "https://example.com/api/jobs",
  "method": "POST",
  "body": {"page": 1},
  "headers": {"X-Token": "..."},
  "list_path": "data.list",
  "page_param": "page",
  "page_start": 1,
  "max_pages": 3,
  "field_map": {
    "title": "jobName",
    "company": "companyName",
    "location": "city",
    "education": "education",
    "major": "major",
    "url": "detailUrl"
  },
  "static_fields": {"category": "大厂", "job_type": "全职"}
}
```

* `list_path`：岗位数组在响应 JSON 中的点号路径；`field_map`：目标字段到接口字段的映射（支持点号路径或数组按优先级取值）。
* `page_param` / `page_start` / `max_pages` 控制分页；`static_fields` 为每条岗位补齐固定值。
* 若接口需要表单提交，可配置 `"method": "POST"` 与 `"data": {...}`。

### html 模式（自定义页面解析）

```json
{
  "mode": "html",
  "url": "https://example.com/jobs",
  "item_selector": ".job-list li",
  "page_param": "page",
  "max_pages": 3,
  "field_map": {
    "title": {"selector": ".title a", "attr": "text"},
    "company": {"selector": ".company", "attr": "text"},
    "location": {"selector": ".city", "attr": "text"},
    "url": {"selector": ".title a", "attr": "href"}
  },
  "static_fields": {"category": "事业单位"},
  "detail": {"selector": ".job-description", "field": "description"}
}
```

* `item_selector`：单条岗位容器的选择器；`field_map` 每项支持 `selector`、`attr`（`text` 或 HTML 属性名）、可选 `regex` 提取。
* `detail`：可选，按 `item.url` 抓取详情页并写入 `field` 指定字段。

## 运行测试

使用独立临时 SQLite 数据库，不依赖外网：

```bash
cd backend
.venv/bin/python -m unittest discover -s tests -v
```

测试覆盖首页与静态资源、内置真实数据源与适配器注册、去重抓取、岗位筛选与分页、数据源增删改、定时任务执行与校验、执行日志。
