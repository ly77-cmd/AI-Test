# 测试管理平台 Spec

## Why
目前缺乏一个集成的测试文档管理平台，用户需要手动编写测试用例、测试计划等文档，且无法通过上传现有文档自动生成测试相关产出物，效率低下且容易出错。本系统旨在提供专业的测试文档管理能力，结合RAG技术实现智能文档生成。

## What Changes
- 创建一个Web端的测试管理平台
- 实现基于自定义模板的表格化测试用例编辑功能
- 实现基于RAG技术的智能文档生成（使用ChromaDB作为向量数据库）
- 提供符合专业测试人员使用习惯的友好界面
- 支持多格式文档导出
- 全面的单元测试覆盖

## Impact
- Affected specs: 全新系统，无依赖
- Affected code: 前端界面、后端API、MySQL数据库、RAG集成模块、ChromaDB向量库、单元测试套件

## ADDED Requirements
### Requirement: 自定义模板的表格式测试用例管理系统
系统 SHALL 提供高度灵活的测试用例管理能力：

#### 核心特性
- **自定义模板**：用户可创建和管理测试用例模板，定义列名、字段类型、是否必填等
- **表格式编辑器**：类似Excel的网格编辑体验，用户在指定列填写内容
- **内置常用模板**：提供标准测试用例模板（用例ID、名称、前置条件、测试步骤、预期结果、优先级、状态等）
- **模板字段类型支持**：文本、多行文本、下拉选择、日期、数字、富文本等
- **数据验证**：根据模板定义的字段规则实时验证输入

#### Scenario: 创建自定义测试用例模板
- **WHEN** 用户进入"模板管理"页面并点击"新建模板"
- **THEN** 系统显示模板设计器，允许用户添加/删除/排序列
- **AND** 每列可配置：列名、字段类型、是否必填、默认值、宽度、提示文字
- **AND** 用户保存后，该模板可在创建测试用例时选择使用

#### Scenario: 使用表格式编辑器编写测试用例
- **WHEN** 用户选择某个模板创建或编辑测试用例集
- **THEN** 系统展示表格编辑界面，列表头为模板定义的各列
- **AND** 每行代表一条测试用例，单元格可直接点击编辑
- **AND** 支持键盘导航（Tab/Enter切换单元格，方向键移动）
- **AND** 支持右键菜单：插入行、删除行、复制行、粘贴
- **AND** 支持批量填充、查找替换功能
- **AND** 实时保存，防止数据丢失

#### Scenario: 管理测试用例数据
- **WHEN** 用户在测试用例列表页
- **THEN** 可按项目、模块、标签、创建时间、状态等多维度筛选
- **AND** 支持全文搜索测试用例内容
- **AND** 可批量选择用例进行操作：修改状态、分配给成员、删除、导出
- **AND** 支持用例之间的关联和依赖关系标记

### Requirement: 测试计划与报告管理
系统 SHALL 提供完整的测试计划和报告管理功能：

#### 测试计划
- 支持创建测试计划，关联测试用例集
- 包含计划信息：测试范围、目标、策略、时间安排、资源分配、风险评估
- 支持计划的审批流程（可选）
- 计划执行进度跟踪

#### 测试报告
- 基于执行结果自动生成测试报告
- 报告包含：执行概况、通过率统计、缺陷分析、趋势图表
- 支持手动补充报告内容和结论

### Requirement: 基于RAG的智能文档生成系统
系统 SHALL 使用RAG（检索增强生成）技术实现智能文档生成：

#### 技术架构
- **向量数据库**：ChromaDB
- **文档解析**：支持PDF、Word、Excel、TXT、Markdown等格式
- **嵌入模型**：将文档内容向量化存储到ChromaDB
- **LLM服务**：OpenAI API或其他兼容API
- **RAG流程**：上传文档→解析分块→向量化存储→检索相关上下文→LLM生成结构化输出

#### Scenario: 上传文档到知识库
- **WHEN** 用户在"AI工具"页面上传需求文档、设计文档或PRD
- **THEN** 系统自动解析文档内容并进行智能分块
- **AND** 将文本块转换为向量 embeddings 存入 ChromaDB
- **AND** 显示解析进度和结果摘要（文档页数/段落数、提取的关键信息）

#### Scenario: 使用RAG生成测试用例
- **WHEN** 用户选择知识库中的文档，并指定要生成的文档类型（如"测试用例"）
- **THEN** 系统从ChromaDB检索与测试相关的文档片段作为上下文
- **AND** 构建包含上下文的Prompt发送给LLM
- **AND** LLM生成结构化的测试用例数据（JSON格式）
- **AND** 系统将结果显示在预览区，用户可逐条审核、修改
- **AND** 用户确认后可导入到测试用例库（匹配用户选择的模板格式）

#### Scenario: 生成测试计划或报告
- **WHEN** 用户选择文档并请求生成测试计划/报告
- **THEN** RAG系统检索项目的目标、范围、约束等信息
- **AND** LLM生成包含完整章节的测试计划/报告
- **AND** 输出支持直接导入或下载为文件

### Requirement: 多格式文档导出
系统 SHALL 支持将测试文档导出为多种格式：

#### 支持的导出格式
- **PDF**：排版美观，适合打印和正式交付
- **Word (.docx)**：可继续编辑，适合团队协作
- **Excel (.xlsx)**：表格数据适合进一步处理和分析
- **HTML**：可在浏览器中查看
- **CSV**：纯数据格式，便于系统集成

#### 导出选项
- 选择导出的文档范围（全部/筛选结果/选中项）
- 自定义导出模板和样式
- 是否包含封面、目录、页眉页脚
- 是否包含执行结果和统计数据

### Requirement: 专业级用户界面设计
系统 SHALL 提供符合专业测试人员工作习惯的高质量UI：

#### 设计原则
- **效率优先**：减少操作步骤，支持快捷键和批量操作
- **信息清晰**：重要信息突出显示，层次分明
- **一致性**：统一的交互模式和视觉语言
- **容错性**：友好的错误提示，支持撤销操作

#### 界面组件规范
- **侧边栏导航**：清晰的层级结构，支持收藏常用功能
- **数据表格**：固定表头、列宽可调、排序筛选、行内编辑
- **表单设计**：合理的分组布局、即时验证、智能默认值
- **对话框/弹窗**：明确的操作引导，支持ESC关闭
- **空状态提示**：友好的引导文案和操作建议
- **加载状态**：骨架屏或进度指示，避免白屏等待
- **响应式布局**：适配桌面端(1920px+)和平板设备(768px+)

#### 交互体验细节
- 表格编辑器支持撤销/重做 (Ctrl+Z / Ctrl+Y)
- 自动保存草稿并提示用户
- 操作前二次确认（删除、批量修改等危险操作）
- 全局搜索框支持快捷键唤起 (Ctrl+K)
- 支持深色模式（可选）

### Requirement: 单元测试覆盖
系统 SHALL 对所有核心业务逻辑进行全面的单元测试：

#### 测试范围
- **前端组件测试**：关键UI组件的渲染和交互
- **后端API测试**：所有接口的请求/响应验证
- **业务逻辑测试**：文档处理、数据转换、验证规则
- **RAG集成测试**：文档解析、向量检索、生成质量
- **数据库操作测试**：CRUD操作、查询性能

#### 测试要求
- 核心代码覆盖率 ≥ 80%
- 关键路径必须有测试用例
- 测试应独立运行，不依赖外部服务（使用Mock）
- CI/CD流水线中自动运行测试

## MODIFIED Requirements
无（全新系统）

## REMOVED Requirements
无（全新系统）

## 技术选型

### 前端技术栈
- **框架**: Vue 3 (Composition API + `<script setup>`)
- **语言**: TypeScript
- **构建工具**: Vite
- **UI组件库**: Element Plus（完整生态，表格组件强大）
- **表格编辑器**: Handsontable for Vue / Luckysheet（支持类Excel体验）或基于Element Plus Table二次开发
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP客户端**: Axios
- **CSS方案**: UnoCSS / Tailwind CSS（可选）
- **测试框架**: Vitest + Vue Test Utils + @vue/test-utils

### 后端技术栈
- **运行时**: Python 3.10+
- **Web框架**: FastAPI（高性能、自动文档生成）
- **数据库**: MySQL 8.0+
- **ORM**: SQLAlchemy 2.0 + Alembic（数据库迁移）
- **认证**: JWT (python-jose) + OAuth2（FastAPI内置支持）
- **数据验证**: Pydantic v2（FastAPI原生集成）
- **文件处理**:
  - PDF: PyPDF2 / pdfplumber
  - Word: python-docx
  - Excel: openpyxl / pandas
  - TXT/Markdown: 内置库
- **AI/RAG集成**:
  - 向量数据库: ChromaDB
  - Embedding模型: 国产Embedding模型（如通义千问text-embedding-v1、智谱embedding-2等）
  - LLM: 国产大模型（通义千问Max/GLM-4/文心一言4.0/DeepSeek等，通过API调用）
  - RAG框架: LangChain（支持国产模型适配）或 LlamaIndex
  - API客户端: DashScope SDK（阿里云）/ zhipuai SDK（智谱）/ qianfan SDK（百度）
- **异步任务队列**: Celery + Redis（用于大文件解析和文档生成）
- **缓存**: Redis（会话缓存、热点数据缓存）
- **测试框架**: pytest + pytest-asyncio + httpx（异步测试）

### 项目目录结构示例
```
test-management-platform/
├── frontend/                    # 前端项目 (Vue 3 + Vite)
│   ├── src/
│   │   ├── components/          # 通用组件
│   │   │   ├── TableEditor/     # 表格编辑器组件（核心）
│   │   │   ├── TemplateDesigner/# 模板设计器组件
│   │   │   └── common/          # 通用UI组件
│   │   ├── views/               # 页面视图
│   │   │   ├── dashboard/       # 仪表盘
│   │   │   ├── testcase/        # 测试用例管理
│   │   │   ├── template/        # 模板管理
│   │   │   ├── plan/            # 测试计划
│   │   │   └── ai-tool/         # AI工具页面
│   │   ├── stores/              # Pinia状态管理
│   │   ├── api/                 # Axios API封装
│   │   ├── composables/         # 组合式函数
│   │   ├── router/              # 路由配置
│   │   ├── utils/               # 工具函数
│   │   ├── types/               # TypeScript类型定义
│   │   └── __tests__/           # 前端测试
│   ├── index.html
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
├── backend/                     # 后端项目 (Python FastAPI)
│   ├── app/
│   │   ├── main.py              # FastAPI应用入口
│   │   ├── config.py            # 配置管理
│   │   ├── database.py          # 数据库连接
│   │   ├── models/              # SQLAlchemy模型
│   │   │   ├── user.py
│   │   │   ├── template.py
│   │   │   ├── testcase.py
│   │   │   └── plan.py
│   │   ├── schemas/             # Pydantic schemas（请求/响应模型）
│   │   ├── api/                 # API路由
│   │   │   ├── auth.py          # 认证接口
│   │   │   ├── templates.py     # 模板管理接口
│   │   │   ├── testcases.py     # 测试用例接口
│   │   │   ├── plans.py         # 测试计划接口
│   │   │   └── ai/              # AI/RAG接口
│   │   │       ├── upload.py    # 文件上传与解析
│   │   │       ├── generate.py  # 文档生成
│   │   │       └── knowledge.py # 知识库管理
│   │   ├── services/            # 业务逻辑层
│   │   │   ├── template_service.py
│   │   │   ├── testcase_service.py
│   │   │   ├── export_service.py # 导出服务
│   │   │   └── rag_service.py   # RAG核心逻辑
│   │   ├── core/                # 核心模块
│   │   │   ├── auth.py          # 认证逻辑
│   │   │   ├── security.py      # 安全相关
│   │   │   └── exceptions.py    # 自定义异常
│   │   └── utils/               # 工具函数
│   │       ├── file_parser.py   # 文件解析器
│   │       └── exporter.py      # 导出器
│   ├── tests/                   # 后端测试
│   │   ├── test_api/
│   │   ├── test_services/
│   │   └── conftest.py          # pytest fixtures
│   ├── alembic/                 # 数据库迁移
│   ├── requirements.txt
│   └── pyproject.toml
├── vector-db/                   # ChromaDB数据目录
├── redis_data/                  # Redis持久化数据（可选）
├── .env.example                 # 环境变量示例
└── README.md
```
