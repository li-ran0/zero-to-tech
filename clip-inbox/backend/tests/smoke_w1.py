"""W1 冒烟测试：不装 pytest 也能跑。用法：python tests/smoke_w1.py"""
import sys

import httpx

BASE = "http://127.0.0.1:8010/api/inbox"
ok = 0
fail = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global ok, fail
    if cond:
        ok += 1
        print(f"[PASS] {name}")
    else:
        fail += 1
        print(f"[FAIL] {name} {detail}")


def main() -> int:
    c = httpx.Client(base_url=BASE, timeout=30)

    r = c.get("/health")
    check("health 200", r.status_code == 200 and r.json()["ok"] is True, r.text)

    r = c.post("/items", json={"kind": "text", "text": "咖啡豆的烘焙度会影响酸苦平衡\n浅烘偏酸，深烘偏苦。"})
    check("POST text 201", r.status_code == 201, r.text)
    text_id = r.json()["id"]
    check("POST text status=done", r.json()["status"] == "done", r.text)

    r = c.get("/items", params={"q": "咖啡"})
    items = r.json()["items"]
    check("search 咖啡 命中", any(i["id"] == text_id for i in items), r.text)

    r = c.post("/items", json={"kind": "url", "url": "https://example.com"})
    check("POST url 201", r.status_code == 201, r.text)
    url_item = c.get(f"/items/{r.json()['id']}").json()
    check("抓取标题", "Example Domain" in (url_item["title"] or ""), str(url_item["title"]))
    check("抓取正文非空", len(url_item["content"]) > 20, str(len(url_item["content"])))

    r = c.post("/items", json={"kind": "url", "url": "http://127.0.0.1:8010/api/inbox/health"})
    check("SSRF 被拦截", r.json()["status"] == "failed" and "内网" in (r.json()["error"] or ""), r.text)

    r = c.get(f"/items/{text_id}")
    check("GET 单条含正文", "烘焙度" in r.json()["content"], r.text[:120])

    r = c.delete(f"/items/{text_id}")
    check("DELETE 204", r.status_code == 204, r.text)
    check("删除后 404", c.get(f"/items/{text_id}").status_code == 404)

    print(f"\nRESULT: {ok} passed, {fail} failed")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())