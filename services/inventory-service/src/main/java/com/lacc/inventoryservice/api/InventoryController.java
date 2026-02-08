package com.lacc.inventoryservice.api;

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

    @GetMapping("/products/{id}")
    public ResponseEntity<InventoryDto.ProductResponse> getProduct(@PathVariable Long id) {
        return ResponseEntity.ok(inventoryService.getProductDetails(id));
    }

    @PostMapping("/deduct")
    public ResponseEntity<Void> deductStock(@RequestBody InventoryDto.StockDeductRequest request) {
        inventoryService.deductStock(request);
        return ResponseEntity.ok().build();
    }
}
