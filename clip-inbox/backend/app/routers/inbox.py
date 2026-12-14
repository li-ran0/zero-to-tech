from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import require_token
from ..db import get_conn
from ..extract import fetch_url
from ..schemas import ItemIn

router = APIRouter(dependencies=[Depends(require_token)])

FIELDS = "id, kind, url, title, content, summary, status, error, created_at"


def _row_to_item(row) -> dict:
    item = {k: row[k] for k in row.keys() if k != "content"}
    item["excerpt"] = (row["content"] or "").strip().replace("\n", " ")[:120]
    return item


@router.post("/items", status_code=201)
def create_item(payload: ItemIn) -> dict:
    """先落库，再处理。W1 同步处理；W2 换成 BackgroundTasks 立刻返回 pending。"""
    if payload.kind == "text":
        text = (payload.text or "").strip()
        if not text:
            raise HTTPException(422, "text 不能为空")
        title = text.splitlines()[0][:40]
        url, content = None, text
        status, error = "done", None
    else:
        url = (payload.url or "").strip()
        if not url:
            raise HTTPException(422, "url 不能为空")
        try:
            title, content = fetch_url(url)
            status, error = "done", None
        except Exception as exc:                      # 抓取失败也要留下记录，别让用户白粘贴一次
            title, content, status, error = url, "", "failed", str(exc)[:300]

    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO items (kind, url, title, content, status, error) VALUES (?, ?, ?, ?, ?, ?)",
            (payload.kind, url, title, content, status, error),
        )
        item_id = cur.lastrowid
    return {"id": item_id, "status": status, "error": error}


@router.get("/items")
def list_items(
    q: str = Query("", max_length=100),
    limit: int = Query(20, ge=1, le=100),
    cursor: int | None = Query(None, ge=1),
) -> dict:
    """W1 用 LIKE 搜索；W3 换成 FTS5 + jieba 分词。"""
    sql = f"SELECT {FIELDS} FROM items WHERE 1=1"
    args: list = []
    if q.strip():
        sql += " AND (title LIKE ? OR content LIKE ?)"
        like = f"%{q.strip()}%"
        args += [like, like]
    if cursor:
        sql += " AND id < ?"
        args.append(cursor)
    sql += " ORDER BY id DESC LIMIT ?"
    args.append(limit + 1)

    with get_conn() as conn:
        rows = conn.execute(sql, args).fetchall()

    has_more = len(rows) > limit
    rows = rows[:limit]
    return {
        "items": [_row_to_item(r) for r in rows],
        "next_cursor": rows[-1]["id"] if has_more and rows else None,
    }


@router.get("/items/{item_id}")
def get_item(item_id: int) -> dict:
    with get_conn() as conn:
        row = conn.execute(f"SELECT {FIELDS}, content FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "条目不存在")
    return {k: row[k] for k in row.keys()}


@router.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if cur.rowcount == 0:
            raise HTTPException(404, "条目不存在")