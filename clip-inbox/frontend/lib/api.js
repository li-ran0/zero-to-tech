// NEXT_PUBLIC_* 是构建期内联的常量，undefined 表示"构建时没有这个变量"
export function apiBase() {
  const base = process.env.NEXT_PUBLIC_API_BASE_URL;
  if (base === undefined) {
    return {
      base: "",
      error:
        "构建时没有读到 NEXT_PUBLIC_API_BASE_URL。本地开发请建 .env.development.local 写 http://localhost:8000，生产写空值，然后重新构建。",
    };
  }
  return { base, error: null };
}

export function apiHeaders() {
  const token = process.env.NEXT_PUBLIC_INBOX_TOKEN;
  return token ? { "X-Token": token } : {};
}