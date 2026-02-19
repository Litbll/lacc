"use strict";
Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });
const common_vendor = require("./common/vendor.js");
const stores_user = require("./stores/user.js");
if (!Math) {
  "./pages/index/index.js";
  "./pages/category/category.js";
  "./pages/cart/cart.js";
  "./pages/user/user.js";
  "./pages/login/login.js";
  "./pages/register/register.js";
  "./pages/product/detail.js";
  "./pages/search/search.js";
  "./pages/order/confirm.js";
  "./pages/order/list.js";
  "./pages/order/detail.js";
  "./pages/order/tracking.js";
  "./pages/address/list.js";
  "./pages/address/edit.js";
  "./pages/coupon/list.js";
  "./pages/member/index.js";
}
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "App",
  setup(__props) {
    common_vendor.onLaunch(() => {
      const userStore = stores_user.useUserStore();
      userStore.loadFromStorage();
    });
    return () => {
    };
  }
});
function createApp() {
  const app = common_vendor.createSSRApp(_sfc_main);
  const pinia = common_vendor.createPinia();
  app.use(pinia);
  return { app };
}
createApp().app.mount("#app");
exports.createApp = createApp;
