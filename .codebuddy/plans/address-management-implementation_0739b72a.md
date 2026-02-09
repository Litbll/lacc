---
name: address-management-implementation
overview: 实现地址管理功能，包括后端API（获取、添加、编辑、删除地址）和前端页面改造，数据存储于数据库。
design:
  architecture:
    framework: react
    component: shadcn
  styleKeywords:
    - Material Design
    - Card Layout
    - Clean
    - Professional
    - Responsive
  fontSystem:
    fontFamily: PingFang SC
    heading:
      size: 20px
      weight: 600
    subheading:
      size: 16px
      weight: 500
    body:
      size: 14px
      weight: 400
  colorSystem:
    primary:
      - "#1890FF"
      - "#40A9FF"
      - "#096DD9"
    background:
      - "#F5F5F5"
      - "#FFFFFF"
    text:
      - "#262626"
      - "#595959"
      - "#8C8C8C"
    functional:
      - "#52C41A"
      - "#FF4D4F"
      - "#FAAD14"
todos:
  - id: explore-project
    content: 使用[subagent:code-explorer]探索现有项目结构和addresses表定义
    status: completed
  - id: backend-api
    content: 实现后端地址管理API（增删改查接口）
    status: completed
    dependencies:
      - explore-project
  - id: frontend-types
    content: 创建前端地址相关TypeScript类型定义
    status: completed
    dependencies:
      - explore-project
  - id: frontend-api-service
    content: 封装前端地址API调用服务
    status: completed
    dependencies:
      - frontend-types
  - id: address-list-page
    content: 开发地址列表页面（展示+删除功能）
    status: completed
    dependencies:
      - frontend-api-service
  - id: address-form-page
    content: 开发地址表单页面（新增+编辑）
    status: completed
    dependencies:
      - frontend-api-service
  - id: integration-test
    content: 联调前后端接口，完成功能测试
    status: completed
    dependencies:
      - address-list-page
      - address-form-page
---

## Product Overview

实现完整的地址管理功能模块，支持用户对收货地址进行全生命周期管理。后端提供完整的RESTful API接口，前端提供直观的地址列表展示和操作流程。

## Core Features

- 地址列表展示：以卡片或列表形式展示所有已保存地址
- 新增地址：点击按钮跳转独立页面填写并保存新地址
- 编辑地址：支持修改已有地址信息
- 删除地址：支持删除不再使用的地址
- 数据持久化：所有地址数据存储于数据库，支持真实数据读写

## Tech Stack Selection

- **Backend**: Python + FastAPI（沿用现有技术栈）
- **Frontend**: React + TypeScript + Tailwind CSS
- **Database**: 使用现有数据库（根据已有addresses表结构）

## System Architecture

### Architecture Pattern

采用前后端分离架构，后端提供RESTful API，前端通过HTTP请求与后端交互。

```mermaid
graph LR
    A[前端页面<br/>React] -->|HTTP请求| B[FastAPI<br/>后端API]
    B -->|SQLAlchemy ORM| C[数据库]
    C -->|返回数据| B
    B -->|JSON响应| A
```

### Module Division

- **Address API模块**: 提供地址CRUD接口（GET /addresses, POST /addresses, PUT /addresses/{id}, DELETE /addresses/{id}）
- **前端页面模块**: 地址列表页、新增/编辑地址页
- **数据模型模块**: 复用现有addresses表结构映射

### Data Flow

1. 前端页面加载时调用GET /addresses获取地址列表
2. 点击新增跳转新页面，填写后POST /addresses创建
3. 保存成功后返回列表页刷新数据
4. 编辑时PUT /addresses/{id}更新，删除时DELETE /addresses/{id}

## Implementation Details

### Core Directory Structure

基于现有FastAPI项目结构，新增/修改以下文件：

```
project-root/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── addresses.py      # 新增: 地址API路由
│   ├── models/
│   │   └── address.py            # 已有: addresses模型（复用）
│   └── schemas/
│       └── address.py            # 新增: Pydantic模型
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── AddressList.tsx   # 新增: 地址列表页
│   │   │   └── AddressForm.tsx   # 新增: 新增/编辑地址页
│   │   ├── services/
│   │   │   └── addressApi.ts     # 新增: API调用封装
│   │   └── types/
│   │       └── address.ts        # 新增: TypeScript类型定义
│   └── package.json
```

### Key Code Structures

**Address Pydantic Schema**:

```python
class AddressCreate(BaseModel):
    name: str
    phone: str
    province: str
    city: str
    district: str
    detail: str
    is_default: bool = False

class AddressResponse(AddressCreate):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True
```

**FastAPI Router**:

```python
@router.get("/addresses", response_model=List[AddressResponse])
async def get_addresses(db: Session = Depends(get_db)):
    return db.query(Address).all()

@router.post("/addresses", response_model=AddressResponse)
async def create_address(data: AddressCreate, db: Session = Depends(get_db)):
    # 创建地址逻辑
```

**Frontend API Service**:

```typescript
export const addressApi = {
  getList: () => api.get<Address[]>('/addresses'),
  create: (data: AddressCreate) => api.post('/addresses', data),
  update: (id: number, data: AddressCreate) => api.put(`/addresses/${id}`, data),
  delete: (id: number) => api.delete(`/addresses/${id}`)
};
```

### Technical Implementation Plan

**后端API实现**:

1. 复用现有addresses表模型，确认字段映射
2. 创建Pydantic schemas进行数据校验
3. 实现CRUD API接口，处理业务逻辑
4. 添加错误处理和响应标准化

**前端页面开发**:

1. 创建地址列表页，展示地址卡片
2. 创建地址表单页，支持新增和编辑
3. 封装API调用服务
4. 实现页面路由跳转和状态管理

### Integration Points

- 前后端通过RESTful API通信，数据格式JSON
- 数据库使用SQLAlchemy ORM进行数据操作
- 复用现有数据库连接配置和认证机制

## Technical Considerations

### Performance Optimization

- 地址列表数据量通常不大，暂不做分页处理
- 前端页面切换使用React Router，避免整页刷新
- 表单提交后及时刷新列表数据

### Security Measures

- 复用现有项目的认证机制（如有）
- API接口进行输入数据校验
- 数据库操作使用参数化查询防止SQL注入

### Scalability

- API设计遵循RESTful规范，便于后续扩展
- 前端组件化设计，支持功能复用

## Application Type

Web应用，面向桌面端设计，同时保证良好的响应式体验。

## Design Style

采用现代简约的Material Design风格，结合清晰的视觉层次和流畅的交互动画。使用卡片式布局展示地址信息，表单页面采用单列布局确保填写体验。整体色调清新专业，符合物流/冷链行业特性。

## Page Planning

共设计2个核心页面：

**页面1 - 地址列表页**：

- 顶部导航栏：页面标题"地址管理" + 返回按钮
- 地址列表区块：以卡片形式展示地址，每张卡片显示收件人、电话、完整地址，支持编辑和删除操作
- 底部悬浮按钮：新增地址按钮（圆形+图标），固定在右下角
- 空状态：无地址时显示提示信息和引导添加按钮

**页面2 - 地址表单页**：

- 顶部导航栏：页面标题（新增/编辑地址）+ 返回按钮 + 保存按钮
- 表单区块：包含收件人姓名、手机号码、省市区选择、详细地址、设为默认地址开关
- 表单验证：实时验证输入，错误提示清晰可见

## Block Design Details

**地址列表页**：

1. **顶部导航栏**：白色背景，左侧返回箭头，中间"地址管理"标题，简洁大气
2. **地址卡片列表**：卡片白色背景带轻微阴影，圆角8px，显示收件人姓名（加粗）和电话、地址信息，右侧编辑/删除图标按钮
3. **默认地址标识**：默认地址显示蓝色"默认"标签
4. **悬浮新增按钮**：蓝色圆形按钮，白色加号图标，带阴影hover效果
5. **空状态**：居中图标+文字"暂无地址" + 添加按钮

**地址表单页**：

1. **顶部导航栏**：左侧返回，中间动态标题，右侧"保存"文字按钮
2. **表单区域**：白色卡片容器，表单字段垂直排列，标签左对齐
3. **输入框**：圆角边框，聚焦时蓝色边框，placeholder灰色
4. **省市区选择**：使用级联选择器，点击展开下拉选项
5. **默认地址开关**：右侧Toggle开关，蓝色激活状态
6. **底部操作区**：删除按钮（红色，编辑模式显示）

## Responsive Design

- 桌面端：内容区域最大宽度720px居中显示
- 移动端：全宽显示，边距16px
- 表单输入框高度48px，适合触摸操作

## Agent Extensions

### SubAgent

- **code-explorer**
- Purpose: 探索现有项目结构，了解addresses数据表字段定义、现有API规范、前端技术栈和路由配置
- Expected outcome: 获取项目现有代码结构报告，包括addresses表字段、FastAPI项目组织方式、前端框架版本等信息

### Skill

- **skill-creator**
- Purpose: 如需要创建可复用的代码生成技能，用于后续类似功能的快速开发
- Expected outcome: 生成针对FastAPI+React CRUD功能的技能模板（可选）