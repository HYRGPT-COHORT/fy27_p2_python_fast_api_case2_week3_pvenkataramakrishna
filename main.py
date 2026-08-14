from fastapi import FastAPI,Request
from contextlib import asynccontextmanager
from app.db.base import Base
from app.db.async_session import async_engine
from app.db.session import create_engine
from app.routers import cart_router, order_router, product_router, user_router, payment_router

from app.utils.logging_config import logger,request_id_context
from time import perf_counter
from uuid import uuid4

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with async_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield

    await async_engine.dispose()

app = FastAPI(title="Online Shopping API",lifespan=lifespan)

app.include_router(user_router.router)
app.include_router(product_router.router)
app.include_router(cart_router.router)
app.include_router(order_router.router)
app.include_router(payment_router.router)


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "service": "online-shopping-api"}

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or uuid4().hex
    context_token = request_id_context.set(request_id)

    start_time = perf_counter()
    response = None

    try:
        try:
            response = await call_next(request)
        except Exception:
            logger.exception(
                "Unhandled request exception method=%s path=%s",
                request.method,
                request.url.path,
            )
            raise

        response.headers["X-Request-ID"] = request_id
        return response

    finally:
        duration_ms = (perf_counter() - start_time) * 1000
        status_code = response.status_code if response else 500

        logger.info(
            "Request completed method=%s path=%s status_code=%s duration_ms=%.2f",
            request.method,
            request.url.path,
            status_code,
            duration_ms,
        )

        request_id_context.reset(context_token)