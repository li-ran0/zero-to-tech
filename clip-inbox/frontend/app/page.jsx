"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { apiBase, apiHeaders } from "../lib/api";

const styles = {
  main: { maxWidth: 720, margin: "0 auto", padding: "32px 20px 80px" },
  h1: { fontSize: 28, margin: "0 0 6px" },
  sub: { color: "var(--muted)", margin: "0 0 24px", fontSize: 14 },
  card: {
    background: "#fff",
    border: "1px solid var(--line)",
    borderRadius: 14,
    padding: 16,
  },
  textarea: {
    width: "100%",
    minHeight: 96,
    border: "1px solid var(--line)",
    borderRadius: 10,
    padding: 12,
    fontSize: 15,
    fontFamily: "inherit",
    resize: "vertical",
    outline: "none",
  },
  row: { display: "flex", gap: 10, alignItems: "center", marginTop: 12 },
  button: {
    background: "var(--accent)",
    color: "#fff",
    border: 0,
    borderRadius: 10,
    padding: "9px 18px",
    fontSize: 15,
    cursor: "pointer",
  },
  ghost: {
    background: "transparent",
    border: "1px solid var(--line)",
    borderRadius: 8,
    padding: "4px 10px",
    fontSize: 13,
    color: "var(--muted)",
    cursor: "pointer",
  },
  search: {
    width: "100%",
    marginTop: 20,
    padding: "10px 12px",
    border: "1px solid var(--line)",
    borderRadius: 10,
    fontSize: 15,
    outline: "none",
  },
  item: {
    background: "#fff",
    border: "1px solid var(--line)",
    borderRadius: 12,
    padding: "14px 16px",
    marginTop: 10,
  },
  title: { fontSize: 16, fontWeight: 600, margin: "0 0 6px", lineHeight: 1.4 },
  excerpt: { color: "var(--muted)", fontSize: 13, margin: "0 0 8px", lineHeight: 1.5 },
  meta: { display: "flex", gap: 10, alignItems: "center", fontSize: 12, color: "var(--muted)" },
  error: {
    background: "#fef2f2",
    border: "1px solid #fecaca",
    color: "#991b1b",
    borderRadius: 10,
    padding: "10px 12px",
    fontSize: 13,
    marginBottom: 16,
    lineHeight: 1.5,
  },
};

const STATUS_TEXT = {
  pending: "排队中",
  processing: "处理中",
  done: "",
  failed: "失败",
};

export default function HomePage() {
  const { base, error: configError } = apiBase();
  const [draft, setDraft] = useState("");
  const [items, setItems] = useState([]);
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(configError);
  const timer = useRef(null);

  const load = useCallback(
    async (q = "") => {
      try {
        const url = `${base}/api/inbox/items?limit=20${q ? `&q=${encodeURIComponent(q)}` : ""}`;
        const res = await fetch(url, { headers: apiHeaders(), cache: "no-store" });
        if (!res.ok) throw new Error(`接口返回 ${res.status}`);
        const data = await res.json();
        setItems(data.items || []);
      } catch (err) {
        setError(`读取列表失败：${err.message}`);
      }
    },
    [base]
  );

  useEffect(() => {
    load("");
  }, [load]);

  useEffect(() => {
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => load(query), 300);
    return () => clearTimeout(timer.current);
  }, [query, load]);

  async function submit() {
    const text = draft.trim();
    if (!text || busy) return;
    const looksLikeUrl = /^https?:\/\/\S+$/i.test(text);
    setBusy(true);
    setError(null);
    try {
      const res = await fetch(`${base}/api/inbox/items`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...apiHeaders() },
        body: JSON.stringify(
          looksLikeUrl ? { kind: "url", url: text } : { kind: "text", text }
        ),
      });
      if (!res.ok) throw new Error(`接口返回 ${res.status}`);
      const data = await res.json();
      if (data.status === "failed") setError(`没有收下：${data.error}`);
      setDraft("");
      await load(query);
    } catch (err) {
      setError(`提交失败：${err.message}`);
    } finally {
      setBusy(false);
    }
  }

  async function remove(id) {
    setItems((prev) => prev.filter((it) => it.id !== id));
    await fetch(`${base}/api/inbox/items/${id}`, {
      method: "DELETE",
      headers: apiHeaders(),
    }).catch(() => {});
  }

  return (
    <main style={styles.main}>
      <h1 style={styles.h1}>剪藏收件箱</h1>
      <p style={styles.sub}>一条链接或一段文字，3 秒收下，之后再也不用翻聊天记录。</p>

      {error ? <div style={styles.error}>{error}</div> : null}

      <div style={styles.card}>
        <textarea
          style={styles.textarea}
          placeholder="粘贴链接，或直接写几句想法…"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if ((e.metaKey || e.ctrlKey) && e.key === "Enter") submit();
          }}
        />
        <div style={styles.row}>
          <button style={styles.button} onClick={submit} disabled={busy}>
            {busy ? "收下中…" : "收下"}
          </button>
          <span style={{ fontSize: 13, color: "var(--muted)" }}>Ctrl / ⌘ + Enter</span>
        </div>
      </div>

      <input
        style={styles.search}
        placeholder="搜索标题或正文…"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />

      {items.length === 0 ? (
        <p style={{ color: "var(--muted)", marginTop: 24, fontSize: 14 }}>
          这里还是空的。收下第一条吧。
        </p>
      ) : (
        items.map((it) => (
          <article key={it.id} style={styles.item}>
            <h2 style={styles.title}>{it.title || it.url || "(无标题)"}</h2>
            {it.excerpt ? <p style={styles.excerpt}>{it.excerpt}</p> : null}
            <div style={styles.meta}>
              <span>#{it.id}</span>
              <span>{it.kind === "url" ? "链接" : "文字"}</span>
              <span>{it.created_at}</span>
              {STATUS_TEXT[it.status] ? <span>{STATUS_TEXT[it.status]}</span> : null}
              <button style={styles.ghost} onClick={() => remove(it.id)}>
                删除
              </button>
            </div>
          </article>
        ))
      )}
    </main>
  );
}
