"use strict";
const common_vendor = require("../common/vendor.js");
const utils_request = require("../utils/request.js");
const stores_user = require("./user.js");
const useCartStore = common_vendor.defineStore("cart", () => {
  const items = common_vendor.ref([]);
  const loading = common_vendor.ref(false);
  const checkedItems = common_vendor.computed(() => items.value.filter((i) => i.checked && i.stock > 0));
  const totalPrice = common_vendor.computed(
    () => checkedItems.value.reduce((sum, i) => sum + i.unit_price * i.quantity, 0)
  );
  const totalCount = common_vendor.computed(() => items.value.length);
  const checkedCount = common_vendor.computed(() => checkedItems.value.length);
  const allChecked = common_vendor.computed(() => {
    const available = items.value.filter((i) => i.stock > 0);
    return available.length > 0 && available.every((i) => i.checked);
  });
  async function fetchCart() {
    var _a;
    loading.value = true;
    try {
      const res = await utils_request.request({ url: "/cart", showError: false });
      const serverItems = ((_a = res.data) == null ? void 0 : _a.items) || [];
      const saved = JSON.parse(common_vendor.index.getStorageSync("cart_checked") || "[]");
      items.value = serverItems.map((i) => ({
        product_id: i.product_id,
        name: i.name,
        image_url: i.image_url,
        stock: i.stock,
        quantity: i.quantity,
        unit_price: i.unit_price,
        checked: saved.length ? saved.includes(i.product_id) : i.stock > 0
      }));
    } catch {
    } finally {
      loading.value = false;
    }
  }
  async function addToCart(productId, quantity = 1) {
    var _a;
    const userStore = stores_user.useUserStore();
    if (!((_a = userStore.userInfo) == null ? void 0 : _a.id)) {
      common_vendor.index.navigateTo({ url: "/pages/login/login" });
      return;
    }
    await utils_request.request({
      url: "/cart/add",
      method: "POST",
      data: {
        user_id: userStore.userInfo.id,
        product_id: productId,
        quantity
      }
    });
    common_vendor.index.showToast({ title: "已加入购物车", icon: "success" });
  }
  async function updateQuantity(productId, quantity) {
    await utils_request.request({
      url: "/cart/update",
      method: "PUT",
      data: { product_id: productId, quantity }
    });
    const item = items.value.find((i) => i.product_id === productId);
    if (item)
      item.quantity = quantity;
  }
  async function removeItem(productId) {
    await utils_request.request({
      url: "/cart/remove",
      method: "DELETE",
      data: { product_id: productId }
    });
    items.value = items.value.filter((i) => i.product_id !== productId);
  }
  async function clearCart() {
    await utils_request.request({ url: "/cart/clear", method: "DELETE" });
    items.value = [];
  }
  function toggleCheck(productId) {
    const item = items.value.find((i) => i.product_id === productId);
    if (item && item.stock > 0) {
      item.checked = !item.checked;
      saveCheckedState();
    }
  }
  function toggleAll() {
    const available = items.value.filter((i) => i.stock > 0);
    const allC = available.every((i) => i.checked);
    available.forEach((i) => i.checked = !allC);
    saveCheckedState();
  }
  function saveCheckedState() {
    const ids = items.value.filter((i) => i.checked).map((i) => i.product_id);
    common_vendor.index.setStorageSync("cart_checked", JSON.stringify(ids));
  }
  return {
    items,
    loading,
    checkedItems,
    totalPrice,
    totalCount,
    checkedCount,
    allChecked,
    fetchCart,
    addToCart,
    updateQuantity,
    removeItem,
    clearCart,
    toggleCheck,
    toggleAll
  };
});
exports.useCartStore = useCartStore;
