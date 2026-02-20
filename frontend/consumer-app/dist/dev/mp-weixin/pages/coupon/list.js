"use strict";
const common_vendor = require("../../common/vendor.js");
const common_assets = require("../../common/assets.js");
const utils_request = require("../../utils/request.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "list",
  setup(__props) {
    const tab = common_vendor.ref("available");
    const available = common_vendor.ref([]);
    const mine = common_vendor.ref([]);
    const mineStatus = common_vendor.ref("unused");
    const refreshing = common_vendor.ref(false);
    const statusBarHeight = common_vendor.ref(44);
    const isEmpty = common_vendor.computed(() => tab.value === "available" ? !available.value.length : !mine.value.length);
    common_vendor.onMounted(() => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      load();
    });
    async function load() {
      if (tab.value === "available")
        await loadAvailable();
      else
        await loadMine();
      refreshing.value = false;
    }
    function onRefresh() {
      refreshing.value = true;
      load();
    }
    async function loadAvailable() {
      try {
        const res = await utils_request.request({ url: "/coupons/available" });
        available.value = (res == null ? void 0 : res.data) || [];
      } catch {
      }
    }
    async function loadMine() {
      try {
        const res = await utils_request.request({ url: `/coupons/mine?status=${mineStatus.value}` });
        mine.value = (res == null ? void 0 : res.data) || [];
      } catch {
      }
    }
    function switchMain(t) {
      tab.value = t;
      load();
    }
    function switchMine(s) {
      mineStatus.value = s;
      loadMine();
    }
    function subTabText(s) {
      const m = { unused: "可使用", used: "已核销", expired: "已失效" };
      return m[s] || s;
    }
    async function claimCoupon(templateId) {
      try {
        await utils_request.request({ url: `/coupons/${templateId}/claim`, method: "POST" });
        common_vendor.index.showToast({ title: "收至卡包", icon: "success" });
        loadAvailable();
      } catch {
      }
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: tab.value === "available"
      }, tab.value === "available" ? {} : {}, {
        c: tab.value === "available" ? 1 : "",
        d: common_vendor.o(($event) => switchMain("available"), "97"),
        e: tab.value === "mine"
      }, tab.value === "mine" ? {} : {}, {
        f: tab.value === "mine" ? 1 : "",
        g: common_vendor.o(($event) => switchMain("mine"), "a6"),
        h: tab.value === "mine"
      }, tab.value === "mine" ? {
        i: common_vendor.f(["unused", "used", "expired"], (s, k0, i0) => {
          return {
            a: common_vendor.t(subTabText(s)),
            b: s,
            c: mineStatus.value === s ? 1 : "",
            d: common_vendor.o(($event) => switchMine(s), s)
          };
        })
      } : {}, {
        j: tab.value === "available"
      }, tab.value === "available" ? {
        k: common_vendor.f(available.value, (c, k0, i0) => {
          return {
            a: common_vendor.t(c.value),
            b: common_vendor.t(c.min_spend),
            c: common_vendor.t(c.name),
            d: common_vendor.t(c.end_at ? "截止 " + c.end_at.substring(0, 10) : "长期有效"),
            e: common_vendor.o(($event) => claimCoupon(c.id), c.id),
            f: c.id
          };
        })
      } : {}, {
        l: tab.value === "mine"
      }, tab.value === "mine" ? {
        m: common_vendor.f(mine.value, (c, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(c.value || c.coupon_value),
            b: common_vendor.t(c.min_spend || 0),
            c: common_vendor.t(c.name || c.coupon_name || "会员专属券"),
            d: common_vendor.t(c.expires_at ? "截止 " + c.expires_at.substring(0, 10) : "长期有效")
          }, mineStatus.value !== "unused" ? common_vendor.e({
            e: mineStatus.value === "used"
          }, mineStatus.value === "used" ? {
            f: common_assets._imports_0$1
          } : {}, {
            g: common_vendor.t(mineStatus.value === "used" ? "已使用" : "已过期")
          }) : {}, {
            h: c.id
          });
        }),
        n: mineStatus.value !== "unused",
        o: common_vendor.n(mineStatus.value)
      } : {}, {
        p: isEmpty.value
      }, isEmpty.value ? {} : {}, {
        q: refreshing.value,
        r: common_vendor.o(onRefresh, "50")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-a79d4467"]]);
wx.createPage(MiniProgramPage);
