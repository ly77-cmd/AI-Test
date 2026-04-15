# Tasks

## 阶段一：项目初始化与基础架构
- [x] Task 1: 初始化项目结构并搭建开发环境
  - [x] 1.1 创建前端项目（Vue 3 + TypeScript + Vite + Element Plus）
  - [x] 1.2 创建后端项目（Python 3.10+ + FastAPI）
  - [x] 1.3 配置 MySQL 数据库连接和基础表结构（SQLAlchemy 2.0 + Alembic迁移）
  - [x] 1.4 设置项目目录结构和代码规范（ESLint、Prettier、Black、isort等）
  - [x] 1.5 配置 ChromaDB 向量数据库连接
  - [x] 1.6 配置 Redis（用于Celery任务队列和缓存）
  - [x] 1.7 编写项目初始化的单元测试

- [x] Task 2: 实现用户认证与权限系统
  - [x] 2.1 设计用户模型（用户名、密码哈希、角色、创建时间等）- MySQL/SQLAlchemy
  - [x] 2.2 使用 FastAPI OAuth2 + python-jose 实现注册/登录API及JWT token生成
  - [x] 2.3 实现认证中间件（依赖注入）和角色权限控制装饰器
  - [x] 2.4 前端登录/注册页面（Vue 3 Composition API）及路由守卫（router beforeEach）
  - [x] 2.5 Pinia store管理用户状态（token存储、自动刷新）
  - [x] 2.6 编写认证模块的单元测试（pytest异步测试 + Vitest前端测试）

## 阶段二：核心界面框架搭建
- [x] Task 3: 构建应用主框架布局
  - [x] 3.1 实现侧边栏导航组件（Element Plus Menu，支持多级菜单、收藏功能）
  - [x] 3.2 实现顶部栏组件（ElDropdown用户信息、ElInput全局搜索Ctrl+K、ElBadge通知铃铛）
  - [x] 3.3 实现响应式主内容区布局（CSS Grid/Flexbox适配1920px+桌面和平板768px+）
  - [x] 3.4 配置Vue Router 4路由系统和页面切换动画（<Transition>）
  - [x] 3.5 实现深色模式切换功能（CSS变量 + useDark composable）
  - [x] 3.6 编写布局组件的单元测试（Vitest + Vue Test Utils）

- [x] Task 4: 开发仪表盘首页
  - [x] 4.1 设计仪表盘数据展示卡片（ElCard + ECharts/Vue-ECharts统计图表）
  - [x] 4.2 实现快捷操作入口（ElButton跳转到新建用例、新建计划、AI工具等）
  - [x] 4.3 添加最近活动时间线（ElTimeline组件）
  - [x] 4.4 使用Pinia store管理仪表盘数据状态
  - [x] 4.5 编写仪表盘页面的单元测试

## 阶段三：自定义模板系统
- [x] Task 5: 实现模板管理功能
  - [x] 5.1 设计模板数据模型（SQLAlchemy Model：模板ID、名称、列定义JSON、创建者、是否内置、创建时间）
  - [x] 5.2 开发模板设计器界面（Vue组件：可视化列配置，拖拽排序添加/删除/编辑列属性）
  - [x] 5.3 支持的列字段类型：文本(ElInput)、多行文本(ElInput type=textarea)、下拉选择(ElSelect)、日期(ElDatePicker)、数字(ElInputNumber)、富文本（可选TinyMCE/Quill）
  - [x] 5.4 每列可配置：列名、字段类型、是否必填、默认值、宽度、占位提示、验证规则
  - [x] 5.5 FastAPI实现模板CRUD API（Pydantic schemas验证请求体）
  - [x] 5.6 前端Axios封装API调用 + Element Plus表单页面
  - [x] 5.7 创建内置标准测试用例模板作为默认模板（数据库seeds）
  - [x] 5.8 编写模板管理模块的完整单元测试（pytest后端 + Vitest前端）

## 阶段四：表格式测试用例编辑器（核心功能）
- [x] Task 6: 开发表格编辑器核心组件
  - [x] 6.1 集成表格编辑库（Handsontable for Vue 或基于Element Plus TableV2二次开发）
  - [x] 6.2 实现根据模板动态生成列头和数据验证规则（composable函数 useTemplateColumns）
  - [x] 6.3 实现单元格内联编辑（点击即编辑，支持各字段类型对应的渲染器和编辑器组件）
  - [x] 6.4 实现键盘导航（Tab/Enter切换单元格，方向键移动，Esc取消编辑）- 自定义键盘事件处理
  - [x] 6.5 实现右键上下文菜单（ElContextMenu：插入行/删除行/复制行/粘贴行）
  - [x] 6.6 实现撤销/重做功能 (Ctrl+Z / Ctrl+Y) - 使用undo栈或库内置功能
  - [x] 6.7 实现实时自动保存机制（watch防抖 + Axios定时POST到FastAPI，每30秒或内容变更后）
  - [x] 6.8 实现批量填充和查找替换功能（ElDialog对话框）
  - [x] 6.9 编写表格编辑器组件的全面单元测试（Vitest mock所有交互场景）

- [x] Task 7: 实现测试用例数据管理
  - [x] 7.1 设计测试用例数据模型（SQLAlchemy：关联模板ID、数据行JSON、元数据JSON）
  - [x] 7.2 开发测试用例列表页面（Element Plus Table + 分页 + 多维度筛选：项目/模块/标签/状态/时间）
  - [x] 7.3 实现全文搜索功能（FastAPI后端MySQL FULLTEXT索引或LIKE查询）
  - [x] 7.4 实现批量操作（ElTable selection + 批量API调用：修改状态、分配成员、删除、导出选中项）
  - [x] 7.5 实现用例之间的关联和依赖关系标记（树形结构或图关系）
  - [x] 7.6 实现版本历史记录和回滚功能（快照版本表 + 差异对比）
  - [x] 7.7 Pinia store管理测试用例状态（列表缓存、分页、筛选条件）
  - [x] 7.8 编写测试用例CRUD和业务逻辑的完整单元测试（pytest + httpx异步测试FastAPI接口）

## 阶段五：测试计划与报告管理
- [x] Task 8: 实现测试计划管理功能
  - [x] 8.1 设计测试计划数据模型（SQLAlchemy：计划信息JSON + 关联用例多对多关系 + 执行状态枚举）
  - [x] 8.2 开发测试计划创建/编辑表单（Element Plus Form + 用例选择器ElTransfer或ElTable selection）
  - [x] 8.3 实现测试计划列表页和详情展示页（Vue Router嵌套路由）
  - [x] 8.4 实现计划审批流程（可选：状态机模式）
  - [x] 8.5 实现执行进度跟踪功能（ECharts进度环/条形图）
  - [x] 8.6 编写测试计划模块的单元测试

- [x] Task 9: 实现测试报告功能
  - [x] 9.1 基于执行结果自动聚合统计数据（FastAPI聚合查询 + SQLAlchemy func）
  - [x] 9.2 生成报告内容（执行概况、通过率、缺陷分析、趋势图表数据）
  - [x] 9.3 支持手动补充报告内容和结论（富文本编辑器）
  - [x] 9.4 开发报告查看和导出页面（Element Plus Descriptions + ECharts）
  - [x] 9.5 编写报告生成逻辑的单元测试

## 阶段六：多格式文档导出系统
- [x] Task 10: 实现文档导出服务
  - [x] 10.1 实现 PDF 导出功能（Python后端使用 reportlab 或 weasyprint 生成排版美观的PDF）
  - [x] 10.2 实现 Word (.docx) 导出功能（python-docx库生成可编辑文档）
  - [x] 10.3 实现 Excel (.xlsx) 导出功能（openpyxl保留表格结构和样式）
  - [x] 10.4 实现 HTML 和 CSV 格式导出（Jinja2模板渲染HTML / csv模块）
  - [x] 10.5 FastAPI实现导出API端点（StreamingResponse大文件下载，支持自定义选项：范围、样式、封面目录等）
  - [x] 10.6 前端实现导出对话框（ElDialog + ElSelect选择格式）和文件下载（Axios blob响应 + 创建<a>下载）
  - [x] 10.7 编写导出功能的单元测试（验证各种格式的输出内容正确性）

## 阶段七：RAG智能文档生成系统（国产大模型）
- [x] Task 11: 搭建RAG基础设施
  - [x] 11.1 配置并连接 ChromaDB 向量数据库（chromadb Python客户端）
  - [x] 11.2 接入国产 Embedding 模型（DashScope SDK通义千问text-embedding-v1 或 智谱embedding-2 API）
  - [x] 11.3 接入国产 LLM 服务（通义千问Max/GLM-4/文心一言4.0/DeepSeek，通过对应SDK调用）
  - [x] 11.4 集成 LangChain（langchain-community + langchain-core）或 LlamaIndex RAG框架
  - [x] 11.5 配置环境变量管理API密钥（python-dotenv + .env文件）
  - [x] 11.6 编写RAG基础设施的集成测试（Mock外部API调用）

- [x] Task 12: 实现文档上传与解析服务
  - [x] 12.1 FastAPI实现文件上传API（UploadFile + multipart/form-data，支持PDF/Word/Excel/TXT/Markdown）
  - [x] 12.2 实现 PDF 文档解析（PyPDF2/pdfplumber提取文本，保留段落结构）
  - [x] 12.3 实现 Word 文档解析（python-docx提取文本和标题层级）
  - [x] 12.4 实现 Excel 文档解析（openpyxl读取表格数据和sheet名）
  - [x] 12.5 实现智能分块策略（LangChain RecursiveCharacterTextSplitter按语义边界分块）
  - [x] 12.6 将分块后的文本通过Embedding模型向量化并存入ChromaDB Collection
  - [x] 12.7 前端实现拖拽上传组件（ElUpload drag属性）和进度显示（ElProgress或自定义进度条）
  - [x] 12.8 实现知识库管理页面（ElTable文档列表 + ElButton删除/重新解析 + Axios轮询任务状态）
  - [x] 12.9 Celery异步处理大文件解析任务（Redis作为broker）
  - [x] 12.10 编写文档解析模块的单元测试（unittest.mock Mock外部依赖）

- [x] Task 13: 实现AI文档生成功能（国产大模型）
  - [x] 13.1 设计 Prompt 模板（Jinja2模板用于生成测试用例/测试计划/测试报告等不同类型的Prompt）
  - [x] 13.2 实现检索增强生成流程FastAPI接口：
    用户选择文档和输出类型 → ChromaDB similarity_search检索相关片段 → 构建Prompt → 调用国产LLM API → 解析JSON结构化输出
  - [x] 13.3 实现生成结果预览和逐条审核界面（ElTable展示生成结果 + ElButton编辑/删除单条）
  - [x] 13.4 实现"一键导入"功能（将生成的用例JSON匹配到用户选择的模板格式并通过API写入MySQL）
  - [x] 13.5 实现生成历史记录查看和管理（SQLAlchemy历史表 + ElTable列表展示）
  - [x] 13.6 Celery异步任务队列处理大文档生成（不阻塞HTTP请求，前端轮询任务状态）
  - [x] 13.7 错误处理和重试机制（国产API限流/超时处理）
  - [x] 13.8 编写AI生成模块的单元测试（Mock国产LLM SDK响应，验证Prompt构建和结果解析逻辑）

## 阶段八：用户体验优化与测试完善
- [x] Task 14: 界面优化与交互细节打磨
  - [x] 14.1 优化加载状态（Vue Suspense + 骨架屏组件替代白屏）
  - [x] 14.2 完善错误提示和空状态引导（ElResult空状态组件 + ElMessage/ElNotification错误提示）
  - [x] 14.3 为危险操作添加二次确认对话框（ElMessageBox.confirm）
  - [x] 14.4 实现全局快捷键系统（Vueuse useMagicKeys 或自定义@vueuse/core组合式函数，Ctrl+K搜索、Ctrl+N新建用例等）
  - [x] 14.5 移动端/平板设备适配优化（CSS媒体查询 + Element Plus响应式断点）
  - [x] 14.6 性能优化（虚拟滚动大数据量表格使用Element Plus TableV2 virtual、Vue Router路由懒加载 import()、Pinia store缓存策略）

- [x] Task 15: 全面单元测试与质量保障
  - [x] 15.1 确保前端关键组件测试覆盖率 ≥ 80%（Vitest + @vue/test-utils + coverage工具）
  - [x] 15.2 确保后端API和服务层测试覆盖率 ≥ 80%（pytest --cov + coverage报告）
  - [x] 15.3 确保业务逻辑（模板解析、数据验证、文档转换）100%覆盖
  - [x] 15.4 配置CI自动运行测试脚本（GitHub Actions或GitLab CI：前端vitest run + 后端pytest）
  - [x] 15.5 修复测试中发现的所有问题
  - [x] 15.6 进行端到端的集成测试（可选：Playwright测试核心流程）

# Task Dependencies
- [Task 2] depends on [Task 1]
- [Task 3] depends on [Task 2]
- [Task 4] depends on [Task 3]
- [Task 5] depends on [Task 3]
- [Task 6] depends on [Task 5]
- [Task 7] depends on [Task 6]
- [Task 8] depends on [Task 3, Task 7]
- [Task 9] depends on [Task 8]
- [Task 10] depends on [Task 7, Task 9]
- [Task 11] depends on [Task 1]
- [Task 12] depends on [Task 11]
- [Task 13] depends on [Task 12, Task 5]
- [Task 14] depends on [Task 7, Task 10, Task 13]
- [Task 15] depends on [All Previous Tasks]
