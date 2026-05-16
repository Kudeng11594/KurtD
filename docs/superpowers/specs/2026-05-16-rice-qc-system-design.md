# 大米质量检测系统设计方案

## 概述

大米质量检测系统，支持**实验室批次检测**和**田间收购站快速检测**两种场景。操作员读取传感器数值后手工录入系统，系统自动计算检测指标、判定等级、生成报告。交付形式为 Web 应用，多用户并发访问。

## 技术栈

| 层 | 技术选型 |
|---|---|
| 后端框架 | Django |
| 数据库 | SQLite（开发）→ PostgreSQL（生产） |
| ORM | Django ORM |
| 数据校验 | Django Forms |
| 认证 | Django Auth（Session） |
| 前端模板 | Django Templates + Bootstrap 5 |
| 前端交互 | htmx（按需渐增） |
| 管理后台 | Django Admin |
| 容器化 | Docker Compose |

## 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                  Django 服务器端渲染                       │
│                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  Django      │  │  业务 App    │  │  计算引擎     │  │
│  │  Auth/Login  │  │  视图/表单   │  │  指标计算     │  │
│  └──────────────┘  └──────┬───────┘  │  等级判定     │  │
│                           │           └──────────────┘  │
│  ┌──────────────┐  ┌──────┴───────┐                     │
│  │  Django      │  │  Django ORM  │                     │
│  │  Admin       │  │  Models      │                     │
│  └──────────────┘  └──────┬───────┘                     │
│                           │                             │
│                    SQLite/PostgreSQL                     │
│                                                         │
│  ─────────────────────────────────────────────           │
│  模板层 (Django Templates + Bootstrap 5)                 │
│  ┌─────────┐ ┌──────────┐ ┌──────────────────┐         │
│  │ 登录页   │ │ 数据录入  │ │ 报告查询/导出    │         │
│  │          │ │ 表单页   │ │ 仪表盘/列表页    │         │
│  └─────────┘ └──────────┘ └──────────────────┘         │
└─────────────────────────────────────────────────────────┘
```

## 项目结构

```
QulityControlOfRice/
├── config/                    # Django 项目配置
│   ├── settings.py
│   ├── urls.py                # 根 URL 配置
│   └── wsgi.py
├── qc/                        # 核心业务 App
│   ├── models.py              # 数据模型
│   ├── views/                 # 视图函数（按模块拆分）
│   │   ├── batch_views.py
│   │   ├── sample_views.py
│   │   ├── report_views.py
│   │   └── admin_views.py
│   ├── forms.py               # Django 表单
│   ├── services/              # 业务逻辑/计算引擎
│   │   ├── calculator.py      # 指标计算
│   │   └── grading.py         # 等级判定
│   ├── templates/qc/          # 模板
│   │   ├── batch/
│   │   ├── sample/
│   │   ├── report/
│   │   └── base.html
│   └── urls.py                # App URL 配置
├── manage.py
├── static/                    # CSS/JS/图片
├── media/                     # 用户上传（CSV 等）
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── docs/
└── src/                       # 原有的独立 Python 模块
    ├── main.py
    └── __init__.py
```

## 核心数据模型

### 实体关系

```
Batch ──1:N──> Sample ──1:N──> Measurement ──N:1──> InspectionItem
Site ──1:N──> Sample                        Standard ──N:1──> InspectionItem
User ──1:N──> Sample ──1:1──> Report
```

### 实体定义

**Site（站点）**
- id, name, type (lab|station), location, created_at

**User（用户/质检员）**
- id, username, hashed_password, role (admin|operator), site_id, created_at

**Batch（检测批次）** — 实验室场景使用
- id, batch_no, rice_variety, origin, harvest_date, notes, created_by, created_at

**Sample（样本）** — 一次检测对应一个样本
- id, sample_no, batch_id (nullable), site_id, operator_id, rice_variety, origin, test_date, status (pending|completed), notes, created_at

**InspectionItem（检测项目模板）**
- id, code, name, unit, category (moisture|milling|impurity|broken|other), sort_order

**Measurement（检测读数）** — 核心数据
- id, sample_id, item_id, raw_value (Float), is_abnormal (Boolean), notes, created_at

**Standard（等级标准）**
- id, grade_name (A|B|C), item_id, min_value, max_value

**Report（检测报告）**
- id, sample_id, summary (JSON), grade, generated_at

## 数据接入管道

### 录入流程

```
田间收购站: 选择站点 → 新建样本 → 填写各指标读数 → 提交 → 即时生成报告
                                                           ↓
实验室：  创建批次(品种/产地) → 批量添加样本 → 逐样本录入 → 统一提交
```

### 后端处理管线

```
提交检测表单 (POST)
         │
         ▼
    校验阶段 ─── Django Forms: 字段类型/范围/必填校验
         │
         ▼
    计算引擎 ─── 原始值 → 标准指标换算
         │
         ▼
    等级判定 ─── 对比 Standard 表，判定各项是否达标
         │
         ▼
    存储 Measurement → 更新 Sample 状态 → 生成 Report
```

### 批量导入（未来扩展）
- CSV 导入：解析预设格式 CSV 文件，批量创建 Sample + Measurement
- 模板下载：前端提供模板 CSV 下载，填写后上传

## URL 设计

```
# 认证
/login/                           Django Auth 登录页
/logout/                          Django Auth 登出

# 仪表盘
/                                 仪表盘首页

# 站点管理（Django Admin）
/admin/sites/                     Django Admin 管理站点

# 田间快速检测
/detect/field/                    田间快速检测表单
/detect/field/<sample_id>/        田间检测结果页

# 实验室批次检测
/detect/lab/                      批次列表
/detect/lab/create/               新建批次
/detect/lab/<batch_id>/           批次详情（含样本列表）
/detect/lab/<batch_id>/sample/<sid>  逐样本录入页
/detect/lab/<batch_id>/report/    批次报告汇总

# 样本管理
/samples/                         样本列表（筛选/搜索）
/samples/<id>/                    样本详情（含报告）

# 报告
/reports/                         报告列表（筛选/搜索）
/reports/<id>/                    报告详情（含导出按钮）
/reports/<id>/export/             导出 PDF/Excel

## 前端页面结构

| URL | 页面 | 说明 | 渲染方式 |
|---|---|---|---|
| `/login/` | 登录页 | Django Auth | 标准模板 |
| `/` | 仪表盘 | 今日检测数、各站点概览 | 标准模板 |
| `/detect/field/` | 田间快速检测 | 单样本录入表单 | Django Form |
| `/detect/lab/` | 实验室检测 | 批次列表 | 标准模板 |
| `/detect/lab/create/` | 新建批次 | 填写品种、产地等 | Django Form |
| `/detect/lab/<batch_id>/` | 批次详情 | 样本列表 + 批次汇总 | 标准模板 |
| `/detect/lab/<batch_id>/sample/<sid>/` | 逐样本录入 | 单个样本全项录入表单 | Django Form |
| `/detect/lab/<batch_id>/report/` | 批次报告 | 该批次所有样本汇总 | 标准模板 |
| `/samples/` | 样本查询 | 历史样本筛选和搜索 | 标准模板 |
| `/samples/<id>/` | 样本详情 | 完整检测报告 | 标准模板 |
| `/reports/` | 报告查询 | 按条件搜索报告 | 标准模板 |
| `/reports/<id>/` | 报告详情 | 含导出按钮 | 标准模板 |
| `/admin/` | Django Admin | 站点、检测项目、等级标准 | Admin

## 录入交互设计

- 田间场景：一张表单完成单个样本的所有检测项目，按类别分组显示（水分类、碾米类、杂质类、碎米类）
- 实验室场景：先创建批次，批量添加样本编号，然后逐样本页填表（每个样本完整表单，点"下一个"切换）
- 提交后自动触发计算引擎，生成报告，页面跳转到报告详情

## 设计决策说明

1. **Django 全栈**：用户选定。数据录入 + 查询报表类型的应用最适合 Django——内置 Auth、Forms、Admin，无需管理独立前端项目。
2. **Django Forms 而非 API**：数据以表单提交为主，Django Forms 提供开箱即用的字段校验、错误回显、CSRF 保护。不需要 REST API 的灵活性。
3. **手工录入为主**：操作员读取仪器数值后录入，非仪器直连。系统重心在表单交互 + 计算 + 报表。
4. **SQLite 起步 → PostgreSQL**：开发阶段 SQLite 零配置启动；生产部署切换 PostgreSQL，Django ORM 透明切换。
5. **Bootstrap 5 + htmx**：Bootstrap 保证表单 UI 整洁；htmx 在需要局部刷新时（如添加样本行）渐进增强，无需前端构建工具链。
6. **Batch 可选**：田间场景直接创建 Sample，Batch 仅为实验室批量管理而存在。
7. **逐样本录入**：实验室场景按样本逐页录入，而非按项目纵向录入。
