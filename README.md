# GEO Mastery — 生成式引擎优化学习与接单变现项目

> **目标**：12 个月内通过 GEO（Generative Engine Optimization）技能全职转型，服务电商卖家客户，国内外双线接单。

---

## 项目背景

GEO（Generative Engine Optimization，生成式引擎优化）是针对 AI 搜索引擎（Perplexity、ChatGPT、Google AI Overview 等）优化内容可见性的新兴领域。随着用户从传统搜索引擎迁移到 AI 问答，掌握 GEO 已成为内容营销的核心竞争力。

**我的优势**：有 Python 编程基础，可自动化监测和分析，比普通从业者快 2-3 倍。

---

## 文件导航

```
geo-mastery/
├── README.md              ← 你在这里
├── index.html             ← 项目仪表板（进度 + 导航 + 任务清单）
├── 学习计划/
│   ├── 第一周学习计划.html   ← D1-D5 详细任务，含进度追踪，手机可用
│   ├── 第二周学习计划.html   ← 权威性 + Schema 标记 + 首次优化实战
│   └── 第三周学习计划.html   ← 客户获取 + 服务定价 + 投标实战 + 首单突破
├── 工具/
│   ├── geo_tracker.py       ← AI 搜索引用分析器（核心工具）
│   └── requirements.txt     ← Python 依赖（pip install -r requirements.txt）
└── 接单变现/
    ├── 市场调研模板.html      ← 猪八戒/小红书/Upwork 三平台竞品分析表
    └── Upwork资料模板.html    ← Profile + Proposal + 服务套餐英文模板
```

---

## 12 个月路线图

| 阶段 | 时间 | 里程碑 |
|------|------|--------|
| **阶段 1** | 第 1-4 周 | 完成第一周学习计划，跑通 geo_tracker，完成市场调研 |
| **阶段 2** | 第 5-8 周 | 成功交付第 1 个免费/低价单，积累案例 |
| **阶段 3** | 第 9-12 周 | 稳定接到付费单，Upwork JSS ≥ 90% |
| **阶段 4** | 第 4-6 个月 | 月收入 ¥5000+ / $500+，建立稳定客户池 |
| **阶段 5** | 第 7-9 个月 | 月收入 ¥15000+，开发标准化服务套餐 |
| **阶段 6** | 第 10-12 个月 | 全职转型，考虑工具产品化（SaaS 方向） |

**当前阶段**：阶段 1（第 3 周）

---

## 快速启动

### 运行 geo_tracker（AI 引用分析器）

```bash
# 1. 安装依赖
cd 工具
pip install -r requirements.txt

# 2. 设置 API Key（去 perplexity.ai → Settings → API 获取，有 $5 免费额度）
export PPLX_API_KEY="你的Key"   # Mac/Linux
set PPLX_API_KEY=你的Key        # Windows CMD

# 3. 运行（使用内置电商关键词）
python geo_tracker.py

# 4. 指定关键词
python geo_tracker.py -k "蓝牙耳机推荐" "机械键盘哪个好"
```

报告自动保存到 `geo_reports/` 目录（CSV + JSON 格式）。

---

## 变现目标

| 指标 | 目标 | 当前 |
|------|------|------|
| 国内接单（猪八戒/小红书） | 月 ¥3000+ | 0 |
| Upwork 接单 | 月 $300+ | 0 |
| 客户案例 | ≥ 3 个 | 0 |
| Upwork JSS | ≥ 90% | - |

---

## 下一步行动

- [ ] 申请 Perplexity API Key → 跑通 geo_tracker
- [ ] 注册 Upwork → 用 `接单变现/Upwork资料模板.html` 填写 Profile
- [ ] 在猪八戒搜索"GEO优化"/"AI SEO"，记录竞品定价
- [ ] 完成 `学习计划/第一周学习计划.html` 中 D1 的任务

---

## 参考资源

| 资源 | 链接 |
|------|------|
| Perplexity API 文档 | https://docs.perplexity.ai |
| GEO 奠基论文 | https://arxiv.org/abs/2311.09735 |
| Schema 标记工具 | https://schema.org |
| Search Engine Land | https://searchengineland.com |

---

*最后更新：2026-06-27 | 项目由 WorkBuddy 协助管理*
