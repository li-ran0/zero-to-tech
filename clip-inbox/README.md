# Clip Inbox · W1

剪藏收件箱第一周：**能收下、能看列表、能搜到**。还没有 AI，没有标签，没有部署脚本 —— 那些是 W2/W3。

## 目录

```
clip-inbox/
├─ backend/
│  ├─ schema.sql              # 建表（items / tags / item_tags）
│  ├─ requirements.txt
│  ├─ app/
│  │  ├─ main.py              # FastAPI 入口 + CORS + /health
│  │  ├─ config.py            # DB 路径、允许的跨域来源
│  │  ├─ db.py                # 连接 + 初始化（WAL）
│  │  ├─ auth.py              # 可选 X-Token 鉴权
│  │  ├─ extract.py           # 抓网页 → 标题+正文（含 SSRF 防护）
│  │  ├─ schemas.py
│  │  └─ routers/inbox.py     # 4 个接口
│  ├─ tests/smoke_w1.py       # 冒烟测试，11 条断言
│  └─ data/inbox.db           # 首次启动自动创建
└─ frontend/
   ├─ app/page.jsx            # 单页：输入框 + 搜索 + 列表
   ├─ app/layout.jsx / globals.css
   ├─ lib/api.js              # 读 NEXT_PUBLIC_API_BASE_URL
   ├─ next.config.mjs         # output: 'export'
   ├─ .env.production         # NEXT_PUBLIC_API_BASE_URL=（空=同源）
   └─ .env.development.local.example
```

## 跑起来

**后端**（新开一个终端）

```powershell
cd C:\Users\li\zero-to-tech\clip-inbox\backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

**前端**（另一个终端）

```powershell
cd C:\Users\li\zero-to-tech\clip-inbox\frontend
copy .env.development.local.example .env.development.local   # 内容：NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
npm install
npm run dev
```

打开 http://localhost:3000 ，粘一条链接或一段文字，点「收下」。

**冒烟测试**（后端跑着的时候）

```powershell
cd C:\Users\li\zero-to-tech\clip-inbox\backend
python tests\smoke_w1.py
```

## 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/inbox/items` | body `{kind:"text",text}` 或 `{kind:"url",url}`，先落库再抓取；抓取失败也会入库（status=failed） |
| GET | `/api/inbox/items?q=&limit=&cursor=` | 按 id 倒序，`q` 走 LIKE 搜标题/正文 |
| GET | `/api/inbox/items/{id}` | 单条详情（含正文） |
| DELETE | `/api/inbox/items/{id}` | 删除 |
| GET | `/api/inbox/health` | 探活，顺带告诉你有没有开 token |

## W1 验收（用行为验收，不要看代码"看起来对"）

1. 关掉后端再打开，列表里的东西还在 → SQLite 落盘正常
2. 粘一个普通文章链接，5 秒内出现标题和 120 字摘要
3. 粘 `http://127.0.0.1:8000/api/inbox/health`，应该提示「拒绝访问内网或无法解析的地址」→ SSRF 防护生效
4. 搜一个中文词（比如「咖啡」），能搜到 → 注意：W1 是 LIKE，够用；W3 换 jieba + FTS5 才能做到分词级检索
5. 删掉一条，刷新页面不再出现

## 已经踩过的两个坑（别重犯）

- `NEXT_PUBLIC_*` 是**构建期**内联的，不是运行时读的。改了必须重新 `npm run build`；生产留空表示走同源，由 nginx 把 `/api/*` 转给 FastAPI。
- 判断"没配置"要用 `=== undefined`，不能用 `if (!base)` —— 生产环境正确值恰好是空字符串，`!""` 也是 true，会把正常配置当成错误。

## 下一步（W2）

- 用 `BackgroundTasks` 把抓取+摘要挪到后台，POST 立刻返回 `pending`
- 接 DeepSeek：摘要 ≤80 字、标签 3–5 个、失败重试 + 人话错误
- 加 `POST /items/{id}/retry`