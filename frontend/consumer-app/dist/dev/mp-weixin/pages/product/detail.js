"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const stores_cart = require("../../stores/cart.js");
const stores_user = require("../../stores/user.js");
const _sfc_defineComponent = common_vendor.defineComponent({
  __name: "detail",
  setup(__props) {
    const cartStore = stores_cart.useCartStore();
    const userStore = stores_user.useUserStore();
    const product = common_vendor.ref(null);
    const reviews = common_vendor.ref([]);
    const productId = common_vendor.ref(0);
    const statusBarHeight = common_vendor.ref(44);
    const parallaxOffset = common_vendor.ref(0);
    const activeStep = common_vendor.ref(0);
    const avatarColors = ["#E0F2FE", "#FFEDD5", "#DCFCE7", "#FEE2E2"];
    const cartCount = common_vendor.computed(() => cartStore.totalCount);
    common_vendor.onLoad((query) => {
      productId.value = Number((query == null ? void 0 : query.id) || 0);
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      loadProduct();
    });
    common_vendor.onPageScroll((e) => {
      parallaxOffset.value = e.scrollTop * 0.3;
    });
    common_vendor.onMounted(() => {
      setInterval(() => {
        activeStep.value = (activeStep.value + 1) % 3;
      }, 3e3);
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
        b: common_vendor.o(goBack, "0d"),
        c: statusBarHeight.value + "px",
        d: common_vendor.unref(utils_request.formatImageUrl)(product.value.image_url),
        e: `translateY(${parallaxOffset.value}px) scale(${1 + Math.abs(parallaxOffset.value) / 1e3})`,
        f: product.value.stock <= 0
      }, product.value.stock <= 0 ? {} : {}, {
        g: common_vendor.t(Math.floor(product.value.price)),
        h: common_vendor.t((product.value.price % 1).toFixed(2).split(".")[1] || "00"),
        i: common_vendor.t(product.value.rating.toFixed(1)),
        j: common_vendor.t(product.value.sales),
        k: common_vendor.t(product.value.name),
        l: activeStep.value >= 0 ? 1 : "",
        m: activeStep.value >= 1 ? 1 : "",
        n: activeStep.value === 1
      }, activeStep.value === 1 ? {} : {}, {
        o: activeStep.value >= 1 ? 1 : "",
        p: activeStep.value >= 2 ? 1 : "",
        q: activeStep.value >= 2 ? 1 : "",
        r: common_vendor.t(product.value.stock > 0 ? product.value.stock + " 件" : "售罄"),
        s: common_vendor.t(product.value.cold_chain_type === "cold" ? "标准冷藏" : "深冻存储"),
        t: common_vendor.t(product.value.description || "精选货源，产地直供，确保每一份极致新鲜。"),
        v: reviews.value.length
      }, reviews.value.length ? {
        w: common_vendor.t(reviews.value.length),
        x: common_vendor.f(reviews.value, (r, idx, i0) => {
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
        y: cartCount.value > 0
      }, cartCount.value > 0 ? {
        z: common_vendor.t(cartCount.value)
      } : {}, {
        A: common_vendor.o(goCart, "0a"),
        B: product.value.stock > 0
      }, product.value.stock > 0 ? {
        C: common_vendor.o(addToCart, "ea")
      } : {}, {
        D: product.value.stock > 0
      }, product.value.stock > 0 ? {
        E: common_vendor.o(buyNow, "fa")
      } : {}) : {});
    };
  }
});
_sfc_defineComponent.__runtimeHooks = 1;
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_defineComponent, [["__scopeId", "data-v-8216645a"]]);
wx.createPage(MiniProgramPage);
