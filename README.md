# Todo API

多用户待办事项 RESTful API 服务。

## 技术栈
- Python + FastAPI
- SQLite 持久化存储
- JWT 认证
- Pydantic 输入校验

## 快速启动

```bash
cd /home/brade/.openclaw/workspace-coder/todo-api
pip install -r requirements.txt
python run.py
```

服务启动后访问：
- API: http://localhost:8000
- Swagger 文档: http://localhost:8000/docs
- ReDoc 文档: http://localhost:8000/redoc

## API 端点

### 用户
- `POST /api/users/register` — 注册新用户
- `POST /api/users/login` — 登录获取 JWT Token

### 待办事项（需要 Bearer Token）
- `POST /api/todos/` — 创建待办
- `GET /api/todos/` — 列表查询（支持分页、筛选）
- `GET /api/todos/{id}` — 获取单条
- `PUT /api/todos/{id}` — 更新待办
- `DELETE /api/todos/{id}` — 删除待办

### 筛选参数
- `completed` — 按完成状态筛选（true/false）
- `priority` — 按优先级筛选（low/medium/high）
- `due_before` — 截止日期之前（YYYY-MM-DD）
- `due_after` — 截止日期之后（YYYY-MM-DD）
- `page` — 页码（默认 1）
- `page_size` — 每页条数（默认 20，最大 100）
