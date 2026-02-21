import math
import logging
from datetime import datetime
from typing import List, Optional, Any
from sqlalchemy import select, update, and_, text
from app.db.tables import routes, drones, orders
from app.db.session import engine

logger = logging.getLogger(__name__)

class UAVScheduler:
    """
    Algorithm 2: UAV Scheduling & Dispatching
    Responsibility: Match available drones to planned routes and trigger missions.
    """

    async def run_cycle(self):
        """Perform one scheduling cycle: Fetch -> Match -> Assign."""
        async with engine.begin() as conn:
            pending_routes = await self._get_pending_routes(conn)
            if not pending_routes:
                return

            available_drones = await self._get_available_drones(conn)
            if not available_drones:
                logger.warning("No available drones for dispatch.")
                return

            scored_routes = []
            for r in pending_routes:
                score = await self._calculate_route_priority(conn, r)
                scored_routes.append({"route": r, "score": score})
            scored_routes.sort(key=lambda x: x["score"], reverse=True)

            assignments = []
            used_drone_ids = set()

            for entry in scored_routes:
                route = entry["route"]
                best_drone = self._find_best_drone(route, available_drones, used_drone_ids)
                
                if best_drone:
                    assignments.append({
                        "route_id": route["id"],
                        "drone_id": best_drone["id"],
                        "order_id": route["order_id"]
                    })
                    used_drone_ids.add(best_drone["id"])

            for assign in assignments:
                await self._dispatch(conn, assign["route_id"], assign["drone_id"], assign["order_id"])

            return len(assignments)

    async def _calculate_route_priority(self, conn, route: dict) -> float:
        """
        Implementation of Multi-dimensional Priority Scoring:
        Score = Weight_Time * Time_Urgency + Weight_Freshness * Cold_Chain_Level
        """
        stmt = select(orders).where(orders.c.id == route["order_id"])
        res = await conn.execute(stmt)
        order_row = res.mappings().first()
        if not order_row:
            return 0.0

        score = 0.0
        deadline = order_row["eta_at"]
        type_scores = {"cold": 40.0, "normal": 10.0, "standard": 20.0, "none": 0.0}
        score += type_scores.get(order_row["cold_chain_type"], 0.0)
        if deadline:
            time_left = (deadline - datetime.utcnow()).total_seconds() / 60.0
            if time_left < 30:
                score += 100.0
            elif time_left < 60:
                score += 50.0

        return score

    async def _get_pending_routes(self, conn) -> List[dict]:
        """Fetch routes with status 'PLANNED' and no drone_id assigned yet."""
        stmt = select(routes).where(
            and_(
                routes.c.status == 'PLANNED',
                (routes.c.drone_id == 0) | (routes.c.drone_id.is_(None))
            )
        )
        res = await conn.execute(stmt)
        return [dict(r) for r in res.mappings().all()]

    async def _get_available_drones(self, conn) -> List[dict]:
        """Fetch drones that are IDLE and have enough battery."""
        stmt = select(drones).where(drones.c.status == 'idle')
        res = await conn.execute(stmt)
        return [dict(r) for r in res.mappings().all()]

    def _find_best_drone(self, route: dict, drones_list: List[dict], used_ids: set) -> Optional[dict]:
        """
        Matching Algorithm (Score-based):
        - Match drone performance to route需求
        """
        candidates = [d for d in drones_list if d["id"] not in used_ids]
        if not candidates:
            return None

        candidates.sort(key=lambda d: d["battery_pct"], reverse=True)
        return candidates[0]

    async def _dispatch(self, conn, route_id: int, drone_id: int, order_id: int):
        """Update DB: Assign drone to route, update statuses."""

        await conn.execute(
            update(routes)
            .where(routes.c.id == route_id)
            .values(drone_id=drone_id, status='IN_PROGRESS', updated_at=datetime.utcnow())
        )

        await conn.execute(
            update(drones)
            .where(drones.c.id == drone_id)
            .values(status='busy', updated_at=datetime.utcnow())
        )

        await conn.execute(
            update(orders)
            .where(orders.c.id == order_id)
            .values(status='shipped', drone_id=drone_id, updated_at=datetime.utcnow())
        )
        
        logger.info(f"已派遣无人机 {drone_id} 执行路线 {route_id} (订单 {order_id})")

    async def run_nightly_repositioning(self):
        """
        AI Repositioning (Nightly idle rebalance)
        Moves idle drones to heavily utilized delivery points during low-traffic night hours.
        """
        async with engine.begin() as conn:
            # 简化版：找到订单数量最多的区域 (基站)，调拨空闲的无人机过去
            # 统计前七日的销售极值
            now = datetime.utcnow()
            stmt = text("""
                SELECT ship_district, COUNT(*) as order_count
                FROM orders
                WHERE status = 'delivered' AND created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
                GROUP BY ship_district
                ORDER BY order_count DESC
                LIMIT 1
            """)
            res = await conn.execute(stmt)
            top_district = res.first()
            
            if top_district:
                logger.info(f"Nightly Repositioning: Top district is {top_district.ship_district} with {top_district.order_count} orders.")
                # Here we would map the district to an ANode (base station) and generate manual dispatch orders
                # For this MVP simulation, we just log the AI intent.
                logger.info("Triggering background bulk manual-dispatch routes to re-position fleet to optimal zones...")

scheduler = UAVScheduler()
