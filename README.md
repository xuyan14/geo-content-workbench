# GeoContent Workbench · GEO 内容工作台

面向品牌运营团队的 GEO（生成式引擎优化）一站式工作台：追踪品牌在 AI 搜索中的可见度，并基于监测数据驱动内容生产与发布。

```
AI 问答监测 → 可见度洞察 → 选题沉淀 → 内容生产 → 审核发布
```

- **双数据源**：已配置 [腾讯 Answerbit GEO 平台](https://answerbit.qq.com) OpenAPI 时展示真实监测数据；未接入自动回退本地演示数据（7 天爬升演示批次），体验无差异
- **全流程可走通**：未配置任何 LLM 时生成/审稿/拓词自动降级（模板草稿 / 规则核查），流程不中断
- **离线模式**：后端不可达时自动切换纯前端 mock 数据层，页面完整可逛

## 功能总览

| 模块 | 能力 |
|---|---|
| **监测中心** | 「被看见」KPI（提及率 / Top1率 / Top3率 / 平均提及排名）+「被信任」KPI（品牌内容引用次数 / 品牌内容引用率 / 官网引用率）；品牌 + 竞品按日趋势曲线（四指标切换，图例可点击隐藏）；问题 / 时间 / 模型 / 标签四维筛选 |
| **选题库** | 监测问题统一管理（243 问题全量真实指标）；7 维词包标签筛选；多选批量发起采样；与本地选题联动（「已生成」标记） |
| **大模型回答记录** | 每次采样的原始回答原文（Markdown 渲染）；品牌名及别名高亮；引用来源表格（cited_links：标题 / URL / 域名）；时间 / 模型 / 判定 / 关键字筛选 |
| **证据中心** | 双证据类型切换：**平台品牌证据**（知识卡治理：审核三标记 + 差异对照 + 引文核对；文档三式入库）；**商品证据**（两个独立入口：按导购问题推荐——证据包相似度匹配 + 跨库关键词推荐；按商品 ID 直查；详情按真实素材字段分组：价格优惠 / 规格尺码 / 材质属性 / 卖点文案 / 服务保障 / 图片素材） |
| **内容管理** | 内容列表（Agent / 模板化生成 / 范文仿写 / 上传，规则核查 + AI 审稿）；**发布内容追踪**：发文链接登记与问题多选关联，基于大模型回答 cited_links 归一化匹配的真实引用统计；引用透视（覆盖 KPI、按日引用趋势、问题×内容表现与生产策略延续建议） |
| **内容生产 Agent** | 入口在内容管理右上角：对话式维护生产策略（方法 / 上下文即记忆）；输入框上方预设五种生产模式（对比选购 / 案例实证 / 风险避坑 / FAQ问答 / 场景方案）；证据驱动生成草稿，一键存入内容管理 |

**全项目仅关注四个模型**：DeepSeek、豆包、千问、元宝。

## 快速开始

**在线演示（GitHub Pages，mock 数据）**：https://xuyan14.github.io/geo-content-workbench/
> 纯静态部署，无后端依赖；打开后自动进入离线模式，基于内置 mock 数据完整体验全部页面（真实词包问题集 + 演示品牌档案）。

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --port 8787
# 打开 http://localhost:8787（自动建库并写入演示种子数据）
```

或直接 `bash scripts/start.sh`（自动处理进程清理 / venv / 就绪探测）。

> 内置数据说明：监测问题集与词包标签为**真实 GEO 词包数据**（120 条问题 × 7 维标签）；知识库品牌档案「星野优选」为虚构演示数据。离线 mock 模式下另有**真实采样快照**（Answerbit 导出：243 问题 / 7 批次 / 175 条回答含引用链接）与**真实商品素材证据包**（5 导购 query × 4 商品），详见下文「示例数据与再生成」。

## 接入 LLM（可选，强烈建议）

任意 OpenAI-compatible 供应商（DeepSeek / GLM / 豆包 / OpenAI…）均可：

```bash
export DEEPSEEK_API_KEY=sk-xxx   # 或 GLM_API_KEY / OPENAI_API_KEY
```

配置多个时按顺序故障转移；未配置时全流程模板降级仍可走通。

## 接入腾讯 Answerbit GEO 平台（可选）

1. 配置 API Key（任一方式）：
   - 环境变量：`ANSWERBIT_API_KEY` / `ANSWERBIT_TEAM_ID` / `ANSWERBIT_BRAND_ID`
   - 或调用 `PUT /api/answerbit/config`（Key 落库时脱敏存储）
2. 配置成功后本地监测端点（`/api/monitor/*`）自动切换为平台真实数据，失败自动回退

内置 `POST /api/answerbit/call` 全接口通用透传（95 个平台接口，`{path: "/geo/...", payload}`），另有 dashboard / 趋势 / 回答 / 推荐选题 / 文章生成等语义化映射端点，详见 `docs/技术方案.md`。

## 架构

```
FastAPI (uvicorn :8787) ── SQLAlchemy 2.0 ── SQLite（data/workbench.db，自动建表+迁移+seed）
        │
        ├── app/api.py            本地业务端点（/api）
        ├── app/api_answerbit.py  Answerbit 适配（透传/映射/双数据源兼容层）
        ├── app/services/         生成·检索·监测·审稿·拓词·发布
        ├── app/ai/client.py      OpenAI-compatible 多供应商客户端（故障转移）
        └── static/index.html     单文件 SPA（Tailwind CDN + vanilla JS，无构建链）
```

- 后端：Python 3.9+ / FastAPI / SQLAlchemy / httpx
- 前端：单文件原生 SPA，手绘 SVG 图表，无 Node 构建链
- 详见 [docs/技术方案.md](docs/技术方案.md)（字段级接口形状 / 算法规格 / 集成协议）

## 文档

- [docs/产品文档.md](docs/产品文档.md) —— 产品逻辑、模块交互、视觉规范（复现级规格）
- [docs/技术方案.md](docs/技术方案.md) —— 架构、数据模型、API、集成设计、硬参数
- [docs/设计方案.md](docs/设计方案.md) —— 早期产品设计论证

## 回归脚本

```bash
.venv/bin/python scripts/answerbit_e2e.py          # Answerbit 只读接口 E2E（需 env 配置）
.venv/bin/python scripts/answerbit_page_regress.py # Playwright 五页回归
.venv/bin/python scripts/test_answerbit.py         # 无 Key 冒烟（MockTransport）
```

## 维护与交接

### 目录结构（改动高频区）

```
app/                     FastAPI 后端（本地开发模式 :8787）
static/
  index.html             单文件 SPA：全部视图 + 交互（vanilla JS，无构建链）
  mock.js                离线 mock 数据层：覆盖全部 API 路由，Pages 演示的核心
  data/
    real-snapshot.js     真实监测快照（window.WB_REAL_SNAPSHOT，~1.9MB）
    product-evidence.js  真实商品素材证据包（window.WB_PRODUCT_EVIDENCE，~124KB）
    real-queries.js      真实词包问题集（120 条 × 7 维标签）
    knowledge-cards.js   知识卡演示数据
.github/workflows/pages.yml   push static/** 变更自动部署 GitHub Pages
scripts/
  build_mock_snapshot.py    重新生成 real-snapshot.js（从本地 :8787 拉取）
  build_product_evidence.py 重新生成 product-evidence.js（从商品素材 xlsx 生成）
docs/产品文档.md          产品需求（复现级规格，与新功能同步维护）
docs/技术方案.md          架构 / API / 算法 / 集成设计
```

### 示例数据与再生成

| 数据包 | 内容 | 再生成方式 |
|---|---|---|
| `real-snapshot.js` | Answerbit 真实采样：平台档案、243 问题、7 批次、175 条回答（含 cited_links）、7 份分析 | 本地启动后端并配置 Answerbit Key 后：`python3 scripts/build_mock_snapshot.py` |
| `product-evidence.js` | 真实商品素材：5 导购 query × 4 商品，价格/规格/属性/卖点/服务/图集全字段 | 解压商品素材 zip（`query目录/商品ID.xlsx` 结构）后：`python3 scripts/build_product_evidence.py <解压目录>`（需 openpyxl；改脚本顶部 `PICK` 可换 query 或扩量） |

- mock 层有快照时优先用真实数据，无快照回退虚构演示品牌「星野优选」，两套都可完整体验。
- 发文链接的引用统计是**真实计算**：`mock.js` 内 `normUrl` 归一化后扫描快照全部回答的 `cited_links` 匹配；新登记链接持久化在浏览器 `localStorage`（key `wb_content_links`）。

### 前端联调约定

- 前端通过 `realAPI` 请求 `/api/*`；静态托管下 404（非 JSON）自动切换 `mock.js` 的 `mockAPI`，本地开发可用 `localStorage.wb_mock='1'` 强制离线。
- 新增功能优先在 `mock.js` 加路由即可在 Pages 演示；后端接口后补不影响演示。
- 修改大段前端代码后建议 `node --check` 校验提取的内嵌脚本，避免整页 JS 失效。

### 后端待接清单（当前仅 mock 层实现）

| 接口 | 用途 |
|---|---|
| `GET /api/products/queries` | 导购问题证据包列表 |
| `GET /api/products/recommend?q=` | 按导购问题推荐商品 |
| `GET /api/products/evidence?sku=` | 按商品 ID 查证据 |
| `GET/POST /api/content-links`、`PATCH/DELETE /api/content-links/{id}` | 发布内容追踪（链接登记 / 问题关联 / 引用匹配） |
| `POST /api/agent/chat`、`GET /api/agent/strategy` | 内容生产 Agent（策略记忆 + 生成） |

生产环境落地建议：商品证据与发文链接建表落库；引用匹配改为采样入库时后台计算（替代前端全量扫描）；Agent 接入真实 LLM 并将策略持久化到平台档案。

## 致谢

基于对 [Omnirank-GEO](https://github.com/OmnirankGEO/Omnirank-GEO)、[GEORank](https://github.com/yaojingang/GEORank)、[GeoLook](https://github.com/aigclink/geolook) 三个开源 GEO 项目的调研重构，聚焦企业内容工程链路。
