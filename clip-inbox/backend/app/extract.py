"""把网页变成"标题 + 正文"。W1 只做够用的事，不做完美正文提取。"""
import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

MAX_BYTES = 2 * 1024 * 1024      # 2MB，超过就别抓了
MAX_REDIRECTS = 3
TIMEOUT = httpx.Timeout(8.0, connect=5.0)
UA = "Mozilla/5.0 (compatible; ClipInbox/0.1; +https://example.com)"
DROP_TAGS = ["script", "style", "nav", "footer", "header", "aside", "noscript", "form", "svg"]


def _host_is_public(host: str) -> bool:
    """SSRF 防护：域名解析出来的每个 IP 都必须是公网地址。

    没有这一步，别人填一个 http://127.0.0.1:8000/... 就能让你的服务器
    去访问它自己的内网或云厂商元数据服务（169.254.169.254）。
    """
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
            return False
    return True


def fetch_url(url: str) -> tuple[str, str]:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("只支持 http:// 或 https:// 链接")

    current = url
    resp: httpx.Response | None = None
    with httpx.Client(timeout=TIMEOUT, follow_redirects=False, headers={"User-Agent": UA}) as client:
        for _ in range(MAX_REDIRECTS + 1):
            host = urlparse(current).hostname or ""
            if not host or not _host_is_public(host):
                raise ValueError("拒绝访问内网或无法解析的地址")
            resp = client.get(current)
            if resp.is_redirect and resp.headers.get("location"):
                current = urljoin(current, resp.headers["location"])
                continue
            break
        else:
            raise ValueError("重定向次数过多")

    assert resp is not None
    resp.raise_for_status()

    ctype = (resp.headers.get("content-type") or "").lower()
    if "html" not in ctype and "text" not in ctype:
        raise ValueError(f"不支持的内容类型：{ctype or '未知'}")
    if len(resp.content) > MAX_BYTES:
        raise ValueError("页面超过 2MB，放弃抓取")

    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(DROP_TAGS):
        tag.decompose()

    title = soup.title.get_text(strip=True) if soup.title else ""
    title = (title or urlparse(current).netloc)[:120]

    blocks = [el.get_text(" ", strip=True) for el in soup.find_all(["p", "h1", "h2", "h3", "li", "blockquote"])]
    content = "\n".join(b for b in blocks if len(b) >= 8)
    if not content:
        content = soup.get_text("\n", strip=True)
    if not content:
        raise ValueError("这个页面没有抓到正文（可能要靠 JS 渲染）")

    return title, content[:20000]