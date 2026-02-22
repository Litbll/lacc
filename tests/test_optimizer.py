from datetime import datetime, timedelta
import time
import math

from app.services.advanced_route_planner import Point, NoFlyZone
from app.services.route_optimizer import (
    OrderTask,
    DroneUnit,
    BaseStation,
    optimizer,
    dynamic_modifier
)


def create_mock_data():
    base = BaseStation(point_id=1, pos=Point(36.65, 117.12), name="Central Base")
    
    # Create 5 drones
    drones = []
    for i in range(1, 6):
        drones.append(DroneUnit(
            drone_id=i, 
            battery_pct=100, 
            max_capacity_kg=15.0, 
            speed_mps=15.0, 
            current_pos=Point(36.65, 117.12)
        ))
        
    # Create 100 random tasks around base
    import random
    tasks = []
    for i in range(1, 101):
        lat_offset = (random.random() - 0.5) * 0.1
        lng_offset = (random.random() - 0.5) * 0.1
        weight = random.uniform(0.5, 3.0)
        tasks.append(OrderTask(
            order_id=i,
            dest=Point(36.65 + lat_offset, 117.12 + lng_offset),
            cargo_weight_kg=weight
        ))
        
    return base, drones, tasks


def test_gmm_clustering_speed():
    base, drones, tasks = create_mock_data()
    
    # Check GMM clustering speed alone
    start_time = time.time()
    gmm_solution = optimizer.clusterer.solve(tasks, drones)
    end_time = time.time()
    
    assert (end_time - start_time) < 2.0, f"GMM clustering took too long: {end_time - start_time} seconds"
    
    # Check full batch optimization which includes ALNS
    start_time = time.time()
    result = optimizer.optimize_batch(tasks, drones, base)
    end_time = time.time()
    
    # Assert time is under roughly 45 seconds (ALNS takes time with 200 iterations)
    assert (end_time - start_time) < 45.0, f"Full optimization took too long: {end_time - start_time} seconds"
    
    # Assert some tasks are planned
    assert result.statistics["planned_orders"] > 0
    assert len(result.routes) <= 5


def test_sla_cost_priority():
    base = BaseStation(point_id=1, pos=Point(36.65, 117.12), name="Central Base")
    drone = DroneUnit(
        drone_id=1, 
        battery_pct=100, 
        max_capacity_kg=10.0, 
        speed_mps=15.0, 
        current_pos=Point(36.65, 117.12)
    )
    
    # Create normal tasks and an urgent task near timeout
    now = datetime.utcnow()
    t1 = OrderTask(
        order_id=1,
        dest=Point(36.66, 117.13),  # normal
        cargo_weight_kg=2.0
    )
    t2 = OrderTask(
        order_id=2,
        dest=Point(36.65, 117.12), # slightly different pos
        cargo_weight_kg=1.0,
        cold_chain_type="frozen",
        priority="urgent",
        time_window_end=now + timedelta(minutes=2) # Will penalize heavily if late
    )
    t3 = OrderTask(
        order_id=3,
        dest=Point(36.64, 117.11),  # normal
        cargo_weight_kg=1.0
    )
    
    # The ALNS optimizer uses C_penalty. The urgent task is very close to timeout,
    # so placing it later will cause >5m timeout penalty (very huge), it should naturally
    # be placed at the start of the sequence.
    result = optimizer.optimize_batch([t1, t2, t3], [drone], base)
    
    if len(result.routes) == 1:
        seq = result.routes[0].order_sequence
        assert 2 in seq # Urgent task planned
        # Usually it should be at index 0 because it's urgent
        assert seq[0] == 2, f"Sequence is {seq}, urgent task 2 was not prioritized!"


def test_dynamic_address_modification_soc_reject():
    base = BaseStation(point_id=1, pos=Point(36.65, 117.12), name="Central Base")
    drone = DroneUnit(
        drone_id=1, 
        battery_pct=50,  # Low battery
        max_capacity_kg=10.0, 
        speed_mps=15.0, 
        current_pos=Point(36.65, 117.12)
    )
    
    t1 = OrderTask(
        order_id=1,
        dest=Point(36.66, 117.13),
        cargo_weight_kg=2.0
    )
    
    current_tasks = [t1]
    
    # Modify t1 to an address that is extremely far away (SOC reject)
    # E.g. 1 degree offset is ~111km
    far_dest = Point(37.65, 117.13)
    
    success = dynamic_modifier.handle_address_modification(
        drone=drone,
        current_tasks=current_tasks,
        modified_task=t1,
        new_dest=far_dest,
        base=base,
        no_fly_zones=[],
        config={}
    )
    
    # Expected to be None due to battery shortage (SOC reject)
    assert success is None

def test_dynamic_address_modification_accept():
    base = BaseStation(point_id=1, pos=Point(36.65, 117.12), name="Central Base")
    drone = DroneUnit(
        drone_id=1, 
        battery_pct=100,  # Full battery
        max_capacity_kg=10.0, 
        speed_mps=15.0, 
        current_pos=Point(36.65, 117.12)
    )
    
    t1 = OrderTask(
        order_id=1,
        dest=Point(36.66, 117.13),
        cargo_weight_kg=2.0
    )
    
    current_tasks = [t1]
    
    # Modification is very close, thus it shouldn't reject
    near_dest = Point(36.661, 117.131)
    
    success = dynamic_modifier.handle_address_modification(
        drone=drone,
        current_tasks=current_tasks,
        modified_task=t1,
        new_dest=near_dest,
        base=base,
        no_fly_zones=[],
        config={}
    )
    
    assert success is not None
    assert success["feasible"] is True
    assert current_tasks[0].dest == near_dest

if __name__ == "__main__":
    print("Running test_gmm_clustering_speed...")
    test_gmm_clustering_speed()
    print("Running test_sla_cost_priority...")
    test_sla_cost_priority()
    print("Running test_dynamic_address_modification_soc_reject...")
    test_dynamic_address_modification_soc_reject()
    print("Running test_dynamic_address_modification_accept...")
    test_dynamic_address_modification_accept()
    print("All tests passed!")

