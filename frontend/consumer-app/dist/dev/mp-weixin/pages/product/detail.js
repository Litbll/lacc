"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const stores_cart = require("../../stores/cart.js");
const stores_user = require("../../stores/user.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "detail",
  setup(__props) {
    const cartStore = stores_cart.useCartStore();
    const userStore = stores_user.useUserStore();
    const product = common_vendor.ref(null);
    const reviews = common_vendor.ref([]);
    const productId = common_vendor.ref(0);
    const statusBarHeight = common_vendor.ref(44);
    const avatarColors = ["#E0F2FE", "#FFEDD5", "#DCFCE7", "#FEE2E2"];
    const cartCount = common_vendor.computed(() => cartStore.totalCount);
    common_vendor.onLoad((query) => {
      productId.value = Number((query == null ? void 0 : query.id) || 0);
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      loadProduct();
    });
    async function loadProduct() {
      try {
        const res = await utils_request.request({ url: `/products/${productId.value}` });
        product.value = res == null ? void 0 : res.data;
        try {
          const rRes = await utils_request.request({ url: `/feedback/public?product_id=${productId.value}&limit=3`, showError: false });
          reviews.value = (rRes == null ? void 0 : rRes.data) || [];
        } catch {
          reviews.value = [];
        }
      } catch {
        common_vendor.index.showToast({ title: "商品不存在", icon: "none" });
      }
    }
    async function addToCart() {
      if (!product.value || product.value.stock <= 0)
        return;
      if (!userStore.requireLogin())
        return;
      try {
        await cartStore.addToCart(product.value.id);
        common_vendor.index.showToast({ title: "已加入购物车", icon: "success" });
      } catch (err) {
        common_vendor.index.showToast({ title: "操作失败", icon: "none" });
      }
    }
    function buyNow() {
      if (!product.value || product.value.stock <= 0)
        return;
      if (!userStore.requireLogin())
        return;
      cartStore.addToCart(product.value.id).then(() => {
        common_vendor.index.switchTab({ url: "/pages/cart/cart" });
      });
    }
    function goCart() {
      common_vendor.index.switchTab({ url: "/pages/cart/cart" });
    }
    function goBack() {
      common_vendor.index.navigateBack();
    }
    function formatDate(d) {
      return d ? d.substring(0, 10) : "";
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: product.value
      }, product.value ? common_vendor.e({
        b: common_vendor.o(goBack, "f2"),
        c: statusBarHeight.value + "px",
        d: product.value.image_url || "/static/placeholder.png",
        e: product.value.stock <= 0
      }, product.value.stock <= 0 ? {} : {}, {
        f: common_vendor.t(Math.floor(product.value.price)),
        g: common_vendor.t((product.value.price % 1).toFixed(2).split(".")[1] || "00"),
        h: common_vendor.t(product.value.rating.toFixed(1)),
        i: common_vendor.t(product.value.sales),
        j: common_vendor.t(product.value.name),
        k: common_vendor.t(product.value.stock > 0 ? product.value.stock + " 件" : "售罄"),
        l: common_vendor.t(product.value.cold_chain_type === "cold" ? "标准冷藏" : "深冻存储"),
        m: common_vendor.t(product.value.description || "精选货源，产地直供，确保每一份极致新鲜。"),
        n: reviews.value.length
      }, reviews.value.length ? {
        o: common_vendor.t(reviews.value.length),
        p: common_vendor.f(reviews.value, (r, idx, i0) => {
          var _a;
          return {
            a: common_vendor.t(((_a = r.user_name) == null ? void 0 : _a[0]) || "U"),
            b: avatarColors[idx % 4],
            c: common_vendor.t(r.user_name || "匿名用户"),
            d: common_vendor.f(5, (n, k1, i1) => {
              return {
                a: n,
                b: n <= r.rating ? 1 : ""
              };
            }),
            e: common_vendor.t(formatDate(r.created_at)),
            f: common_vendor.t(r.comment),
            g: r.id
          };
        })
      } : {}, {
        q: cartCount.value > 0
      }, cartCount.value > 0 ? {
        r: common_vendor.t(cartCount.value)
      } : {}, {
        s: common_vendor.o(goCart, "5b"),
        t: product.value.stock > 0
      }, product.value.stock > 0 ? {
        v: common_vendor.o(addToCart, "79")
      } : {}, {
        w: product.value.stock > 0
      }, product.value.stock > 0 ? {
        x: common_vendor.o(buyNow, "75")
      } : {}) : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-8216645a"]]);
wx.createPage(MiniProgramPage);
