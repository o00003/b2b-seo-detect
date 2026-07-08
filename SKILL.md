---
name: b2b-seo-detect
description: >-
  融合 Google 官方指南 + 实测脚本 + 关键词竞争分析 + 外链审计 + 性能审计的 B2B 外贸独立站全维度 SEO 检测技能。
  丢一个 URL，自动跑 50+ 项检测，输出含修复方案 + Google 依据 + 优先级排名的 HTML 报告。
  适用：B2B 产品站/企业站/外贸独立站。触发词：SEO诊断、网站审计、谷歌排名优化、页面分析、关键词研究、外链分析、性能审计、SEO检测。
metadata:
  author: 砚舟
  version: "2.1"
  source:
    - JeffLi1993/seo-audit-skill (实测脚本基础)
    - google-seo-expert (Google 官方最佳实践)
    - seo-ops (竞品关键词分析)
    - keyword-research (关键词研究/内容选题)
    - backlink-analysis (外链分析)
    - web-performance-audit (Core Web Vitals 性能审计)
  triggers:
    - SEO诊断 / 网站审计 / 页面分析
    - 谷歌排名优化 / SEO优化 / SEO检测
    - 关键词研究 / 挖词 / 内容选题
    - 外链分析 / 反向链接审计
    - 性能审计 / 页面速度 / Core Web Vitals
---

# b2b-seo-detect v2.1 — B2B 外贸独立站全维度 SEO 检测

## 核心理念

六大技能精华合一：

| 来源 | 贡献 | 价值 |
|------|------|------|
| `seo-audit` 实测脚本 | 5 个 Python 脚本 | 确定性数据，不编造 |
| `google-seo-expert` | 207 份 Google 官方文档 | 每条建议都有官方依据 |
| `seo-ops` | 竞品关键词分析方法论 | 告诉你怎么打竞品 |
| `keyword-research` | 8 阶段关键词研究流程 | 搜索量、难度、意图、聚类 |
| `backlink-analysis` | 外链审计框架 | 质量评估、风险信号、竞品差距 |
| `web-performance-audit` | Core Web Vitals 性能审计 | LCP/CLS/INP/TTFB + 加载瓶颈 |

---

## 触发规则

当用户发送 URL + 任意 SEO 相关意图时自动激活，根据意图选择对应模块：

```
www.example.com                        → 全维度检测（技术+B2B+性能）
帮我诊断 xxx.com 的SEO                  → 全维度检测
帮我研究 xxx 行业的关键词               → 关键词研究模块
分析 xxx.com 的外链情况                → 外链分析模块
这个站为什么加载这么慢                  → 性能审计模块
帮我找快赢词 / 内容选题                 → 关键词研究 + 竞品Gap
```

**默认行为**：用户只给 URL 不指定模块 → 跑全维度检测（技术SEO + B2B专有 + 性能概览）。

---

## 六大检测模块

### 模块一：技术 SEO（脚本实测）

| 检测项 | 脚本 | 检查内容 |
|--------|------|----------|
| robots.txt | check-site.py | RFC 9309 解析、Allow/Disallow 逻辑、Googlebot 状态 |
| sitemap.xml | check-site.py | 有效 XML、URL 数量、Last-Mod |
| 404 处理 | check-site.py | 真 404 vs 软 404(200) vs 301 到首页 |
| HTTP→HTTPS | check-site.py | 是否强制 HTTPS |
| www 规范化 | check-site.py | www/非 www 一致性跳转 |
| URL Slug | check-page.py | 小写、连字符、关键词含、停用词 |
| Title | check-page.py | 50-60 字符、关键词位置、品牌 vs 内页 |
| Meta Description | check-page.py | 120-160 字符、价值主张、关键词匹配 |
| H1 | check-page.py | 唯一性、关键词匹配、语义意图 |
| Canonical | check-page.py | 自引用、与最终 URL 匹配 |
| 图片 Alt | check-page.py | 所有 img alt 属性、装饰图片处理 |
| 字数统计 | check-page.py | ≥500 词、薄内容标记 |
| 标题结构 | check-page.py | H2 数量、H3/H2 比例、关键词分布 |
| 内部链接 | check-page.py | 同源链接、锚文本分析 |
| JSON-LD Schema | check-schema.py | @type 检测、必填字段、@graph 扁平化 |
| OG / Twitter Card | check-social.py | og:title/image/description/twitter:card |

### 模块二：B2B 专有检测（LLM 判断）

| 检测项 | 检查内容 |
|--------|----------|
| 产品页结构 | 规格表、MOQ、材质说明、应用场景 |
| 行业术语覆盖 | 目标市场常用行业关键词 |
| CTA 质量 | 询盘入口(Inquiry Form)、联系方式 |
| 证书资质 | ISO/CE/行业认证展示 |
| 工厂实力 | 产线/车间照片、产能数据 |
| 客户案例 | Logo 墙、Case Study、评价 |
| 多语言 | hreflang 配置、语言切换 |
| 移动端适配 | 手机体验、表单可用性 |

### 模块三：E-E-A-T 信任度检测

| 页面 | 要求 | 检测方式 |
|------|------|----------|
| About Us | 必须存在 | HTTP 200 + 页脚可到达 |
| Contact | 必须存在 | HTTP 200 + 含邮箱/表单 |
| Privacy Policy | 必须存在 | HTTP 200 + 页脚链接 |
| Terms of Service | 必须存在 | HTTP 200 + 页脚链接 |

### 模块四：关键词研究（8 阶段流程）

来源：keyword-research（8 阶段 + 扩展模式 + 评分矩阵）

当用户说"帮我挖词""内容选题""研究关键词"时激活此模块。

#### Phase 1/8: Scope
确认产品、受众、业务目标、DR、地理、语言。

#### Phase 2/8: Discover
从核心词、问题词、解决方案词、受众词、行业术语出发。

#### Phase 3/8: Variations
用修饰符和长尾模式扩展：
```
Best/Top/How to/What is/for [audience]/[year]/vs [alternative]
```

#### Phase 4/8: Classify
按意图分类：

| 意图 | 信号 | 内容类型 |
|------|------|----------|
| Informational | what/how/why/guide | 指南、教程 |
| Navigational | brand/product name | 首页、产品页 |
| Commercial | best/top/review/compare | 对比文、评测 |
| Transactional | buy/price/order/wholesale | 产品页、询盘页 |

#### Phase 5/8: Score
```
Opportunity = (Volume × Intent Value) / Difficulty
Intent Value: Informational=1, Navigational=1, Commercial=2, Transactional=3
```

#### Phase 6/8: GEO-Check
标记 AI 回答友好的查询：问题、定义、对比、列表、教程。

#### Phase 7/8: Cluster
将关键词分组为 pillar + cluster 主题集群。

#### Phase 8/8: Deliver
输出：Executive Summary、Quick Wins / Growth / GEO 机会、Topic Clusters、内容日历、Next Steps。

**质量标准**：每条建议必须包含至少一个具体数字。

### 模块五：外链分析

来源：backlink-analysis（质量评估 + 风险信号 + 竞品差距）

当用户说"外链分析""反向链接""链接审计"时激活此模块。

#### 关键指标

| 指标 | 含义 |
|------|------|
| Referring Domains | 链接独立站点数 |
| Backlinks | 链接总数 |
| DR/DA | 域名强度 |
| Anchor Text Distribution | 品牌/通用/精确匹配比例 |
| Link Velocity | 新链接增长速率 |

#### 分析框架

**1. 质量评估**
- 相关性：链接来自相关行业？
- 权威性：引用域名是否可信？
- 上下文：正文链接 vs 页脚/侧边栏？
- 锚文本：自然还是过度优化？

**2. 风险信号**

| 信号 | 处理 |
|------|------|
| 毒性链接 | 谨慎 disavow |
| 垃圾锚文本 | 自然多样化 |
| 链接农场 | 移除或 disavow |
| 突增 | 排查，可能触发惩罚 |

**3. 竞品对比**
- 对比竞品外链概况
- 找 link gap（链向竞品但不链你的站）
- 识别外链机会

**Disavow 文件**
- 仅在手动惩罚或大量毒性链接时使用
- 通过 Google Search Console 提交
- 谨慎使用，过度 disavow 会伤排名

### 模块六：性能审计（Core Web Vitals）

来源：web-performance-audit（Chrome DevTools MCP + Lighthouse 指标）

当用户说"性能审计""加载速度""Core Web Vitals"时激活此模块。

#### 前置要求

需要 chrome-devtools MCP server。如未配置，提示用户添加：

```json
"chrome-devtools": {
  "type": "local",
  "command": ["npx", "-y", "chrome-devtools-mcp@latest"]
}
```

#### 关键阈值（good / needs-improvement / poor）

| 指标 | Good | Needs Improvement | Poor |
|------|------|--------------------|------|
| TTFB | < 800ms | < 1.8s | > 1.8s |
| FCP | < 1.8s | < 3s | > 3s |
| LCP | < 2.5s | < 4s | > 4s |
| INP | < 200ms | < 500ms | > 500ms |
| TBT | < 200ms | < 600ms | > 600ms |
| CLS | < 0.1 | < 0.25 | > 0.25 |
| Speed Index | < 3.4s | < 5.8s | > 5.8s |

#### 审计流程

1. **Phase 1**: 性能追踪（navigate + record）
2. **Phase 2**: Core Web Vitals 分析（含 CLS 元凶）
3. **Phase 3**: 网络分析（渲染阻塞、缓存、大资源）
4. **Phase 4**: 可访问性快照（ARIA、对比度、焦点）
5. **Phase 5**: 代码库分析（仅自有站点）

#### 网络分析重点

- 渲染阻塞资源（JS/CSS 无 async/defer）
- 网络依赖链（资源串行加载）
- 缺少 preload（字体、首图、关键脚本）
- 缓存问题（缺少 Cache-Control/ETag）
- 大体积载荷（未压缩 JS/CSS）

---

## 调研报告数据融合（模块七）

> 当已有 `foreign-trade-industry-researcher` 生成的行业调研报告时，
> 自动提取关键数据并融入 SEO 检测，无需人工搬运。

### 触发条件

满足以下任一条件时自动激活：

| 条件 | 示例 |
|------|------|
| 用户说"基于 XX 调研报告做 SEO 方案" | "基于东南亚电缆调研做 SEO 方案" |
| 用户提供调研报告文件夹路径 | `D:\外贸市场调研库长期更新\01-行业调研\东南亚电力电缆行业-Industry-Landscape` |
| 用户提供产品+市场，且 Obsidian Vault 中存在对应报告 | 产品：电力电缆，市场：东南亚 |
| 有 Firecrawl MCP 可用 | 自动抓取目标市场行业报告做初步分析 |

### 数据映射

| 调研报告章节 | 提取字段 | 注入模块 | 用途 |
|--------------|----------|---------|------|
| `07-关键词与买家搜索习惯` | 本地语言搜索词、B2B 搜索词 | 模块四（关键词研究） | 种子词 + 长尾词 |
| `04-品牌与竞品数据库` | 品牌名、官网 URL、产品线 | 模块五（外链分析） | 竞品 SEO 差距分析 |
| `03-应用场景与用户痛点` | 痛点原文、本地语言反馈 | 模块二（B2B 专有） | 落地页 H1/H2 选题 |
| `10-认证关税合规` | 强制认证、认证机构 | 模块二（B2B 专有） | 信任信号、认证页面 |

### 提取工作流

```
Step 0: 检测数据源
  ├── 用户提供了调研报告路径 → 直接读取
  ├── 用户提供产品+市场 → 在 Obsidian Vault 搜索匹配文件夹
  └── 有 Firecrawl MCP → 可抓取行业报告做补充分析

Step 1: 并行读取关键文件
  07-关键词与买家搜索习惯.md / 04-品牌与竞品数据库.md
  03-应用场景与用户痛点.md / 10-认证关税合规.md

Step 2: 结构化提取（提取规则见 scripts/extract_research.py）
  → research_keywords / research_competitors
  → research_painpoints / research_certifications

Step 3: 注入后续检测步骤
  keywords → 关键词矩阵含本地语言词
  competitors → 竞品外链对比列表
  painpoints → 落地页内容建议
  certifications → 信任信号检查清单
```

---

## 全维度检测工作流（10 步）

### Step 1: 确认范围
告知用户检测范围，确认 URL 和目标模块。

### Step 2: 推断主关键词
获取 HTML，从 H1/Title/首段推断目标关键词。

### Step 3: 跑技术检测脚本
```bash
python scripts/check-site.py https://target-url.com
python scripts/check-page.py https://target-url.com --keyword "inferred_keyword"
python scripts/check-schema.py https://target-url.com
python scripts/check-social.py https://target-url.com
```

### Step 4: E-E-A-T 信任页检测
检查 About/Contact/Privacy/Terms 四页。

### Step 5: i18n / hreflang 检测
检查互反性、语言代码、x-default。

### Step 6: B2B 专有检测
LLM 分析：产品页结构、术语、CTA、证书、工厂展示、案例、多语言、移动端。

### Step 7: 竞品关键词 + 快赢词（可选）
推测排名 4-20 位的快赢词，建议内容方向。

### Step 8: Google 最佳实践对照
每条发现标注 Google 官方指南来源。

### Step 9: 渲染报告
填充 assets/report-template.html，生成 `reports/<hostname>-detect.html`。

### Step 10: 输出
```
检测完成 → reports/<domain>-detect.html
```

---

## 单模块工作流

| 用户意图 | 激活模块 | 数据融合 |
|----------|---------|----------|
| 关键词研究/挖词/内容选题 | 模块四（8 阶段） | 提取调研报告本地语言词做种子词 |
| 外链分析/反向链接 | 模块五 | 竞品 URL 自动加入对比列表 |
| 性能审计/加载慢 | 模块六 | 不涉及调研数据 |
| SEO诊断/检测（默认） | 全模块 | 全部融合 |

---

## 报告格式规范

### 每条发现必须包含：

```
[红/黄/绿] 问题标题

证据：[实测数据]
影响：[对排名/流量/转化的具体影响]
Google 依据：[官方文档链接]
修复方案：[1-3 步可执行操作]
优先级：P0/P1/P2
```

### 优先级排序

| 级别 | 标准 | 示例 |
|------|------|------|
| P0 立即 | 影响大 + 工作量小 | 缺 Title、404、HTTPS 未跳转 |
| P1 本周 | 影响中 + 工作量中 | Meta 优化、Schema 缺失 |
| P2 本月 | 影响小 + 工作量大 | 内容升级、多语言配置 |

---

## B2B 竞争力评分（满分 100）

| 维度 | 权重 | 得分依据 |
|------|------|----------|
| 产品信息完整度 | 20% | 规格表/MOQ/材质/应用场景 |
| 信任信号 | 20% | E-E-A-T 页面 + 证书 + 案例 + 调研认证数据 |
| 询盘转化设计 | 15% | CTA 清晰度/表单/联系方式 |
| 技术 SEO | 20% | 脚本检测结果综合评分 |
| 关键词覆盖 | 10% | 目标关键词分布 + 搜索意图匹配 + 本地语言词覆盖 |
| 外链健康度 | 10% | 外链质量/多样性/增长趋势 + 竞品差距 |
| 性能表现 | 5% | Core Web Vitals 综合评分 |
| 行业调研融合（附加） | +10 分 | 是否使用调研报告指导 SEO 策略 |

---

## 参考资料索引

### Google 官方文档（google-seo-expert/references/）
- Title/Meta → `01-fundamentals/seo-starter-guide.md`
- Crawling → `01-fundamentals/overview-google-crawlers.md`
- Schema → `04-structured-data/intro-structured-data.md`
- Content → `01-fundamentals/creating-helpful-content.md`
- Sitemap → `02-crawling-indexing/sitemaps-overview.md`

### 关键词研究（references/keyword-research/）
- `instructions-detail.md` — 8 阶段完整模板、扩展模式、意图表
- `keyword-intent-taxonomy.md` — 意图信号与内容映射
- `topic-cluster-templates.md` — 主题集群模式
- `keyword-prioritization-framework.md` — 评分与优先级规则
- `example-report.md` — 完整示例报告

### 外链分析
- 质量评估框架、风险信号表、Disavow 指南

### 性能审计
- Core Web Vitals 阈值、网络分析检查清单、可访问性标准

---

## 依赖

```bash
pip install requests  # 已预装
```

性能审计模块额外需要：chrome-devtools MCP server（可选，未配置时跳过）。

---

## License

原始 audit 脚本：MIT License (JeffLi1993/seo-audit-skill)
keyword-research：Apache-2.0 (aaron-he-zhu)
web-performance-audit：Cloudflare Skills
其余：自研