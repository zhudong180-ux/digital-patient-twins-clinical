# 🧬 DigitalTwin-ClinTrial · 数字患者生成系统（静态网页演示）

> 面向**临床试验**的患者数字孪生 / 数字患者生成系统 **静态网页原型**。
> 双击 `index.html` 即可在浏览器打开，无需后端。
> 数据为合成（synthea 风格），仅用于学术沟通与面试演示。

[![Static Site](https://img.shields.io/badge/static_site-HTML%2FCSS%2FJS-6366f1)](#)
[![License: MIT](https://img.shields.io/badge/license-MIT-10b981)](#license)
[![Demo](https://img.shields.io/badge/demo-4_pages-06b6d4)](#pages)
[![Privacy](https://img.shields.io/badge/privacy-DP--SGD%20%7C%20MIA-ef4444)](#privacy)

---

## 📑 目录

- [🎯 系统定位](#-系统定位)
- [🖼️ 页面预览](#-页面预览)
- [🚀 本地运行](#-本地运行)
- [🧠 核心架构](#-核心架构)
- [🛠️ 技术栈](#-技术栈)
- [📅 12 周 MVP 路线](#-12-周-mvp-路线)
- [🎤 5 分钟面试演示脚本](#-5-分钟面试演示脚本)
- [❓ 面试常见追问 · 推荐回答](#-面试常见追问--推荐回答)
- [🔐 数据与合规](#-数据与合规)
- [📁 文件结构](#-文件结构)
- [📜 License](#-license)

---

## 🎯 系统定位

- ✅ **研究级**数字患者生成与展示系统：可做回顾性患者建模、轨迹预测、协变量增强、试验设计模拟
- ⚠️ **不宣称**可直接替代随机对照试验（RCT）作为注册性证据
- ⚠️ **不宣称**在未外部验证前可用于真实临床自动决策
- 立场对齐：**FDA AI/ML SaMD**、**ICH E6(R3)**、**EMA AI Reflection Paper**、**TRIPOD+AI**

> 一句话口播：
> "**能做，但不做万能虚拟人。** 我的实现是研究级、场景受限、可验证的数字患者生成系统。"

---

## 🖼️ 页面预览

> 截图位（push 完后建议补真实截图）

| 首页 (`index.html`) | 患者视图 (`patient.html`) |
|---|---|
| ![首页](docs/img/index.png) | ![患者](docs/img/patient.png) |

| 生成数字患者 (`generate.html`) | 验证与可信度 (`validation.html`) |
|---|---|
| ![生成](docs/img/generate.png) | ![验证](docs/img/validation.png) |

> 如果项目上线了 GitHub Pages，访问：  
> `https://zhudong180-ux.github.io/digital-patient-demo/`

---

## 🚀 本地运行

### 方式 A · 最简（直接双击）

```bash
# Windows
start index.html
# macOS
open index.html
```

> ⚠️ 部分浏览器在 `file://` 协议下会拦截 `fetch('./demo/*.json')`，推荐用方式 B

### 方式 B · 本地静态服务器（推荐）

```bash
# Python 3
python -m http.server 8000
# 或 Node.js
npx serve .
```

打开 http://localhost:8000/

---

## 🧠 核心架构

**六层数据流水线** + **双模型引擎**：

```
源数据 → 互操作/标准化 → 分析层 → 模型链路 → 试验输出 → 演示前端
                                          ↘
                              预测链路    生成链路    因果链路
                          (XGBoost/TFT) (TVAE/CTGAN) (DoWhy)
```

完整的多模态整合流程用 Mermaid 嵌入在 `index.html` 中，可点击图表节点查看。

---

## 🛠️ 技术栈

| 层 | 技术 |
|----|------|
| 前端 | 纯 HTML5 + CSS3 + 原生 ES6（无构建工具） |
| 图表 | [Chart.js 4.4](https://www.chartjs.org/) |
| 流程图 | [Mermaid 10.9](https://mermaid.js.org/) |
| 数据 | JSON（每页独立 fetch） |
| 后端契约 | `/api/patients`、`/api/predict`、`/api/generate` 等（接口已固化但留 mock） |

**生产版本技术栈**（README 兼顾面试）：
- 数据：FHIR R4/R5、OMOP CDM、DICOMweb、CDISC SDTM/ADaM
- 模型：PyTorch Forecasting (TFT)、SDV (TVAE/CTGAN)、DoWhy + EconML、MONAI
- 评估：SDMetrics、Aequitas、Opacus (DP-SGD)、SHAP
- 服务：FastAPI + Postgres + MinIO + MLflow
- 部署：Docker Compose → K8s（后期）

---

## 📅 12 周 MVP 路线

> 详细时间轴嵌入在 `validation.html` 末尾

1. **W1** — 定义 context of use + 数据字典
2. **W2** — 脱敏 + 标准化原型（FHIR → OMOP）
3. **W3** — Patient-Visit longitudinal 表
4. **W4** — 预测基线（XGBoost / Cox / RSF）
5. **W5** — 时序模型（LSTM / DeepAR / TFT）
6. **W6** — 多模态融合（影像/可穿戴 + 中期融合）
7. **W7** — 数字患者生成器（CTGAN / TVAE / TimeGAN）
8. **W8** — 不规则时序 + 缺失值（CSDI / PyPOTS）
9. **W9** — 反事实 + 不确定性（DoWhy + EconML）
10. **W10** — 可解释 + 公平性（SHAP / Aequitas）
11. **W11** — 隐私 DP + MIA（Opacus）
12. **W12** — 静态网页 + FastAPI 演示 👈 **当前 demo**

> 路径原则：**先可验证，再升级** —— W4 已能讲一个能跑的 baseline，二期升级（Diffusion、联邦、机制模型）不进入 MVP 主线。

---

## 🎤 5 分钟面试演示脚本

1. **首页** (1 min) — 系统定位 + 6 层架构 + 数据模态清单 + context of use 边界
2. **患者视图** (1.5 min) — 选 P_0001：多模态时间线 + 风险曲线（带反事实 P05/P95）+ SHAP 个体解释 + Provenance
3. **生成数字患者** (1.5 min) — 调整参数 → 真实 vs 合成对比 + 隐私 vs 效用 frontier
4. **验证与可信度** (1 min) — 四层验证 + 校准 + 子群公平性 + 算法路线 + 监管对齐 + 12 周时间轴

---

## ❓ 面试常见追问 · 推荐回答

| 追问 | 推荐要点 |
|------|----------|
| **为什么这套系统能叫数字孪生？** | 患者级 + 纵向更新 + 多模态 + 反事实 + 不确定性 + 可追溯 |
| **能否替代 RCT？** | 不能直接这么说，但可支持协变量增强与试验设计（FDA/EMA 已有路径） |
| **为什么不用一个大一统多模态 Transformer？** | 临床数据量小、缺失非随机、站点偏移严重；先做可验证基线再升级 |
| **多模态怎么整合？** | 标准化 → 主索引 → 时间对齐 → 模态编码 → 中期融合 → 任务头 |
| **怎么证明不是胡编？** | fidelity / utility / privacy / fairness / external validation 一齐做 |
| **伦理合规？** | data minimization + 审计 + 外部验证 + 公平性 + 隐私攻击评估 |

---

## 🔐 数据与合规

- 所有 `demo/*.json` 都是**合成数据**（synthea 风格），不包含真实 PHI
- 生产部署前必须替换为真实经过去标识化的临床数据
- 默认隐私路径：去标识（expert determination）+ DP-SGD（Opacus, ε=6.8, δ=1e-5）+ Membership Inference 审计
- 监管对齐文件：FDA AI/ML SaMD、ICH E6(R3)、EMA AI Reflection、TRIPOD+AI

---

## 📁 文件结构

```
digital-patient-demo/
├── index.html              ← 首页：系统简介 + 6 层架构 + 多模态整合 Mermaid + 模态清单
├── patient.html            ← 患者视图：多模态时间线 + 风险曲线 + SHAP
├── generate.html           ← 生成：参数约束 + 真实 vs 合成对比 + 隐私 ε-frontier
├── validation.html         ← 4 层验证 + 校准 + 公平性 + 算法对照 + 12 周成熟度时间轴
├── styles.css              ← 共享样式
├── README.md               ← 本文件
├── LICENSE                 ← MIT + 数据声明
├── .gitignore
└── demo/
    ├── patient_001.json           (P_0001 · HF · 63 岁女性)
    ├── patient_002.json           (P_0002 · HF · 57 岁男性)
    ├── synthetic_patient_samples.json (4 个合成样本 + 隐私元数据)
    ├── validation_report.json     (4 层验证报告)
    └── algorithm_table.json       (12 类算法对照)
```

---

## 📜 License

[MIT](./LICENSE) © 2026 zhudong180-ux

详见 [数据声明](#-数据与合规) 部分。
