# 招聘助手

用 vue + python + fastapi + sqlite 实现一个招聘助手，并实现以下功能：

* 实现各个大厂、国聘网、事业单位官网招聘岗位抓取；
* 可以配置定时任务，自动抓取最新的岗位信息；
* 页面可以展示岗位 jobs、按照招聘要求筛选（专业、学历等要求）。

## 技术栈

| 层 | 技术 |
| --- | --- |
| 前端 | Vue 3 + Vite |
| 后端 | Python 3.12 + FastAPI + SQLAlchemy + APScheduler + requests + BeautifulSoup4 |
| 数据库 | SQLite（默认 `backend/data/recruit.db`，可用环境变量 `ZHAOPIN_DB_PATH` 覆盖） |

## 目录结构

```
zhaopin-clawer/
├── backend/
│   ├── requirements.txt          # Python 依赖
│   ├── data/                     # SQLite 数据库文件（首次启动自动生成）
│   ├── tests/test_api.py         # 接口端到端测试
│   └── app/
│       ├── main.py               # FastAPI 入口，自动初始化并挂载前端构建产物
│       ├── database.py           # 数据库引擎与会话
│       ├── models.py             # 岗位、数据源、定时任务、抓取日志 4 张表
│       ├── schemas.py            # 请求/响应模型
│       ├── utils.py              # 去重哈希、学历等级推断、序列化等
│       ├── seed.py               # 首次启动初始化内置数据源与演示岗位
│       ├── scheduler.py          # APScheduler 定时任务调度
│       ├── crawler/
│       │   ├── base.py           # 抓取基类与 json/html/demo 配置化抓取器
│       │   ├── demo_data.py      # 内置演示岗位数据（30 条）
│       │   ├── presets.py        # 内置数据源预设与默认定时任务
│       │   └── runner.py         # 抓取执行器：去重入库 + 执行日志
│       └── routers/
│           ├── jobs.py           # 岗位查询、筛选、统计、详情
│           ├── sources.py        # 数据源管理与抓取
│           └── tasks.py          # 定时任务与执行日志
└── frontend/
    ├── package.json              # 前端依赖与脚本
    ├── vite.config.js            # 开发代理 /api -> 127.0.0.1:8000
    ├── dist/                     # 前端构建产物（npm run build 生成）
    └── src/
        ├── api.js                # 接口请求封装
        ├── App.vue               # 顶部导航、全局抓取与提示
        ├── style.css             # 全局样式
        └── components/
            ├── JobBoard.vue      # 岗位展示与筛选
            ├── SourceManager.vue # 数据源管理
            └── TaskManager.vue   # 定时任务与日志
```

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

### 方式二：前后端分别开发

```bash
# 终端 1：后端（支持热重载）
cd backend && .venv/bin/uvicorn app.main:app --reload --port 8000

# 终端 2：前端（Vite 自动将 /api 代理到后端）
cd frontend && npm run dev
```

访问 `http://127.0.0.1:5173`。

首次启动会自动建表、写入内置数据源与默认定时任务，并抓取一次已启用的演示数据源，因此页面打开后即可看到 30 条岗位数据。

## 使用说明

### 1. 岗位广场

* 顶部展示岗位总数、按类别（大厂 / 国聘网 / 事业单位）统计以及最近抓取时间。
* 筛选条件：关键词（职位、公司、描述、标签）、招聘类别、公司/单位、工作地点、岗位学历要求、我的学历（只看可投递岗位，即岗位要求不高于所选学历）、专业要求（多个用逗号分隔，命中任一即可）、经验要求、排序方式。
* 点击「查看详情」可查看完整岗位描述与原始招聘页链接；支持分页。

### 2. 数据源管理

* 内置 3 个开箱可用的演示数据源（大厂、国聘网、事业单位各一个），以及腾讯、阿里、字节、华为、国聘网、事业单位官网 6 个接入模板（默认停用）。
* 支持启用/停用、立即抓取、编辑抓取配置、新增与删除数据源；删除数据源会保留已抓取的历史岗位。
* 顶部「立即抓取全部」会执行所有已启用数据源。

### 3. 定时任务

* 默认内置「每日自动抓取所有启用数据源」（Cron `0 9 * * *`，每天 09:00 执行）。
* 支持新建/编辑/启停/删除任务，触发方式可选 Cron（5 段：分 时 日 月 周）或固定间隔（分钟）；可指定目标数据源，不选则覆盖全部已启用数据源。
* 支持「立即执行」，页面下方展示抓取执行日志（时间、来源/任务、状态、抓取/新增/更新条数、详情）。
* 任务配置持久化在 SQLite，服务启动时自动恢复调度并计算下次执行时间。

## 数据源抓取配置说明

每个数据源的 `config` 为 JSON，支持三种模式：

### demo 模式

使用内置演示岗位池，适合体验与联调：

```json
{
  "mode": "demo",
  "source_code": "demo_bigtech",
  "category": "大厂",
  "simulate_new": false
}
```

将 `simulate_new` 设为 `true` 可在每次抓取时模拟产生一条新岗位，用于验证定时任务增量入库效果。

### json 模式

适用于返回 JSON 的招聘接口：

```json
{
  "mode": "json",
  "url": "https://example.com/api/jobs",
  "method": "GET",
  "params": {"page": 1, "size": 20},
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
* `static_fields`：为每条岗位补齐固定值；`page_param` / `page_start` / `max_pages` 控制分页。
* 可额外设置 `headers`、`timeout`、`retries`、`method: "POST"` 与 `body`。

### html 模式

适用于服务端渲染的招聘列表页，使用 CSS 选择器提取：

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
  "static_fields": {"category": "国聘网"},
  "detail": {"selector": ".job-description", "field": "description"}
}
```

* `item_selector`：单条岗位容器的选择器；`field_map` 每项支持 `selector`、`attr`（`text` 或 HTML 属性名）、可选 `regex` 提取。
* `detail`：可选，按 `item.url` 抓取详情页并写入 `field` 指定字段。

### 关于真实站点接入

大厂、国聘网与事业单位官网的页面结构、接口字段和反爬策略会持续变化，且不少站点依赖前端动态渲染。内置的真实站点条目为**可编辑的接入模板（默认停用）**，并非开箱即抓。实际接入时请按目标站点当前页面或公开接口，在「编辑配置」中调整 `url`、`list_path` / `item_selector` 与 `field_map` 后启用，并通过「立即抓取」和执行日志核对结果。

岗位按 `url + title + company` 生成唯一指纹去重：重复抓取时已存在岗位会被更新，不会重复入库；学历等级（大专 1、本科 2、硕士 3、博士 4、不限 0）由学历要求文本自动推断，用于「我的学历」可投递筛选。

## 运行测试

使用独立临时 SQLite 数据库，不影响本地数据：

```bash
cd backend
.venv/bin/python -m unittest discover -s tests -v
```

测试覆盖首页与静态资源、岗位筛选与分页、去重抓取、数据源增删改、定时任务执行与校验、执行日志。
