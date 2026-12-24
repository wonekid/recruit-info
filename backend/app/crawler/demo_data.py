"""内置演示岗位数据：用于开箱即用体验筛选与定时抓取流程

真实站点接入请通过数据源配置中的 json / html 模式设置实际接口或页面选择器。
"""
from datetime import datetime
from typing import Any

from .base import JobItem

SAMPLE_JOBS: list[dict[str, Any]] = [
    # ===== 大厂 =====
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "腾讯",
        "title": "后端开发工程师（Go/Java）", "department": "微信事业群",
        "location": "深圳", "education": "本科及以上", "major": "计算机科学与技术、软件工程",
        "experience": "3-5年", "salary": "30-50K·16薪", "job_type": "全职",
        "description": "负责微信后台核心服务的设计与研发，保障高并发场景下的系统稳定性；熟悉分布式系统、微服务与数据库优化。",
        "tags": ["Go", "Java", "高并发", "分布式"], "publish_date": "2026-12-20",
        "url": "https://careers.tencent.com/demo/job/1001",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "腾讯",
        "title": "前端开发工程师（Vue3）", "department": "云与智慧产业事业群",
        "location": "北京", "education": "本科及以上", "major": "计算机科学与技术、软件工程",
        "experience": "1-3年", "salary": "25-40K·16薪", "job_type": "全职",
        "description": "负责腾讯云控制台前端研发，使用 Vue3 + TypeScript 构建中后台应用，优化页面性能与交互体验。",
        "tags": ["Vue3", "TypeScript", "前端"], "publish_date": "2026-12-18",
        "url": "https://careers.tencent.com/demo/job/1002",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "阿里巴巴",
        "title": "Java 研发工程师", "department": "阿里云智能",
        "location": "杭州", "education": "本科及以上", "major": "计算机科学与技术、电子信息工程",
        "experience": "3-5年", "salary": "35-55K·16薪", "job_type": "全职",
        "description": "参与云原生管控平台研发，负责大规模集群调度、高可用架构设计与性能优化。",
        "tags": ["Java", "云计算", "中间件"], "publish_date": "2026-12-22",
        "url": "https://talent.alibaba.com/demo/job/2001",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "阿里巴巴",
        "title": "数据分析师", "department": "淘天集团",
        "location": "杭州", "education": "本科及以上", "major": "统计学、数学与应用数学、计算机科学与技术",
        "experience": "1-3年", "salary": "25-40K·16薪", "job_type": "全职",
        "description": "负责电商业务核心指标体系建设、用户行为分析与实验评估，熟练使用 SQL 与 Python。",
        "tags": ["SQL", "Python", "数据分析"], "publish_date": "2026-12-15",
        "url": "https://talent.alibaba.com/demo/job/2002",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "字节跳动",
        "title": "推荐算法工程师", "department": "抖音推荐",
        "location": "北京", "education": "硕士及以上", "major": "计算机科学与技术、人工智能、模式识别",
        "experience": "3-5年", "salary": "45-70K·15薪", "job_type": "全职",
        "description": "负责短视频推荐模型迭代，涉及召回、排序与多目标优化，具备深度学习与大规模训练经验。",
        "tags": ["推荐系统", "深度学习", "Python"], "publish_date": "2026-12-23",
        "url": "https://jobs.bytedance.com/demo/job/3001",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "字节跳动",
        "title": "商业化产品经理", "department": "商业化中台",
        "location": "上海", "education": "本科及以上", "major": "不限专业",
        "experience": "3-5年", "salary": "35-55K·15薪", "job_type": "全职",
        "description": "负责广告投放产品规划与策略设计，结合数据分析推动商业化收入增长。",
        "tags": ["产品经理", "商业化"], "publish_date": "2026-12-19",
        "url": "https://jobs.bytedance.com/demo/job/3002",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "华为",
        "title": "嵌入式软件工程师", "department": "终端 BG",
        "location": "深圳", "education": "本科及以上", "major": "电子信息工程、通信工程、自动化",
        "experience": "1-3年", "salary": "25-40K·14薪", "job_type": "全职",
        "description": "负责智能终端底层驱动与固件开发，熟悉 C/C++、RTOS 与硬件调试流程。",
        "tags": ["C/C++", "嵌入式", "驱动"], "publish_date": "2026-12-21",
        "url": "https://career.huawei.com/demo/job/4001",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "华为",
        "title": "5G 通信算法工程师", "department": "2012 实验室",
        "location": "西安", "education": "硕士及以上", "major": "通信工程、电子信息工程",
        "experience": "不限", "salary": "30-50K·14薪", "job_type": "全职",
        "description": "研究下一代无线通信物理层关键技术，负责算法仿真、标准化提案与原型验证。",
        "tags": ["5G", "信号处理", "MATLAB"], "publish_date": "2026-12-16",
        "url": "https://career.huawei.com/demo/job/4002",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "美团",
        "title": "测试开发工程师", "department": "到店事业群",
        "location": "北京", "education": "本科及以上", "major": "计算机科学与技术、软件工程",
        "experience": "1-3年", "salary": "22-35K·15薪", "job_type": "全职",
        "description": "负责自动化测试平台建设与质量保障体系建设，熟悉 Python、Pytest 与 CI/CD。",
        "tags": ["自动化测试", "Python", "质量保障"], "publish_date": "2026-12-17",
        "url": "https://zhaopin.meituan.com/demo/job/5001",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "百度",
        "title": "大模型推理优化工程师", "department": "AI 技术平台",
        "location": "北京", "education": "硕士及以上", "major": "计算机科学与技术、人工智能",
        "experience": "3-5年", "salary": "45-75K·16薪", "job_type": "全职",
        "description": "负责大语言模型推理引擎优化，涵盖算子融合、量化加速与分布式推理调度。",
        "tags": ["大模型", "CUDA", "推理优化"], "publish_date": "2026-12-24",
        "url": "https://talent.baidu.com/demo/job/6001",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "京东",
        "title": "供应链算法工程师", "department": "京东物流",
        "location": "北京", "education": "硕士及以上", "major": "运筹学、数学与应用数学、计算机科学与技术",
        "experience": "3-5年", "salary": "35-55K·16薪", "job_type": "全职",
        "description": "负责仓网规划、库存补货与路径优化算法建模，结合运筹优化与机器学习方法落地业务。",
        "tags": ["运筹优化", "Python", "供应链"], "publish_date": "2026-12-14",
        "url": "https://zhaopin.jd.com/demo/job/7001",
    },
    {
        "source_code": "demo_bigtech", "category": "大厂", "company": "拼多多",
        "title": "客户端开发工程师（Android）", "department": "平台研发",
        "location": "上海", "education": "本科及以上", "major": "计算机科学与技术、软件工程",
        "experience": "3-5年", "salary": "35-60K·16薪", "job_type": "全职",
        "description": "负责主站 Android 客户端架构演进、启动与内存性能优化及稳定性治理。",
        "tags": ["Android", "Kotlin", "性能优化"], "publish_date": "2026-12-12",
        "url": "https://careers.pinduoduo.com/demo/job/8001",
    },

    # ===== 国聘网（央企 / 国企）=====
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "中国电子科技集团有限公司",
        "title": "雷达信号处理研发岗", "department": "第十四研究所",
        "location": "南京", "education": "硕士及以上", "major": "电子信息工程、通信工程、信号与信息处理",
        "experience": "不限", "salary": "18-25K", "job_type": "全职",
        "description": "从事雷达信号处理算法设计与工程实现，需具备扎实的数字信号处理基础，政审合格。",
        "tags": ["央企", "信号处理", "国防科技"], "publish_date": "2026-12-22",
        "url": "https://www.iguopin.com/demo/job/9001",
    },
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "中国移动通信集团",
        "title": "网络运维与优化工程师", "department": "省公司网络部",
        "location": "广州", "education": "本科及以上", "major": "通信工程、电子信息工程、计算机科学与技术",
        "experience": "1-3年", "salary": "12-18K", "job_type": "全职",
        "description": "负责移动通信网络日常运维、故障定位与性能优化，熟悉 5G 网络协议与信令分析。",
        "tags": ["央企", "5G", "网络优化"], "publish_date": "2026-12-20",
        "url": "https://www.iguopin.com/demo/job/9002",
    },
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "国家能源投资集团",
        "title": "电气运行值班员", "department": "火电分公司",
        "location": "太原", "education": "大专及以上", "major": "电气自动化技术、电力系统自动化",
        "experience": "不限", "salary": "8-12K", "job_type": "全职",
        "description": "负责发电机组电气设备监盘、巡检与异常处置，需适应倒班工作制。",
        "tags": ["央企", "电力", "倒班"], "publish_date": "2026-12-18",
        "url": "https://www.iguopin.com/demo/job/9003",
    },
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "中国中车集团有限公司",
        "title": "机械结构设计师", "department": "轨道交通装备研究院",
        "location": "青岛", "education": "硕士及以上", "major": "机械工程、车辆工程、材料成型及控制工程",
        "experience": "不限", "salary": "15-22K", "job_type": "全职",
        "description": "承担轨道交通车辆车体结构设计与强度仿真，熟练使用 SolidWorks、ANSYS 等工具。",
        "tags": ["央企", "机械设计", "仿真"], "publish_date": "2026-12-19",
        "url": "https://www.iguopin.com/demo/job/9004",
    },
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "中国石油天然气集团",
        "title": "钻井工程技术员", "department": "油田勘探开发研究院",
        "location": "大庆", "education": "本科及以上", "major": "石油工程、地质工程、资源勘查工程",
        "experience": "不限", "salary": "10-15K", "job_type": "全职",
        "description": "负责钻井工艺方案设计与现场技术支持，可接受野外及海外项目派驻。",
        "tags": ["央企", "石油", "野外作业"], "publish_date": "2026-12-15",
        "url": "https://www.iguopin.com/demo/job/9005",
    },
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "中国核工业集团",
        "title": "核安全与辐射防护工程师", "department": "核电运行基地",
        "location": "秦山", "education": "本科及以上", "major": "核工程与核技术、辐射防护、安全工程",
        "experience": "1-3年", "salary": "14-20K", "job_type": "全职",
        "description": "负责核电站辐射监测、安全评估与防护管理，严格遵守核安全法规要求。",
        "tags": ["央企", "核电", "安全"], "publish_date": "2026-12-13",
        "url": "https://www.iguopin.com/demo/job/9006",
    },
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "中国航空工业集团",
        "title": "财务资产管理岗", "department": "集团财务部",
        "location": "北京", "education": "本科及以上", "major": "会计学、财务管理、审计学",
        "experience": "1-3年", "salary": "10-15K", "job_type": "全职",
        "description": "负责预算编制、成本核算与财务报表分析，需具备初级及以上会计职称。",
        "tags": ["央企", "财务", "会计"], "publish_date": "2026-12-11",
        "url": "https://www.iguopin.com/demo/job/9007",
    },
    {
        "source_code": "demo_guopin", "category": "国聘网", "company": "中国邮政集团有限公司",
        "title": "数据分析与信息化管理岗", "department": "省分公司信息技术中心",
        "location": "成都", "education": "本科及以上", "major": "计算机科学与技术、信息管理与信息系统、统计学",
        "experience": "不限", "salary": "9-14K", "job_type": "全职",
        "description": "负责经营数据分析与信息系统运维，参与数字化转型项目建设。",
        "tags": ["国企", "数据分析", "信息化"], "publish_date": "2026-12-10",
        "url": "https://www.iguopin.com/demo/job/9008",
    },

    # ===== 事业单位 =====
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "中国科学院计算技术研究所",
        "title": "助理研究员（人工智能方向）", "department": "智能算法实验室",
        "location": "北京", "education": "博士", "major": "计算机科学与技术、人工智能",
        "experience": "不限", "salary": "按事业单位标准", "job_type": "事业编制",
        "description": "从事人工智能基础理论与芯片架构前沿研究，发表高水平论文并承担国家级科研项目。",
        "tags": ["事业单位", "科研", "博士"], "publish_date": "2026-12-23",
        "url": "https://www.ict.ac.cn/demo/job/11001",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "北京大学第一医院",
        "title": "临床医师（心血管内科）", "department": "心血管内科",
        "location": "北京", "education": "硕士及以上", "major": "临床医学、内科学",
        "experience": "不限", "salary": "按医院标准", "job_type": "事业编制",
        "description": "承担心血管内科临床诊疗与教学科研工作，须具备执业医师资格证与规培合格证。",
        "tags": ["事业单位", "医疗", "医师"], "publish_date": "2026-12-21",
        "url": "https://www.pkufh.com/demo/job/11002",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某市第一中学",
        "title": "高中信息技术教师", "department": "信息中心",
        "location": "苏州", "education": "本科及以上", "major": "计算机科学与技术、教育技术学",
        "experience": "不限", "salary": "按教师编制标准", "job_type": "事业编制",
        "description": "负责高中信息技术课程教学与校园信息化建设，需持有对应学科教师资格证。",
        "tags": ["事业单位", "教师", "编制"], "publish_date": "2026-12-20",
        "url": "https://www.suzhou.edu.cn/demo/job/11003",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某省人民医院",
        "title": "护理人员", "department": "护理部",
        "location": "武汉", "education": "大专及以上", "major": "护理学",
        "experience": "不限", "salary": "按医院标准", "job_type": "合同制",
        "description": "负责临床护理与健康宣教工作，须具备护士执业资格证书，有ICU经验者优先。",
        "tags": ["事业单位", "护理", "医院"], "publish_date": "2026-12-18",
        "url": "https://www.hbhospital.com/demo/job/11004",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某市图书馆",
        "title": "古籍整理与文献保护岗", "department": "古籍部",
        "location": "杭州", "education": "硕士及以上", "major": "中国语言文学、历史学、图书馆学",
        "experience": "不限", "salary": "按事业单位标准", "job_type": "事业编制",
        "description": "负责古籍编目、修复与数字化建设，具备文献学或古籍保护相关研究背景。",
        "tags": ["事业单位", "文化", "文献"], "publish_date": "2026-12-17",
        "url": "https://www.hzlib.cn/demo/job/11005",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某生态环境监测中心",
        "title": "环境监测分析工程师", "department": "水质监测室",
        "location": "南京", "education": "本科及以上", "major": "环境工程、应用化学、分析化学",
        "experience": "1-3年", "salary": "按事业单位标准", "job_type": "事业编制",
        "description": "负责水体与大气样品采集、实验室分析及监测报告编制，熟悉色谱质谱仪器操作。",
        "tags": ["事业单位", "环保", "实验"], "publish_date": "2026-12-16",
        "url": "https://www.njemc.cn/demo/job/11006",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某公办大学",
        "title": "专职辅导员", "department": "学生工作处",
        "location": "西安", "education": "硕士及以上", "major": "思想政治教育、教育学、心理学及相关专业",
        "experience": "不限", "salary": "按事业单位标准", "job_type": "事业编制",
        "description": "负责学生日常思想教育、学业指导与心理疏导，中共党员优先。",
        "tags": ["事业单位", "高校", "辅导员"], "publish_date": "2026-12-14",
        "url": "https://www.xau.edu.cn/demo/job/11007",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某疾病预防控制中心",
        "title": "公共卫生医师", "department": "传染病防控科",
        "location": "重庆", "education": "本科及以上", "major": "预防医学、公共卫生",
        "experience": "不限", "salary": "按事业单位标准", "job_type": "事业编制",
        "description": "负责传染病监测预警、流行病学调查与健康教育，具备执业医师资格优先。",
        "tags": ["事业单位", "公卫", "疾控"], "publish_date": "2026-12-12",
        "url": "https://www.cqcdc.cn/demo/job/11008",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某市自然资源和规划局下属事业单位",
        "title": "测绘与GIS工程师", "department": "地理信息中心",
        "location": "合肥", "education": "本科及以上", "major": "测绘工程、地理信息科学、遥感科学与技术",
        "experience": "不限", "salary": "按事业单位标准", "job_type": "事业编制",
        "description": "负责基础测绘、遥感影像处理与国土空间规划数据建库，熟悉 ArcGIS、QGIS。",
        "tags": ["事业单位", "测绘", "GIS"], "publish_date": "2026-12-11",
        "url": "https://www.hfzrzy.gov.cn/demo/job/11009",
    },
    {
        "source_code": "demo_institution", "category": "事业单位", "company": "某省农业科学研究院",
        "title": "作物育种研究员", "department": "粮食作物研究所",
        "location": "郑州", "education": "博士", "major": "农学、作物遗传育种、生物技术",
        "experience": "不限", "salary": "按事业单位标准", "job_type": "事业编制",
        "description": "开展小麦、玉米新品种选育与分子标记辅助育种研究，承担省部级科研课题。",
        "tags": ["事业单位", "农业", "博士"], "publish_date": "2026-12-09",
        "url": "https://www.hnagri.ac.cn/demo/job/11010",
    },
]


def generate_demo_jobs(config: dict[str, Any]) -> list[JobItem]:
    """按数据源配置生成演示岗位"""
    code = config.get("source_code", "")
    keyword = config.get("keyword", "")
    max_items = config.get("max_items")

    jobs = [dict(item) for item in SAMPLE_JOBS if not code or item["source_code"] == code]
    if keyword:
        jobs = [
            item for item in jobs
            if keyword in item["title"] or keyword in item["company"] or keyword in item["major"]
        ]
    if max_items:
        jobs = jobs[: int(max_items)]

    # 可选：模拟每次抓取产生一条新岗位，用于体验定时任务增量抓取效果
    if config.get("simulate_new"):
        stamp = datetime.now().strftime("%m%d%H%M%S")
        jobs.append({
            "source_code": code or "demo_bigtech",
            "category": config.get("category", "大厂"),
            "company": config.get("company", "演示科技"),
            "title": f"新增岗位（{stamp}）",
            "department": "新业务部门",
            "location": "北京",
            "education": "本科及以上",
            "major": "计算机科学与技术、软件工程",
            "experience": "1-3年",
            "salary": "20-30K",
            "job_type": "全职",
            "description": "由定时任务自动抓取的新增演示岗位，用于验证增量入库与去重机制。",
            "tags": ["定时抓取", "演示"],
            "publish_date": datetime.now().strftime("%Y-%m-%d"),
            "url": f"https://example.com/demo/job/{stamp}",
        })

    result: list[JobItem] = []
    for data in jobs:
        item = JobItem(
            title=data.get("title", ""),
            company=data.get("company", ""),
            category=data.get("category", ""),
            department=data.get("department", ""),
            location=data.get("location", ""),
            education=data.get("education", ""),
            major=data.get("major", ""),
            experience=data.get("experience", ""),
            salary=data.get("salary", ""),
            job_type=data.get("job_type", ""),
            description=data.get("description", ""),
            tags=data.get("tags", []),
            url=data.get("url", ""),
            publish_date=data.get("publish_date", ""),
        )
        result.append(item)
    return result
