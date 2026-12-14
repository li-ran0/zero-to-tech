-- Clip Inbox · W1 数据库结构
-- 设计要点：先落库、再处理；status 是状态机；error 字段给人看

CREATE TABLE IF NOT EXISTS items (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  kind        TEXT NOT NULL CHECK (kind IN ('url', 'text')),
  url         TEXT,
  title       TEXT,
  content     TEXT NOT NULL DEFAULT '',
  summary     TEXT,                                   -- W2 由 AI 写入
  status      TEXT NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending', 'processing', 'done', 'failed')),
  error       TEXT,                                   -- 失败原因，给用户看的人话
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_items_id_desc ON items (id DESC);
CREATE INDEX IF NOT EXISTS idx_items_status  ON items (status);
CREATE INDEX IF NOT EXISTS idx_items_created ON items (created_at DESC);

-- 标签（W2 用）
CREATE TABLE IF NOT EXISTS tags (
  id   INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS item_tags (
  item_id INTEGER NOT NULL REFERENCES items (id) ON DELETE CASCADE,
  tag_id  INTEGER NOT NULL REFERENCES tags (id) ON DELETE CASCADE,
  PRIMARY KEY (item_id, tag_id)
);

-- 中文全文检索（W3 用）：先留位，jieba 分词后写入 seg 列
-- CREATE VIRTUAL TABLE items_fts USING fts5(title, summary, content, seg, content='');
