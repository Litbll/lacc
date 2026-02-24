"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const stores_cart = require("../../stores/cart.js");
const stores_user = require("../../stores/user.js");
const limit = 20;
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "category",
  setup(__props) {
    const cartStore = stores_cart.useCartStore();
    const userStore = stores_user.useUserStore();
    const categories = common_vendor.ref([]);
    const products = common_vendor.ref([]);
    const activeCat = common_vendor.ref("");
    const currentSort = common_vendor.ref("");
    const loading = common_vendor.ref(false);
    const refreshing = common_vendor.ref(false);
    const noMore = common_vendor.ref(false);
    const offset = common_vendor.ref(0);
    const sortOptions = [
      { label: "综合", value: "" },
      { label: "销量", value: "sales" },
      { label: "价格", value: "price" },
      { label: "评分", value: "rating" }
    ];
    common_vendor.onMounted(async () => {
      const pages = getCurrentPages();
      const page = pages[pages.length - 1];
      const options = page.options;
      try {
        const res = await utils_request.request({ url: "/products/categories" });
        const cats = (res == null ? void 0 : res.data) || [];
        categories.value = [
          { code: "promotion", name: " 🔥 促销商品" },
          ...cats
        ];
        if (options && options.type === "promotion") {
          selectCategory("promotion");
        } else if (categories.value.length > 1) {
          selectCategory(categories.value[1].code);
        }
      } catch (err) {
        console.error("Fetch categories failed", err);
      }
    });
    function selectCategory(code) {
      if (activeCat.value === code)
        return;
      activeCat.value = code;
      offset.value = 0;
      noMore.value = false;
      products.value = [];
      loadProducts();
    }
    async function loadProducts() {
      if (loading.value)
        return;
      loading.value = true;
      try {
        let url = activeCat.value === "promotion" ? "/products/promotions" : `/products/list?category=${activeCat.value}&limit=${limit}&offset=${offset.value}`;
        if (activeCat.value !== "promotion" && currentSort.value)
          url += `&sort=${currentSort.value}`;
        const res = await utils_request.request({ url });
        const data = (res == null ? void 0 : res.data) || [];
        if (offset.value === 0)
          products.value = data;
        else
          products.value.push(...data);
        offset.value += data.length;
        noMore.value = data.length < limit;
      } catch (err) {
        common_vendor.index.showToast({ title: "加载失败", icon: "none" });
      } finally {
        loading.value = false;
        refreshing.value = false;
      }
    }
    function loadMore() {
      if (!noMore.value && !loading.value)
        loadProducts();
    }
    function onRefresh() {
      refreshing.value = true;
      offset.value = 0;
      noMore.value = false;
      loadProducts();
    }
    function changeSort(s) {
      if (currentSort.value === s && s !== "price")
        return;
      currentSort.value = s;
      offset.value = 0;
      noMore.value = false;
      products.value = [];
      loadProducts();
    }
    async function quickAdd(p) {
      if (!userStore.requireLogin())
        return;
      try {
        await cartStore.addToCart(p.id);
        common_vendor.index.showToast({ title: "已加入购物车", icon: "success", duration: 800 });
      } catch (err) {
        common_vendor.index.showToast({ title: "加入失败", icon: "none" });
      }
    }
    function goProduct(id) {
      common_vendor.index.navigateTo({ url: `/pages/product/detail?id=${id}` });
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: common_vendor.f(categories.value, (cat, k0, i0) => {
          return {
            a: common_vendor.t(cat.name),
            b: cat.code,
            c: activeCat.value === cat.code ? 1 : "",
            d: common_vendor.o(($event) => selectCategory(cat.code), cat.code)
          };
        }),
        b: common_vendor.f(sortOptions, (s, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(s.label),
            b: s.value === "price" || s.value === "sales"
          }, s.value === "price" || s.value === "sales" ? {
            c: currentSort.value === s.value ? 1 : ""
          } : {}, {
            d: s.value,
            e: currentSort.value === s.value ? 1 : "",
            f: common_vendor.o(($event) => changeSort(s.value), s.value)
          });
        }),
        c: common_vendor.f(products.value, (p, k0, i0) => {
          var _a;
          return common_vendor.e({
            a: common_vendor.unref(utils_request.formatImageUrl)(p.image_url),
            b: p.stock <= 0
          }, p.stock <= 0 ? {} : {}, {
            c: p.cold_chain_type
          }, p.cold_chain_type ? common_vendor.e({
            d: p.cold_chain_type === "cold"
          }, p.cold_chain_type === "cold" ? {} : {}) : {}, {
            e: common_vendor.t(p.name),
            f: common_vendor.t(p.sales || 0),
            g: common_vendor.t(((_a = p.rating) == null ? void 0 : _a.toFixed(1)) || "5.0"),
            h: common_vendor.t(Math.floor(p.is_promotion ? p.promotion_price : p.price)),
            i: common_vendor.t(((p.is_promotion ? p.promotion_price : p.price) % 1).toFixed(2).split(".")[1] || "00"),
            j: p.is_promotion
          }, p.is_promotion ? {
            k: common_vendor.t(p.price)
          } : {}, {
            l: p.stock > 0
          }, p.stock > 0 ? {
            m: common_vendor.o(($event) => quickAdd(p), p.id)
          } : {}, {
            n: p.id,
            o: common_vendor.o(($event) => goProduct(p.id), p.id)
          });
        }),
        d: products.value.length
      }, products.value.length ? {
        e: common_vendor.t(noMore.value ? "— 已触达底线 —" : "正在努力加载...")
      } : {}, {
        f: !loading.value && !products.value.length
      }, !loading.value && !products.value.length ? {
        g: common_vendor.o(onRefresh, "1a")
      } : {}, {
        h: common_vendor.o(loadMore, "d7"),
        i: refreshing.value,
        j: common_vendor.o(onRefresh, "76")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-4046d630"]]);
wx.createPage(MiniProgramPage);
