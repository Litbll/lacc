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
    common_vendor.ref([]);
    const allProducts = common_vendor.ref([]);
    const hasCoupons = common_vendor.ref(false);
    const loading = common_vendor.ref(false);
    const refreshing = common_vendor.ref(false);
    const noMore = common_vendor.ref(false);
    const currentSort = common_vendor.ref("");
    const offset = common_vendor.ref(0);
    const sortOptions = [
      { label: "精选", value: "" },
      { label: "热销", value: "sales" },
      { label: "价格", value: "price" },
      { label: "好评", value: "rating" }
    ];
    common_vendor.index.getSystemInfo({ success: (i) => {
      statusBarHeight.value = i.statusBarHeight || 44;
    } });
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
          { id: 1, name: "春季鲜果节", description: "产地直供，极速送达" },
          { id: 2, name: "冷链极速达", description: "无人机配送，锁定新鲜" }
        ];
        if (userStore.isLoggedIn) {
          try {
            const cRes = await utils_request.request({ url: "/coupons/available", showError: false });
            hasCoupons.value = ((cRes == null ? void 0 : cRes.data) || []).length > 0;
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
    function changeSort(sort) {
      if (currentSort.value === sort)
        return;
      currentSort.value = sort;
      offset.value = 0;
      noMore.value = false;
      allProducts.value = [];
      loadData();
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
    function goCategory(code) {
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
    common_vendor.onMounted(loadData);
    common_vendor.onShow(loadData);
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: common_vendor.o(goSearch, "ae"),
        b: statusBarHeight.value + "px",
        c: campaigns.value.length
      }, campaigns.value.length ? {
        d: common_vendor.f(campaigns.value, (c, k0, i0) => {
          return {
            a: common_vendor.t(c.name),
            b: common_vendor.t(c.description || "限时优惠 · 极速送达"),
            c: c.id
          };
        })
      } : {}, {
        e: hasCoupons.value
      }, hasCoupons.value ? {
        f: common_vendor.o(goCoupons, "3e")
      } : {}, {
        g: common_vendor.o(($event) => goCategory(), "98"),
        h: common_vendor.o(($event) => goCategory(), "07"),
        i: common_vendor.o(($event) => goCategory(), "55"),
        j: common_vendor.o(($event) => goCategory(), "dc"),
        k: common_vendor.f(sortOptions, (s, k0, i0) => {
          return {
            a: common_vendor.t(s.label),
            b: s.value,
            c: currentSort.value === s.value ? 1 : "",
            d: common_vendor.o(($event) => changeSort(s.value), s.value)
          };
        }),
        l: common_vendor.f(allProducts.value, (p, k0, i0) => {
          var _a;
          return common_vendor.e({
            a: p.image_url || "/static/placeholder.png",
            b: p.cold_chain_type
          }, p.cold_chain_type ? {
            c: common_vendor.t(p.cold_chain_type === "cold" ? "❄️ 冷藏" : "🧊 冷冻")
          } : {}, {
            d: p.stock <= 0
          }, p.stock <= 0 ? {} : {}, {
            e: common_vendor.t(p.name),
            f: p.sales > 0
          }, p.sales > 0 ? {
            g: common_vendor.t(p.sales)
          } : {}, {
            h: common_vendor.t(((_a = p.rating) == null ? void 0 : _a.toFixed(1)) || "5.0"),
            i: common_vendor.t(Math.floor(p.price)),
            j: common_vendor.t((p.price % 1).toFixed(2).split(".")[1] || "00"),
            k: p.stock > 0
          }, p.stock > 0 ? {
            l: common_vendor.o(($event) => quickAdd(p), p.id)
          } : {}, {
            m: p.id,
            n: common_vendor.o(($event) => goProduct(p.id), p.id)
          });
        }),
        m: allProducts.value.length
      }, allProducts.value.length ? {
        n: common_vendor.t(noMore.value ? "— 已展示全部精选商品 —" : "正在探索更多...")
      } : {}, {
        o: !loading.value && !allProducts.value.length
      }, !loading.value && !allProducts.value.length ? {
        p: common_vendor.o(onRefresh, "23")
      } : {}, {
        q: statusBarHeight.value + 50 + "px",
        r: common_vendor.o(loadMore, "29"),
        s: refreshing.value,
        t: common_vendor.o(onRefresh, "db")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-83a5a03c"]]);
wx.createPage(MiniProgramPage);
