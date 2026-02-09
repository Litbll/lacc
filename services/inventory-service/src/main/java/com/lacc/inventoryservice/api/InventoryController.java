package com.lacc.inventoryservice.api;

import com.lacc.inventoryservice.dto.InventoryDto;
import com.lacc.inventoryservice.service.InventoryService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.ArrayList;
import java.util.Arrays;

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

    @GetMapping("/products/categories")
    public ResponseEntity<List<InventoryDto.ProductCategoryResponse>> getCategories() {
        List<InventoryDto.ProductCategoryResponse> categories = Arrays.asList(
                new InventoryDto.ProductCategoryResponse("fruit", "水果"),
                new InventoryDto.ProductCategoryResponse("seafood", "海鲜"),
                new InventoryDto.ProductCategoryResponse("dairy", "乳制品"),
                new InventoryDto.ProductCategoryResponse("meat", "肉类"));
        return ResponseEntity.ok(categories);
    }
}
