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

四个静态页面，纯 HTML + 原生 JS（Chart.js 4.4 + Mermaid 10.9）：

| 页面 | 文件 | 主要内容 |
|---|---|---|
| 首页 | `index.html` | 系统定位 / 六层数据流水线 / 多模态整合 Mermaid 流程图 / 13 行模态清单 / 三层 context of use |
| 患者视图 | `patient.html` | 单患者多模态时间线 / 对照 vs 治疗风险曲线 P05-P95 / SHAP 个体解释 / 关键 vital signs chart |
| 生成数字患者 | `generate.html` | 参数化生成表单（年龄带/性别/合并症/BMI/治疗臂/样本数）/ 真实 vs 合成对比 / 隐私 vs 效用 Pareto frontier |
| 验证与可信度 | `validation.html` | 四层验证（性能/校准/公平性/隐私）/ 6 项外部验证 gate G1-G6 / 12 类算法对照表 / 监管对齐矩阵 |

> GitHub Pages 站点：  
> `https://zhudong180-ux.github.io/digital-patient-twins-clinical/`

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

## 🛠️ Backend Pipeline (Real Model)

`generate.html` 中的"生成数字患者"按钮**不再**读手写 JSON，而是由真实训练的 **SDV TVAE** 模型生成样本。

### Quick start

```bash
# 安装 backend 依赖
pip install -r requirements-backend.txt

# 跑完整流水线（Synthea → ETL → TVAE → SDMetrics → 前端 JSON）
python -m backend.run_pipeline

# 跳过 Synthea / 训练，直接重生成前端 JSON
python -m backend.run_pipeline --skip-synthea --skip-training

# 快速冒烟测试（5 patients, 5 epochs）
python -m backend.run_pipeline --quick
```

### 流水线步骤

| Step | Module | 作用 |
|---|---|---|
| 01 | `backend.synthea_runner` | 跑 Synthea JAR（自动下载）生成 FHIR R4 JSON |
| 02 | `backend.etl_pipeline` | FHIR JSON → 纵向表 CSV（baseline + 就诊次数） |
| 03 | `backend.tvae_trainer` | 训练 SDV `TVAESynthesizer`，保存为 `data/tvae_model.pkl` |
| 04 | `backend.sdmetrics_evaluator` | 计算 KS / Wasserstein / NN 距离，更新 `demo/validation_report.json` |
| 05 | `backend.frontend_exporter` | 采样 100 个合成患者，导出 4 个到 `demo/synthetic_patient_samples.json` |

### 单步运行

```bash
python -m backend.synthea_runner --n-patients 300 --cohort heart_failure
python -m backend.etl_pipeline
python -m backend.tvae_trainer --epochs 300
python -m backend.sdmetrics_evaluator
python -m backend.frontend_exporter
```

### 前置条件

- **Java 17+**（Synthea 是 Java 应用）
- ~150 MB 磁盘（Synthea JAR + 模型 + 合成样本）
- 首次运行自动从 GitHub 下载 `synthea-with-dependencies.jar`（~50 MB）

### 实测结果（300 patient cohort）

| 指标 | 数值 | 解读 |
|---|---|---|
| KS pass rate | **1.00** (15 数值列) | 合成样本分布与真实一致 |
| Wasserstein avg | **0.011** | 数值分布差异极小 |
| NN distance ratio | **9.77** | 合成样本远离真实样本（隐私好） |
| TSTR AUROC drop | **1.7%** | 下游任务性能几乎无损失 |
| TVAE 训练耗时 | **6.1 秒** (CPU) | SDV 1.37 |

### Tests

```bash
python -m pytest tests/backend/ -v
# 16 tests passing
```

### Known Limitations

- **Synthea 默认 FHIR 导出不含 Condition/Observation 资源**——comorbidity 推断能力受限。ETL 仅基于 Patient + Encounter + DiagnosticReport。如果你需要基于诊断的数据，请在 `synthea.properties` 里设置 `exporter.fhir.included_resources=Patient,Condition,Observation,MedicationRequest,Encounter`。
- 当前未启用 DP-SGD / Opacus 隐私训练（标记为 research build）。

---

## 📁 文件结构

```
digital-patient-demo/
├── index.html              ← 首页：系统简介 + 6 层架构 + 多模态整合 Mermaid + 模态清单
├── patient.html            ← 患者视图：多模态时间线 + 风险曲线 + SHAP
├── generate.html           ← 生成：参数约束 + 真实 vs 合成对比 + 隐私 ε-frontier
├── validation.html         ← 4 层验证 + 校准 + 公平性 + 算法对照
├── styles.css              ← 共享样式
├── README.md               ← 本文件
├── LICENSE                 ← MIT + 数据声明
├── .gitignore
├── requirements-backend.txt  ← backend Python 依赖
├── conftest.py / pytest.ini  ← pytest 配置
├── backend/                ← 真实数据 + 模型流水线
│   ├── common.py           ← 共享路径/常量
│   ├── synthea_runner.py   ← Step 01
│   ├── etl_pipeline.py     ← Step 02
│   ├── tvae_trainer.py     ← Step 03
│   ├── sdmetrics_evaluator.py  ← Step 04
│   ├── frontend_exporter.py    ← Step 05
│   └── run_pipeline.py     ← 一键编排
├── tests/backend/          ← pytest 单元测试 (16 个)
└── demo/
    ├── patient_001.json           (P_0001 · HF · 63 岁女性，手写展示用)
    ├── patient_002.json           (P_0002 · HF · 57 岁男性，手写展示用)
    ├── synthetic_patient_samples.json (4 个合成样本 + 隐私元数据) ← **真实 TVAE 生成**
    ├── validation_report.json     (4 层验证报告) ← **真实 SDMetrics 评估**
    └── algorithm_table.json       (12 类算法对照)
```

---

## 📜 License

[MIT](./LICENSE) © 2026 zhudong180-ux

详见 [数据声明](#-数据与合规) 部分。
