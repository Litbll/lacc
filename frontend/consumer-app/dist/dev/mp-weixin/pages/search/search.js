"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const limit = 20;
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "search",
  setup(__props) {
    const keyword = common_vendor.ref("");
    const searched = common_vendor.ref(false);
    const results = common_vendor.ref([]);
    const loading = common_vendor.ref(false);
    const noMore = common_vendor.ref(false);
    const currentSort = common_vendor.ref("");
    const offset = common_vendor.ref(0);
    const history = common_vendor.ref([]);
    const hotKeywords = common_vendor.ref([]);
    const statusBarHeight = common_vendor.ref(44);
    const sortOptions = [
      { label: "综合", value: "" },
      { label: "销量", value: "sales" },
      { label: "低价", value: "price_asc" },
      { label: "高价", value: "price_desc" }
    ];
    common_vendor.onMounted(() => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      history.value = JSON.parse(common_vendor.index.getStorageSync("search_history") || "[]");
      loadHot();
    });
    async function loadHot() {
      try {
        const res = await utils_request.request({ url: "/products/list?sort=sales&limit=8" });
        hotKeywords.value = ((res == null ? void 0 : res.data) || []).map((p) => p.name).slice(0, 8);
      } catch {
      }
    }
    const quickSearch = (kw) => {
      keyword.value = kw;
      doSearch();
    };
    async function doSearch() {
      if (!keyword.value.trim())
        return;
      searched.value = true;
      offset.value = 0;
      noMore.value = false;
      results.value = [];
      saveHistory(keyword.value.trim());
      await loadResults();
    }
    async function loadResults() {
      loading.value = true;
      try {
        let url = `/products/list?search=${encodeURIComponent(keyword.value)}&limit=${limit}&offset=${offset.value}`;
        if (currentSort.value) {
          if (currentSort.value === "price_asc")
            url += `&sort=price&order=asc`;
          else if (currentSort.value === "price_desc")
            url += `&sort=price&order=desc`;
          else
            url += `&sort=${currentSort.value}`;
        }
        const res = await utils_request.request({ url });
        const data = (res == null ? void 0 : res.data) || [];
        if (offset.value === 0)
          results.value = data;
        else
          results.value.push(...data);
        offset.value += data.length;
        noMore.value = data.length < limit;
      } catch {
      } finally {
        loading.value = false;
      }
    }
    function loadMore() {
      if (!noMore.value && !loading.value)
        loadResults();
    }
    function changeSort(s) {
      currentSort.value = s;
      offset.value = 0;
      noMore.value = false;
      results.value = [];
      loadResults();
    }
    function saveHistory(kw) {
      let h = history.value.filter((i) => i !== kw);
      h.unshift(kw);
      if (h.length > 12)
        h = h.slice(0, 12);
      history.value = h;
      common_vendor.index.setStorageSync("search_history", JSON.stringify(h));
    }
    function clearHistory() {
      history.value = [];
      common_vendor.index.removeStorageSync("search_history");
    }
    function goProduct(id) {
      common_vendor.index.navigateTo({ url: `/pages/product/detail?id=${id}` });
    }
    function goBack() {
      common_vendor.index.navigateBack();
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: common_vendor.o(doSearch, "65"),
        c: keyword.value,
        d: common_vendor.o(($event) => keyword.value = $event.detail.value, "5b"),
        e: keyword.value
      }, keyword.value ? {
        f: common_vendor.o(($event) => keyword.value = "", "56")
      } : {}, {
        g: common_vendor.o(goBack, "f1"),
        h: !searched.value
      }, !searched.value ? common_vendor.e({
        i: history.value.length
      }, history.value.length ? {
        j: common_vendor.o(clearHistory, "50"),
        k: common_vendor.f(history.value, (h, i, i0) => {
          return {
            a: common_vendor.t(h),
            b: i,
            c: common_vendor.o(($event) => quickSearch(h), i)
          };
        })
      } : {}, {
        l: common_vendor.f(hotKeywords.value, (h, i, i0) => {
          return common_vendor.e({
            a: i < 3
          }, i < 3 ? {} : {}, {
            b: common_vendor.t(h),
            c: i,
            d: common_vendor.o(($event) => quickSearch(h), i)
          });
        })
      }) : common_vendor.e({
        m: common_vendor.f(sortOptions, (s, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(s.label),
            b: currentSort.value === s.value
          }, currentSort.value === s.value ? {} : {}, {
            c: s.value,
            d: currentSort.value === s.value ? 1 : "",
            e: common_vendor.o(($event) => changeSort(s.value), s.value)
          });
        }),
        n: common_vendor.f(results.value, (p, k0, i0) => {
          return common_vendor.e({
            a: p.image_url || "/static/placeholder.png",
            b: p.stock <= 5 && p.stock > 0
          }, p.stock <= 5 && p.stock > 0 ? {} : {}, {
            c: p.stock <= 0
          }, p.stock <= 0 ? {} : {}, {
            d: common_vendor.t(p.name),
            e: common_vendor.t(p.price.toFixed(2)),
            f: common_vendor.t(p.sales),
            g: p.id,
            h: common_vendor.o(($event) => goProduct(p.id), p.id)
          });
        }),
        o: !loading.value && !results.value.length
      }, !loading.value && !results.value.length ? {} : {}, {
        p: results.value.length
      }, results.value.length ? {
        q: common_vendor.t(noMore.value ? "— 已同步所有搜索结果 —" : "正在搜寻更多资源...")
      } : {}, {
        r: common_vendor.o(loadMore, "ae")
      }));
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-cdfa925e"]]);
wx.createPage(MiniProgramPage);
