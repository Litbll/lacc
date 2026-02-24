"use strict";
const common_vendor = require("../../common/vendor.js");
const common_assets = require("../../common/assets.js");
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
          { id: 1, image: "/static/banner1.png" },
          { id: 2, image: "/static/banner2.png" },
          { id: 3, image: "/static/banner3.png" },
          { id: 4, image: "/static/banner4.png" },
          { id: 5, image: "/static/banner5.png" }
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
      if (type === "promotion") {
        common_vendor.index.navigateTo({ url: "/pages/category/category?type=promotion" });
      } else {
        common_vendor.index.switchTab({ url: "/pages/category/category" });
      }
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
    common_vendor.onMounted(loadData);
    common_vendor.onShow(loadData);
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: common_assets._imports_0,
        b: common_vendor.o(goSearch, "95"),
        c: statusBarHeight.value + "px",
        d: navOpacity.value,
        e: common_vendor.f(campaigns.value, (item, index, i0) => {
          return {
            a: item.image || "/static/placeholder.png",
            b: index
          };
        }),
        f: common_vendor.o(($event) => goCategory(""), "f4"),
        g: common_vendor.o(goOrders, "3a"),
        h: common_vendor.o(($event) => goCategory("promotion"), "d6"),
        i: !common_vendor.unref(userStore).isLoggedIn || hasCoupons.value
      }, !common_vendor.unref(userStore).isLoggedIn || hasCoupons.value ? {
        j: common_vendor.o(goCoupons, "2d")
      } : {}, {
        k: common_vendor.f(allProducts.value, (p, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.unref(utils_request.formatImageUrl)(p.image_url),
            b: p.cold_chain_type
          }, p.cold_chain_type ? {
            c: common_vendor.t(p.cold_chain_type === "cold" ? "❄️ 冷藏" : "🧊 冷冻")
          } : {}, {
            d: p.stock <= 0
          }, p.stock <= 0 ? {} : {}, {
            e: common_vendor.t(p.name),
            f: common_vendor.t(p.sales || 0),
            g: common_vendor.t(p.price),
            h: p.stock > 0
          }, p.stock > 0 ? {
            i: common_vendor.o(($event) => quickAdd(p), p.id)
          } : {}, {
            j: p.id,
            k: common_vendor.o(($event) => goProduct(p.id), p.id)
          });
        }),
        l: loading.value
      }, loading.value ? {} : {}, {
        m: common_vendor.o(onScroll, "c6"),
        n: common_vendor.o(loadMore, "0a"),
        o: refreshing.value,
        p: common_vendor.o(onRefresh, "7f")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-83a5a03c"]]);
wx.createPage(MiniProgramPage);
