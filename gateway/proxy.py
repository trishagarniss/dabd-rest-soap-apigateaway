import httpx
from fastapi import APIRouter, HTTPException, Request, Response

REST_BACKEND = "http://127.0.0.1:8002"
SOAP_BACKEND = "http://127.0.0.1:8001"

HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "content-length", "host",
}

_client = httpx.AsyncClient(timeout=60, follow_redirects=False)


def _forwardable(headers) -> dict:
    return {k: v for k, v in headers.items() if k.lower() not in HOP_BY_HOP}


async def _proxy(request: Request, backend: str) -> Response:
    target = f"{backend}{request.url.path}"
    if request.url.query:
        target += f"?{request.url.query}"
    body = await request.body()
    try:
        resp = await _client.request(
            request.method, target, headers=_forwardable(request.headers), content=body
        )
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Backend tidak terjangkau: {exc.__class__.__name__}")
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=_forwardable(resp.headers),
        media_type=resp.headers.get("content-type"),
    )


rest_router = APIRouter(prefix="/api/v1", tags=["Proxy REST"])
soap_router = APIRouter(prefix="/soap", tags=["Proxy SOAP"])


@rest_router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy_rest(path: str, request: Request):
    return await _proxy(request, REST_BACKEND)


@soap_router.api_route("", methods=["GET", "POST"])
@soap_router.api_route("/", methods=["GET", "POST"])
async def proxy_soap(request: Request):
    return await _proxy(request, SOAP_BACKEND)