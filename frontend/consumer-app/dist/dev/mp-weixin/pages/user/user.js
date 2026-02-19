"use strict";
const common_vendor = require("../../common/vendor.js");
const stores_user = require("../../stores/user.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "user",
  setup(__props) {
    const userStore = stores_user.useUserStore();
    const statusBarHeight = common_vendor.ref(44);
    common_vendor.index.getSystemInfo({ success: (i) => {
      statusBarHeight.value = i.statusBarHeight || 44;
    } });
    const summary = common_vendor.ref({});
    const avatarLetter = common_vendor.computed(() => {
      var _a;
      const n = ((_a = userStore.userInfo) == null ? void 0 : _a.name) || "";
      return n ? n[0].toUpperCase() : "U";
    });
    const greetingText = common_vendor.computed(() => {
      const h = (/* @__PURE__ */ new Date()).getHours();
      if (h < 6)
        return "凌晨好";
      if (h < 12)
        return "晨间好";
      if (h < 14)
        return "午间好";
      if (h < 18)
        return "午后好";
      return "晚间好";
    });
    const memberLevel = common_vendor.computed(() => {
      const p = summary.value.points || 0;
      if (p >= 1e4)
        return { label: "钻石", style: "lvl-diamond", icon: "💎" };
      if (p >= 5e3)
        return { label: "白金", style: "lvl-gold", icon: "🥇" };
      if (p >= 1e3)
        return { label: "黄金", style: "lvl-silver", icon: "🥈" };
      return { label: "白银", style: "lvl-bronze", icon: "🥉" };
    });
    async function loadSummary() {
      var _a, _b, _c;
      if (!userStore.isLoggedIn)
        return;
      try {
        await userStore.fetchUserInfo();
        await userStore.fetchSummary();
        const s = userStore.summary || {};
        summary.value = {
          ...s,
          pending_payment: ((_a = s.order_counts) == null ? void 0 : _a.created) || 0,
          pending_shipment: ((_b = s.order_counts) == null ? void 0 : _b.paid) || 0,
          in_delivery: ((_c = s.order_counts) == null ? void 0 : _c.dispatched) || 0
        };
      } catch {
      }
    }
    function goLogin() {
      common_vendor.index.navigateTo({ url: "/pages/login/login" });
    }
    function goOrders(s) {
      if (!userStore.requireLogin())
        return;
      common_vendor.index.navigateTo({ url: `/pages/order/list?status=${s}` });
    }
    function goAddress() {
      if (!userStore.requireLogin())
        return;
      common_vendor.index.navigateTo({ url: "/pages/address/list" });
    }
    function goCoupons() {
      if (!userStore.requireLogin())
        return;
      common_vendor.index.navigateTo({ url: "/pages/coupon/list" });
    }
    function goMember() {
      if (!userStore.requireLogin())
        return;
      common_vendor.index.navigateTo({ url: "/pages/member/index" });
    }
    function handleLogout() {
      common_vendor.index.showModal({
        title: "确认",
        content: "登出您的会员账号？",
        confirmColor: "#f43f5e",
        success: (r) => {
          if (r.confirm) {
            userStore.logout();
            summary.value = {};
            common_vendor.index.showToast({ title: "已安全退出", icon: "none" });
          }
        }
      });
    }
    common_vendor.onShow(loadSummary);
    return (_ctx, _cache) => {
      var _a, _b;
      return common_vendor.e({
        a: common_vendor.unref(userStore).isLoggedIn
      }, common_vendor.unref(userStore).isLoggedIn ? {
        b: common_vendor.t(avatarLetter.value)
      } : {}, {
        c: common_vendor.unref(userStore).isLoggedIn
      }, common_vendor.unref(userStore).isLoggedIn ? {
        d: common_vendor.t(memberLevel.value.icon),
        e: common_vendor.n(memberLevel.value.style)
      } : {}, {
        f: common_vendor.unref(userStore).isLoggedIn
      }, common_vendor.unref(userStore).isLoggedIn ? {
        g: common_vendor.t(((_a = common_vendor.unref(userStore).userInfo) == null ? void 0 : _a.name) || "终端用户"),
        h: common_vendor.t(memberLevel.value.label),
        i: common_vendor.n(memberLevel.value.style),
        j: common_vendor.t(((_b = common_vendor.unref(userStore).userInfo) == null ? void 0 : _b.id) || "888"),
        k: common_vendor.t(greetingText.value)
      } : {
        l: common_vendor.o(goLogin, "99")
      }, {
        m: common_vendor.unref(userStore).isLoggedIn
      }, common_vendor.unref(userStore).isLoggedIn ? {
        n: common_vendor.t(summary.value.total_orders || 0),
        o: common_vendor.o(($event) => goOrders(""), "83"),
        p: common_vendor.t(summary.value.coupons || 0),
        q: common_vendor.o(goCoupons, "d5"),
        r: common_vendor.t(summary.value.points || 0),
        s: common_vendor.o(goMember, "8e"),
        t: common_vendor.t((summary.value.balance || 0).toFixed(1))
      } : {}, {
        v: statusBarHeight.value + 20 + "px",
        w: common_vendor.o(($event) => goOrders(""), "cc"),
        x: summary.value.pending_payment
      }, summary.value.pending_payment ? {} : {}, {
        y: common_vendor.o(($event) => goOrders("pending_payment"), "40"),
        z: summary.value.pending_shipment
      }, summary.value.pending_shipment ? {} : {}, {
        A: common_vendor.o(($event) => goOrders("pending_shipment"), "4f"),
        B: summary.value.in_delivery
      }, summary.value.in_delivery ? {} : {}, {
        C: common_vendor.o(($event) => goOrders("in_delivery"), "15"),
        D: common_vendor.o(($event) => goOrders("completed"), "02"),
        E: common_vendor.o(goAddress, "61"),
        F: common_vendor.o(goCoupons, "5c"),
        G: common_vendor.o(goMember, "71"),
        H: common_vendor.unref(userStore).isLoggedIn
      }, common_vendor.unref(userStore).isLoggedIn ? {
        I: common_vendor.o(handleLogout, "a7")
      } : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-99b0ba47"]]);
wx.createPage(MiniProgramPage);
