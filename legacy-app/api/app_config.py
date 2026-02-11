import json
from datetime import datetime

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.security import get_current_admin
from app.db.session import get_db
from app.db.tables import app_configs

router = APIRouter(prefix="/app", tags=["app"])
router_admin = APIRouter(prefix="/admin/app", tags=["app"])


def _app_config() -> dict:
    return {
        "home": {
            "brand": {"title": "LACC", "subtitle": "济南同城 · 鲜活直达"},
            "banners": [
                {
                    "title": "济南空域全域覆盖",
                    "desc": "低空直达，锁住每一分鲜活",
                    "tag": "科技赋能",
                    "gradient": "linear-gradient(135deg, #4f46e5, #818cf8)",
                },
                {
                    "title": "海鲜生鲜 1小时达",
                    "desc": "无人机配送，告别堵车焦虑",
                    "tag": "快如闪电",
                    "gradient": "linear-gradient(135deg, #059669, #34d399)",
                },
            ],
            "category_styles": {
                "fruit": {"emoji": "🍎", "gradient": "linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)"},
                "seafood": {"emoji": "🦞", "gradient": "linear-gradient(135deg, #a1c4fd 0%, #c2e9fb 100%)"},
                "dairy": {"emoji": "🥛", "gradient": "linear-gradient(135deg, #fccb90 0%, #d57eeb 100%)"},
                "meat": {"emoji": "🥩", "gradient": "linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)"},
            },
            "category_fallbacks": [
                {"emoji": "🍱", "gradient": "linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%)"},
                {"emoji": "🥗", "gradient": "linear-gradient(135deg, #ffd3a5 0%, #fd6585 100%)"},
            ],
            "product_decor": {
                "colors": ["#f8fafc", "#f1f5f9", "#f8fafc", "#f1f5f9"],
                "emojis": ["🍓", "🫛", "🍣", "🥛", "🍅", "🥩"],
                "new_limit": 2,
                "subtitle_max": 15,
                "time_tag": "30分钟极速达",
            },
        },
        "category": {
            "default_gradient": "linear-gradient(135deg, #6366f1, #818cf8)",
            "product_decor": {
                "colors": ["#f8fafc", "#f1f5f9"],
                "emojis": ["🦐", "🐟", "🍓", "🌽", "🥩"],
                "new_limit": 1,
            },
        },
        "user_center": {
            "order_status": [
                {"label": "待付款", "emoji": "💳", "status": "created"},
                {"label": "待接单", "emoji": "📦", "status": "paid"},
                {"label": "配送中", "emoji": "🛸", "status": "in_transit"},
                {"label": "待评价", "emoji": "✨", "status": "delivered"},
                {"label": "售后", "emoji": "🛠️", "status": "cancelled"},
            ],
            "menus": [
                {"label": "地址管理", "icon": "/static/icons/address.png", "route": "/pages/user/address-list"},
                {"label": "温控偏好", "icon": "/static/icons/temperature_contral.png", "route": "/pages/user/temperature-preference"},
                {"label": "物流追踪", "icon": "/static/icons/express.png", "route": "/pages/user/logistics-track"},
                {"label": "领券中心", "icon": "/static/icons/discount.png", "route": "/pages/user/coupon-center"},
                {"label": "服务帮助", "icon": "/static/icons/service.png", "route": "/pages/user/service-help"},
                {"label": "更多设置", "icon": "/static/icons/setting.png", "route": "/pages/user/settings"},
            ],
            "membership_banner": {
                "title": "LACC 尊享月卡",
                "desc": "获享无人机 0 元配送起",
                "action": "立即开启",
            },
            "tier_labels": {
                "tier_1": "新星会员",
                "tier_2": "银卡会员",
                "tier_3": "金卡会员",
                "tier_4": "铂金会员",
                "tier_5": "钻石会员",
            },
            "avatar_emojis": ["👨‍🚀", "👩‍🚀", "🦄", "🐳"],
        },
        "order_list": {
            "status_tabs": [
                {"label": "全部", "value": "all"},
                {"label": "待支付", "value": "created"},
                {"label": "已支付", "value": "paid"},
                {"label": "配送中", "value": "in_transit"},
                {"label": "已送达", "value": "delivered"},
                {"label": "已取消", "value": "cancelled"},
            ],
            "status_map": {
                "created": {"text": "待支付", "color": "#f43f5e"},
                "pending": {"text": "待处理", "color": "#f59e0b"},
                "paid": {"text": "已支付", "color": "#10b981"},
                "dispatched": {"text": "已派单", "color": "#3b82f6"},
                "in_transit": {"text": "配送中", "color": "#6366f1"},
                "delivered": {"text": "已送达", "color": "#10b981"},
                "cancelled": {"text": "已取消", "color": "#94a3b8"},
            },
        },
        "logistics": {
            "search_placeholder": "输入订单号或物流单号查询",
            "contact_phone": "400-888-8888",
            "quick_actions": [
                {
                    "label": "联系配送员",
                    "icon": "phone-filled",
                    "gradient": "linear-gradient(135deg, #6366f1, #8b5cf6)",
                    "action": "contact_courier",
                },
                {
                    "label": "修改配送时间",
                    "icon": "calendar-filled",
                    "gradient": "linear-gradient(135deg, #10b981, #059669)",
                    "action": "change_time",
                },
                {
                    "label": "配送备注",
                    "icon": "compose",
                    "gradient": "linear-gradient(135deg, #f59e0b, #d97706)",
                    "action": "delivery_note",
                },
                {
                    "label": "异常反馈",
                    "icon": "info-filled",
                    "gradient": "linear-gradient(135deg, #f43f5e, #e11d48)",
                    "action": "report_issue",
                },
            ],
            "faqs": [
                {
                    "question": "如何查询订单物流信息？",
                    "answer": "可在物流追踪页面输入订单号查询，或在“我的订单”中进入物流详情。",
                },
                {
                    "question": "配送时间可以修改吗？",
                    "answer": "订单处于待接单状态时可修改配送时间，配送中请联系配送员协商。",
                },
                {
                    "question": "冷链商品如何保证温度？",
                    "answer": "使用专业冷链配送箱与温控设备，全程监控温度范围。",
                },
                {
                    "question": "配送超时怎么办？",
                    "answer": "系统会自动发放补偿优惠券，如需进一步帮助请联系客服。",
                },
            ],
        },
        "help": {
            "search_placeholder": "搜索问题关键词",
            "service_cards": [
                {"type": "online", "icon": "🛎️", "name": "在线客服", "desc": "9:00-22:00 在线"},
                {"type": "phone", "icon": "📞", "name": "电话客服", "desc": "400-888-8888"},
            ],
            "categories": [
                {"id": "order", "name": "订单相关", "icon": "📝"},
                {"id": "delivery", "name": "配送问题", "icon": "🚚"},
                {"id": "payment", "name": "支付退款", "icon": "💳"},
                {"id": "account", "name": "账户安全", "icon": "🔐"},
                {"id": "other", "name": "其他问题", "icon": "❓"},
            ],
            "faqs": {
                "order": [
                    {
                        "question": "如何查看我的订单？",
                        "answer": "在“我的”页面点击“我的订单”，或进入订单列表查看全部订单。",
                    },
                    {
                        "question": "订单可以取消吗？",
                        "answer": "待支付/待接单状态可取消，配送中请联系客服处理。",
                    },
                    {
                        "question": "如何修改订单信息？",
                        "answer": "提交订单后暂不支持修改商品，地址可在待接单状态联系客户修改。",
                    },
                    {
                        "question": "订单显示完成但未收到货？",
                        "answer": "请确认是否被代收或放置指定位置，仍未收到请联系客服核实。",
                    },
                ],
                "delivery": [
                    {
                        "question": "配送范围是哪里？",
                        "answer": "目前支持济南市多个城区同城配送，具体以地址可选范围为准。",
                    },
                    {
                        "question": "配送时间是多久？",
                        "answer": "同城配送一般 1 小时内送达，冷链商品优先配送。",
                    },
                    {
                        "question": "可以指定配送时间吗？",
                        "answer": "下单时可选择配送时间段，支持今天/明天预约配送。",
                    },
                    {
                        "question": "如何联系配送员？",
                        "answer": "订单配送中可在物流追踪页面获取配送员联系方式。",
                    },
                ],
                "payment": [
                    {
                        "question": "支持哪些支付方式？",
                        "answer": "支持微信、支付宝支付，部分订单支持余额支付。",
                    },
                    {
                        "question": "如何申请退款？",
                        "answer": "在订单详情点击“申请售后”，填写原因后提交即可。",
                    },
                    {
                        "question": "退款多久到账？",
                        "answer": "一般 1-3 个工作日原路退回，具体以银行处理为准。",
                    },
                    {
                        "question": "优惠券怎么使用？",
                        "answer": "结算页选择可用优惠券，满足使用条件自动抵扣。",
                    },
                ],
                "account": [
                    {
                        "question": "如何修改手机号？",
                        "answer": "进入“更多设置”-“账户安全”即可修改手机号。",
                    },
                    {
                        "question": "忘记密码怎么办？",
                        "answer": "登录页点击“忘记密码”，通过手机号验证后重置。",
                    },
                    {
                        "question": "如何注销账户？",
                        "answer": "联系在线客服或拨打客服热线申请注销。",
                    },
                    {
                        "question": "账户被盗怎么办？",
                        "answer": "请立即修改密码并联系客服冻结账户，避免资产损失。",
                    },
                ],
                "other": [
                    {
                        "question": "如何领取优惠券？",
                        "answer": "前往领券中心领取平台及商家优惠券。",
                    },
                    {
                        "question": "会员有什么权益？",
                        "answer": "会员享专属折扣、免配送费、优先配送等权益。",
                    },
                    {
                        "question": "如何投诉建议？",
                        "answer": "通过“意见反馈”提交建议或直接联系客服。",
                    },
                    {
                        "question": "小程序闪退怎么办？",
                        "answer": "可尝试清除缓存或重新安装，如持续出现请联系客服。",
                    },
                ],
            },
            "feedback_entry": {
                "title": "遇到问题？",
                "desc": "告诉我们，我们会尽快改进",
            },
        },
        "coupons": {
            "tabs": [
                {"label": "全部", "value": "all"},
                {"label": "平台券", "value": "platform"},
                {"label": "商家券", "value": "merchant"},
                {"label": "运费券", "value": "shipping"},
            ],
            "my": [
                {"id": "1", "name": "新用户专享券", "amount": 20},
                {"id": "2", "name": "冷链配送券", "amount": 10},
            ],
            "list": [
                {
                    "id": "1",
                    "name": "新用户专享券",
                    "amount": 20,
                    "minSpend": 100,
                    "desc": "全场通用，冷链商品除外",
                    "time": "有效期至 2024-03-01",
                    "type": "platform",
                    "claimed": False,
                    "expired": False,
                },
                {
                    "id": "2",
                    "name": "冷链配送券",
                    "amount": 15,
                    "minSpend": 50,
                    "desc": "仅限冷链配送订单使用",
                    "time": "有效期至 2024-02-28",
                    "type": "shipping",
                    "claimed": True,
                    "expired": False,
                },
                {
                    "id": "3",
                    "name": "满减优惠券",
                    "amount": 50,
                    "minSpend": 200,
                    "desc": "满 200 减 50，限量领取",
                    "time": "有效期至 2024-02-25",
                    "type": "platform",
                    "claimed": False,
                    "expired": False,
                },
                {
                    "id": "4",
                    "name": "商家联名券",
                    "amount": 30,
                    "minSpend": 150,
                    "desc": "指定商家商品可用",
                    "time": "已过期",
                    "type": "merchant",
                    "claimed": False,
                    "expired": True,
                },
                {
                    "id": "5",
                    "name": "运费抵扣券",
                    "amount": 10,
                    "minSpend": 0,
                    "desc": "抵扣配送运费",
                    "time": "有效期至 2024-03-05",
                    "type": "shipping",
                    "claimed": False,
                    "expired": False,
                },
            ],
        },
        "temperature": {
            "presets": [
                {"name": "冷冻", "icon": "🧊", "min": -18, "max": -12, "desc": "适用于肉类、海鲜"},
                {"name": "深冷", "icon": "🧊", "min": -12, "max": -6, "desc": "适用于速冻食品"},
                {"name": "冷藏", "icon": "❄️", "min": -2, "max": 4, "desc": "适用于生鲜、乳制品"},
                {"name": "恒温", "icon": "☁️", "min": 0, "max": 4, "desc": "适用于果蔬、药品"},
            ],
            "product_types": [
                {"name": "肉类", "icon": "🥩"},
                {"name": "海鲜", "icon": "🦞"},
                {"name": "乳制品", "icon": "🥛"},
                {"name": "果蔬", "icon": "🥬"},
                {"name": "速冻食品", "icon": "🍤"},
                {"name": "药品", "icon": "💊"},
                {"name": "冰淇淋", "icon": "🍦"},
                {"name": "鲜花", "icon": "🌹"},
            ],
            "defaults": {
                "selected_preset": "冷藏",
                "temp_range": [-2, 4],
                "preferences": {
                    "constantTemp": True,
                    "priorityCold": True,
                    "tempAlert": True,
                    "productTypes": ["肉类", "海鲜", "乳制品"],
                },
            },
            "slider": {"min": -18, "max": 4, "step": 1},
        },
        "checkout": {
            "temp_modes": [
                {"label": "冷藏 2-8℃", "val": "cold"},
                {"label": "冷冻 < -18℃", "val": "frozen"},
            ]
        },
    }


class AppConfigUpdate(BaseModel):
    payload: dict


async def _load_config(conn: AsyncConnection) -> dict | None:
    row = (
        await conn.execute(
            select(app_configs.c.payload_json).where(app_configs.c.config_key == "default").limit(1)
        )
    ).first()
    if not row:
        return None
    try:
        return json.loads(row[0])
    except Exception:
        return None


async def _upsert_config(conn: AsyncConnection, payload: dict) -> None:
    now = datetime.utcnow()
    payload_json = json.dumps(payload, ensure_ascii=False)
    row = (
        await conn.execute(select(app_configs.c.id).where(app_configs.c.config_key == "default").limit(1))
    ).first()
    if row:
        await conn.execute(
            update(app_configs)
            .where(app_configs.c.config_key == "default")
            .values(payload_json=payload_json, updated_at=now)
        )
    else:
        await conn.execute(
            insert(app_configs).values(config_key="default", payload_json=payload_json, updated_at=now)
        )


async def _ensure_config(conn: AsyncConnection) -> dict:
    payload = await _load_config(conn)
    if payload is not None:
        return payload
    payload = _app_config()
    await _upsert_config(conn, payload)
    return payload


@router.get("/config")
async def get_app_config(conn: AsyncConnection = Depends(get_db)) -> dict:
    payload = await _ensure_config(conn)
    return {"ok": True, "data": jsonable_encoder(payload)}


@router_admin.get("/config")
async def get_admin_config(
    _admin=Depends(get_current_admin),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    payload = await _ensure_config(conn)
    return {"ok": True, "data": jsonable_encoder(payload)}


@router_admin.put("/config")
async def update_admin_config(
    payload: AppConfigUpdate,
    _admin=Depends(get_current_admin),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    await _upsert_config(conn, payload.payload)
    return {"ok": True, "data": jsonable_encoder(payload.payload)}
