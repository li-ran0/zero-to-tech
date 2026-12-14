import os

from fastapi import Header, HTTPException


def require_token(x_token: str | None = Header(default=None)) -> None:
    """可选鉴权：设置环境变量 INBOX_TOKEN 后才校验。

    W1 本地开发不设置即可；一旦把服务暴露到公网，必须设置，
    否则任何人都能往你的库里写东西。
    """
    expected = os.getenv("INBOX_TOKEN", "").strip()
    if not expected:
        return
    if x_token != expected:
        raise HTTPException(status_code=401, detail="token 无效")