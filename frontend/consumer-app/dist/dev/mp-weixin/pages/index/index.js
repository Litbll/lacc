"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const stores_cart = require("../../stores/cart.js");
const stores_user = require("../../stores/user.js");
const limit = 10;
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "index",
  setup(__props) {
    const cartStore = stores_cart.useCartStore();
    const userStore = stores_user.useUserStore();
    const statusBarHeight = common_vendor.ref(44);
    const campaigns = common_vendor.ref([]);
    const allProducts = common_vendor.ref([]);
    const hasCoupons = common_vendor.ref(false);
    const loading = common_vendor.ref(false);
    const refreshing = common_vendor.ref(false);
    const noMore = common_vendor.ref(false);
    const currentSort = common_vendor.ref("");
    const offset = common_vendor.ref(0);
    const navOpacity = common_vendor.ref(0);
    common_vendor.index.getSystemInfo({ success: (i) => {
      statusBarHeight.value = i.statusBarHeight || 44;
    } });
    function onScroll(e) {
      const scrollTop = e.detail.scrollTop;
      let opacity = scrollTop / 100;
      if (opacity > 1)
        opacity = 1;
      navOpacity.value = opacity;
    }
    async function loadData() {
      if (loading.value)
        return;
      loading.value = true;
      try {
        const prodRes = await utils_request.request({
          url: `/products/list?limit=${limit}&offset=0${currentSort.value ? "&sort=" + currentSort.value : ""}`,
          showError: false
        });
        allProducts.value = (prodRes == null ? void 0 : prodRes.data) || [];
        offset.value = allProducts.value.length;
        noMore.value = allProducts.value.length < limit;
        campaigns.value = [
          { id: 1, name: "春季鲜果节", description: "产地直供 · 极速送达", image: "" },
          { id: 2, name: "医疗冷链专线", description: "温控甚至 · 极速响应", image: "" }
        ];
        if (userStore.isLoggedIn) {
          try {
            const cRes = await utils_request.request({ url: "/coupons/available", showError: false });
            hasCoupons.value = ((cRes == null ? void 0 : cRes.data) || []).length > 0;
            userStore.fetchUserInfo();
          } catch {
            hasCoupons.value = false;
          }
        }
      } catch (err) {
        console.error("Load Error:", err);
      } finally {
        loading.value = false;
        refreshing.value = false;
      }
    }
    async function loadMore() {
      if (noMore.value || loading.value)
        return;
      loading.value = true;
      try {
        const res = await utils_request.request({
          url: `/products/list?limit=${limit}&offset=${offset.value}${currentSort.value ? "&sort=" + currentSort.value : ""}`,
          showError: false
        });
        const newItems = (res == null ? void 0 : res.data) || [];
        allProducts.value.push(...newItems);
        offset.value += newItems.length;
        if (newItems.length < limit)
          noMore.value = true;
      } catch {
      } finally {
        loading.value = false;
      }
    }
    function onRefresh() {
      refreshing.value = true;
      offset.value = 0;
      noMore.value = false;
      loadData();
    }
    async function quickAdd(product) {
      if (!userStore.requireLogin())
        return;
      try {
        await cartStore.addToCart(product.id);
        common_vendor.index.showToast({ title: "已加入购物车", icon: "success", duration: 800 });
      } catch {
        common_vendor.index.showToast({ title: "加入失败", icon: "none" });
      }
    }
    function goSearch() {
      common_vendor.index.navigateTo({ url: "/pages/search/search" });
    }
    function goCategory(type) {
      common_vendor.index.switchTab({ url: "/pages/category/category" });
    }
    function goProduct(id) {
      common_vendor.index.navigateTo({ url: `/pages/product/detail?id=${id}` });
    }
    function goCoupons() {
      if (!userStore.requireLogin())
        return;
      common_vendor.index.navigateTo({ url: "/pages/coupon/list" });
    }
    function goOrders() {
      if (!userStore.requireLogin())
        return;
      common_vendor.index.switchTab({ url: "/pages/order/list" });
    }
    function handleUserAction() {
      if (userStore.isLoggedIn) {
        common_vendor.index.switchTab({ url: "/pages/user/user" });
      } else {
        common_vendor.index.navigateTo({ url: "/pages/login/login" });
      }
    }
    common_vendor.onMounted(loadData);
    common_vendor.onShow(loadData);
    return (_ctx, _cache) => {
      var _a;
      return common_vendor.e({
        a: common_vendor.o(goSearch, "ea"),
        b: statusBarHeight.value + "px",
        c: navOpacity.value,
        d: common_vendor.f(campaigns.value, (item, index, i0) => {
          return {
            a: item.image || "/static/placeholder.png",
            b: index
          };
        }),
        e: common_vendor.t(common_vendor.unref(userStore).isLoggedIn ? ((_a = common_vendor.unref(userStore).userInfo) == null ? void 0 : _a.name) || "用户" : "欢迎体验低空配送"),
        f: common_vendor.unref(userStore).isLoggedIn
      }, common_vendor.unref(userStore).isLoggedIn ? {} : {}, {
        g: common_vendor.t(common_vendor.unref(userStore).isLoggedIn ? "个人中心" : "立即登录"),
        h: common_vendor.o(handleUserAction, "09"),
        i: common_vendor.o(($event) => goCategory(), "59"),
        j: common_vendor.o(goOrders, "4a"),
        k: !common_vendor.unref(userStore).isLoggedIn || hasCoupons.value
      }, !common_vendor.unref(userStore).isLoggedIn || hasCoupons.value ? {
        l: common_vendor.o(goCoupons, "29")
      } : {}, {
        m: common_vendor.f(allProducts.value, (p, k0, i0) => {
          return common_vendor.e({
            a: p.image_url || "/static/placeholder.png",
            b: p.cold_chain_type
          }, p.cold_chain_type ? {
            c: common_vendor.t(p.cold_chain_type === "cold" ? "❄️ 冷藏" : "🧊 冷冻")
          } : {}, {
            d: p.stock <= 0
          }, p.stock <= 0 ? {} : {}, {
            e: common_vendor.t(p.name),
            f: common_vendor.t(p.price),
            g: p.stock > 0
          }, p.stock > 0 ? {
            h: common_vendor.o(($event) => quickAdd(p), p.id)
          } : {}, {
            i: p.id,
            j: common_vendor.o(($event) => goProduct(p.id), p.id)
          });
        }),
        n: loading.value
      }, loading.value ? {} : {}, {
        o: common_vendor.o(onScroll, "d6"),
        p: common_vendor.o(loadMore, "33"),
        q: refreshing.value,
        r: common_vendor.o(onRefresh, "82")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-83a5a03c"]]);
wx.createPage(MiniProgramPage);
