package com.lacc.inventoryservice.repository;

import com.lacc.inventoryservice.domain.DeliveryPointInventory;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface InventoryRepository extends JpaRepository<DeliveryPointInventory, Long> {
    Optional<DeliveryPointInventory> findByDeliveryPointIdAndProductId(Integer deliveryPointId, Long productId);
}
