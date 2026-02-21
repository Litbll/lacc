import logging
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api import admin, admin_metrics, admin_rbac, addresses, alerts, amap_proxy, app_config, appointments, auth, cart, delivery_points, dicts, drones, feedbacks, files, finance, health, inventory, marketing, memberships, orders, payments, procurement, product_categories, products, routes, users, scheduler
from app.core.config import settings
from app.realtime.manager import drone_hub, order_hub
from app.services.simulation_service import start_background_tasks, stop_background_tasks
app = FastAPI(title=settings.project_name, version="0.2.0")

logger = logging.getLogger(__name__)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.method} {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"ok": False, "detail": "Internal server error. Please try again later."},
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(health.router, prefix=settings.api_v1_prefix)
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(products.router, prefix=settings.api_v1_prefix)
app.include_router(product_categories.router, prefix=settings.api_v1_prefix)
app.include_router(cart.router, prefix=settings.api_v1_prefix)
app.include_router(appointments.router, prefix=settings.api_v1_prefix)
app.include_router(orders.router, prefix=settings.api_v1_prefix)
app.include_router(drones.router, prefix=settings.api_v1_prefix)
app.include_router(routes.router, prefix=settings.api_v1_prefix)
app.include_router(users.router, prefix=settings.api_v1_prefix)
app.include_router(addresses.router, prefix=settings.api_v1_prefix)
app.include_router(memberships.router, prefix=settings.api_v1_prefix)
app.include_router(memberships.router_admin, prefix=settings.api_v1_prefix)
app.include_router(alerts.router, prefix=settings.api_v1_prefix)
app.include_router(files.router, prefix=settings.api_v1_prefix)
app.include_router(app_config.router, prefix=settings.api_v1_prefix)
app.include_router(app_config.router_admin, prefix=settings.api_v1_prefix)
app.include_router(dicts.public_router, prefix=settings.api_v1_prefix)
app.include_router(admin_metrics.router, prefix=settings.api_v1_prefix)
app.include_router(admin_rbac.router, prefix=settings.api_v1_prefix)
app.include_router(dicts.admin_router, prefix=settings.api_v1_prefix)
app.include_router(marketing.router_admin, prefix=settings.api_v1_prefix)
app.include_router(procurement.router, prefix=settings.api_v1_prefix)
app.include_router(delivery_points.router, prefix=settings.api_v1_prefix)
app.include_router(inventory.router, prefix=settings.api_v1_prefix)
app.include_router(payments.router, prefix=settings.api_v1_prefix)
app.include_router(finance.router, prefix=settings.api_v1_prefix)
app.include_router(admin.router)
app.include_router(feedbacks.router, prefix=settings.api_v1_prefix)
app.include_router(feedbacks.router_admin, prefix=settings.api_v1_prefix)
app.include_router(marketing.router, prefix=settings.api_v1_prefix)
app.include_router(amap_proxy.router, prefix=settings.api_v1_prefix)
app.include_router(scheduler.router, prefix=settings.api_v1_prefix)
@app.on_event("startup")
async def _start_background_tasks() -> None:
    start_background_tasks(app)
@app.on_event("shutdown")
async def _stop_background_tasks() -> None:
    await stop_background_tasks(app)
@app.websocket("/ws/drones")
async def ws_drones(websocket: WebSocket) -> None:
    await drone_hub.connect("fleet", websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await drone_hub.disconnect("fleet", websocket)
@app.websocket("/ws/orders")
async def ws_orders(websocket: WebSocket) -> None:
    await order_hub.connect("orders", websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await order_hub.disconnect("orders", websocket)
@app.websocket("/ws/orders/{order_id}")
async def ws_order_updates(websocket: WebSocket, order_id: str) -> None:
    await order_hub.connect(order_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await order_hub.disconnect(order_id, websocket)
