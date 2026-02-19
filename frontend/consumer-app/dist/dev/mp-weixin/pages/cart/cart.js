"use strict";
const common_vendor = require("../../common/vendor.js");
const stores_cart = require("../../stores/cart.js");
const stores_user = require("../../stores/user.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "cart",
  setup(__props) {
    const cartStore = stores_cart.useCartStore();
    const userStore = stores_user.useUserStore();
    const statusBarHeight = common_vendor.ref(44);
    common_vendor.onShow(() => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      if (userStore.isLoggedIn) {
        cartStore.fetchCart();
      }
    });
    async function decreaseQty(item) {
      if (item.quantity <= 1) {
        removeItem(item.product_id);
        return;
      }
      await cartStore.updateQuantity(item.product_id, item.quantity - 1);
    }
    async function increaseQty(item) {
      if (item.quantity >= item.stock) {
        common_vendor.index.showToast({ title: `库存有限`, icon: "none" });
        return;
      }
      await cartStore.updateQuantity(item.product_id, item.quantity + 1);
    }
    async function removeItem(productId) {
      common_vendor.index.showModal({
        title: "移除确认",
        content: "确定要将该商品从购物车中移除吗？",
        confirmColor: "#f43f5e",
        success: async (res) => {
          if (res.confirm) {
            await cartStore.removeItem(productId);
            common_vendor.index.showToast({ title: "已移除", icon: "success" });
          }
        }
      });
    }
    function goProduct(id) {
      common_vendor.index.navigateTo({ url: `/pages/product/detail?id=${id}` });
    }
    function goShopping() {
      common_vendor.index.switchTab({ url: "/pages/index/index" });
    }
    function goCheckout() {
      if (!cartStore.checkedCount)
        return;
      const items = cartStore.checkedItems.map((i) => ({
        product_id: i.product_id,
        name: i.name,
        image_url: i.image_url,
        quantity: i.quantity,
        unit_price: i.unit_price
      }));
      common_vendor.index.setStorageSync("checkout_items", JSON.stringify(items));
      common_vendor.index.navigateTo({ url: "/pages/order/confirm" });
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: !common_vendor.unref(cartStore).loading && !common_vendor.unref(cartStore).items.length
      }, !common_vendor.unref(cartStore).loading && !common_vendor.unref(cartStore).items.length ? {
        c: common_vendor.o(goShopping, "ee")
      } : {
        d: common_vendor.f(common_vendor.unref(cartStore).items, (item, k0, i0) => {
          return common_vendor.e({
            a: item.checked && item.stock > 0
          }, item.checked && item.stock > 0 ? {} : {}, {
            b: item.checked && item.stock > 0 ? 1 : "",
            c: common_vendor.o(($event) => common_vendor.unref(cartStore).toggleCheck(item.product_id), item.product_id),
            d: item.image_url || "/static/placeholder.png",
            e: item.stock <= 0
          }, item.stock <= 0 ? {} : {}, {
            f: common_vendor.o(($event) => goProduct(item.product_id), item.product_id),
            g: common_vendor.t(item.name),
            h: common_vendor.t(Math.floor(item.unit_price)),
            i: common_vendor.t((item.unit_price % 1).toFixed(2).split(".")[1] || "00"),
            j: item.stock > 0
          }, item.stock > 0 ? {
            k: common_vendor.o(($event) => decreaseQty(item), item.product_id),
            l: common_vendor.t(item.quantity),
            m: common_vendor.o(($event) => increaseQty(item), item.product_id)
          } : {}, {
            n: common_vendor.o(($event) => removeItem(item.product_id), item.product_id),
            o: item.product_id,
            p: item.stock <= 0 ? 1 : ""
          });
        })
      }, {
        e: common_vendor.unref(cartStore).items.length
      }, common_vendor.unref(cartStore).items.length ? common_vendor.e({
        f: common_vendor.unref(cartStore).allChecked
      }, common_vendor.unref(cartStore).allChecked ? {} : {}, {
        g: common_vendor.unref(cartStore).allChecked ? 1 : "",
        h: common_vendor.o(($event) => common_vendor.unref(cartStore).toggleAll(), "c1"),
        i: common_vendor.t(Math.floor(common_vendor.unref(cartStore).totalPrice)),
        j: common_vendor.t((common_vendor.unref(cartStore).totalPrice % 1).toFixed(2).split(".")[1] || "00"),
        k: common_vendor.t(common_vendor.unref(cartStore).checkedCount),
        l: common_vendor.unref(cartStore).checkedCount
      }, common_vendor.unref(cartStore).checkedCount ? {} : {}, {
        m: !common_vendor.unref(cartStore).checkedCount ? 1 : "",
        n: common_vendor.o(goCheckout, "88")
      }) : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-fb6ea9e5"]]);
wx.createPage(MiniProgramPage);
