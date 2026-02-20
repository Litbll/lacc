package com.lacc.inventoryservice.api;

import com.baomidou.mybatisplus.core.metadata.IPage;
import com.lacc.inventoryservice.dto.InventoryDto;
import com.lacc.inventoryservice.service.InventoryService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/v1/inventory")
@RequiredArgsConstructor
public class InventoryController {

    private final InventoryService inventoryService;

    @GetMapping("/products")
    public ResponseEntity<List<InventoryDto.ProductResponse>> getAllProducts(
            @RequestParam(required = false) String category) {
        if (category != null) {
            return ResponseEntity.ok(inventoryService.getProductsByCategory(category));
        }
        return ResponseEntity.ok(inventoryService.getAllProducts());
    }

    @GetMapping("/products/promotions")
    public ResponseEntity<List<InventoryDto.ProductResponse>> getPromotionalProducts() {
        return ResponseEntity.ok(inventoryService.getPromotionalProducts());
    }

    @GetMapping("/products/{id}")
    public ResponseEntity<InventoryDto.ProductResponse> getProduct(@PathVariable Long id) {
        return ResponseEntity.ok(inventoryService.getProductDetails(id));
    }

    @PostMapping("/deduct")
    public ResponseEntity<Void> deductStock(@RequestBody InventoryDto.StockDeductRequest request) {
        inventoryService.deductStock(request);
        return ResponseEntity.ok().build();
    }

    @PostMapping("/inbound")
    public ResponseEntity<Void> inbound(@RequestBody InventoryDto.InboundRequest request) {
        inventoryService.inbound(request);
        return ResponseEntity.ok().build();
    }

    @PostMapping("/outbound")
    public ResponseEntity<Void> outbound(@RequestBody InventoryDto.OutboundRequest request) {
        inventoryService.outbound(request);
        return ResponseEntity.ok().build();
    }

    @PostMapping("/reserve")
    public ResponseEntity<Void> reserve(@RequestBody InventoryDto.ReserveRequest request) {
        inventoryService.reserve(request);
        return ResponseEntity.ok().build();
    }

    @PostMapping("/release")
    public ResponseEntity<Void> release(@RequestBody InventoryDto.ReleaseRequest request) {
        inventoryService.release(request);
        return ResponseEntity.ok().build();
    }

    @PostMapping("/adjust")
    public ResponseEntity<Void> adjust(@RequestBody InventoryDto.AdjustRequest request) {
        inventoryService.adjust(request);
        return ResponseEntity.ok().build();
    }

    @GetMapping("/products/categories")
    public ResponseEntity<List<InventoryDto.ProductCategoryResponse>> getCategories() {
        return ResponseEntity.ok(inventoryService.getCategories());
    }

    @GetMapping("/stock/{productId}")
    public ResponseEntity<Integer> getTotalStock(@PathVariable Long productId) {
        return ResponseEntity.ok(inventoryService.getTotalStock(productId));
    }

    @GetMapping("/point/{pointId}")
    public ResponseEntity<List<InventoryDto.InventoryResponse>> getInventoryByPoint(
            @PathVariable Integer pointId) {
        return ResponseEntity.ok(inventoryService.getInventoryByPoint(pointId));
    }

    @GetMapping("/flows")
    public ResponseEntity<IPage<InventoryDto.FlowResponse>> getFlows(
            @RequestParam(required = false) Integer deliveryPointId,
            @RequestParam(required = false) Long productId,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size) {
        return ResponseEntity.ok(inventoryService.getFlows(deliveryPointId, productId, page, size));
    }
}
