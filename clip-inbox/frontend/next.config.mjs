/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "export",        // 静态导出，out/ 直接交给 nginx
  trailingSlash: true,     // /inbox/ 才能命中 out/inbox/index.html
  images: { unoptimized: true },
};

export default nextConfig;