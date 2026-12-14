import "./globals.css";

export const metadata = {
  title: "Clip Inbox · 剪藏收件箱",
  description: "3 秒收下一条链接或一段文字，之后能搜到。",
};

export default function RootLayout({ children }) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}