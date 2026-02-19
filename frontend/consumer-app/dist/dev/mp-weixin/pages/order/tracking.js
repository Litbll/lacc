"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "tracking",
  setup(__props) {
    const orderId = common_vendor.ref(0);
    const tracking = common_vendor.ref({});
    let pollTimer = null;
    const statusText = common_vendor.computed(() => {
      if (tracking.value.status === "dispatched")
        return "正在配送中";
      if (tracking.value.status === "delivered")
        return "已送达";
      return "准备中";
    });
    const tempAnomaly = common_vendor.computed(() => {
      const t = tracking.value.temperature_c;
      if (t == null)
        return false;
      return t > 10 || t < -25;
    });
    const tempPercent = common_vendor.computed(() => {
      const t = tracking.value.temperature_c || 0;
      return Math.min(100, Math.max(0, (t + 25) / 40 * 100));
    });
    const timeline = common_vendor.computed(() => {
      const events = [];
      const d = tracking.value;
      if (d.created_at)
        events.push({ text: "✅ 订单已创建", time: formatTime(d.created_at) });
      if (d.paid_at)
        events.push({ text: "✅ 订单已支付", time: formatTime(d.paid_at) });
      if (d.dispatched_at)
        events.push({ text: "✅ 无人机已起飞", time: formatTime(d.dispatched_at) });
      if (d.status === "dispatched")
        events.push({ text: "🔄 正在配送中...", time: "进行中" });
      if (d.delivered_at)
        events.push({ text: "✅ 已送达", time: formatTime(d.delivered_at) });
      if (d.eta_minutes && d.status === "dispatched") {
        events.push({ text: `⬜ 预计 ${d.eta_minutes} 分钟后送达`, time: "" });
      }
      return events.reverse();
    });
    common_vendor.onLoad((query) => {
      orderId.value = Number((query == null ? void 0 : query.id) || 0);
      loadTracking();
      pollTimer = setInterval(loadTracking, 3e3);
    });
    common_vendor.onUnmounted(() => {
      if (pollTimer)
        clearInterval(pollTimer);
    });
    async function loadTracking() {
      try {
        const res = await utils_request.request({ url: `/orders/${orderId.value}/tracking`, showError: false });
        if (res == null ? void 0 : res.data)
          tracking.value = res.data;
      } catch {
      }
    }
    function formatTime(d) {
      return d ? d.substring(11, 16) : "";
    }
    return (_ctx, _cache) => {
      var _a, _b;
      return common_vendor.e({
        a: common_vendor.t(statusText.value),
        b: common_vendor.t(tracking.value.order_no || ""),
        c: tracking.value.eta_minutes
      }, tracking.value.eta_minutes ? {
        d: common_vendor.t(tracking.value.eta_minutes)
      } : {}, {
        e: common_vendor.t(((_a = tracking.value.temperature_c) == null ? void 0 : _a.toFixed(1)) || "--"),
        f: tempAnomaly.value ? 1 : "",
        g: common_vendor.t(tracking.value.speed_mps ? (tracking.value.speed_mps * 3.6).toFixed(0) : "--"),
        h: common_vendor.t(((_b = tracking.value.altitude_m) == null ? void 0 : _b.toFixed(0)) || "--"),
        i: common_vendor.t(tracking.value.battery_pct || "--"),
        j: (tracking.value.battery_pct || 0) < 20 ? 1 : "",
        k: tracking.value.temperature_c != null
      }, tracking.value.temperature_c != null ? {
        l: tempPercent.value + "%",
        m: common_vendor.n(tempAnomaly.value ? "temp-danger" : "temp-normal"),
        n: common_vendor.t(tempAnomaly.value ? "⚠️ 温度异常" : "✅ 温度正常")
      } : {}, {
        o: common_vendor.f(timeline.value, (event, index, i0) => {
          return common_vendor.e({
            a: index === 0 ? 1 : "",
            b: index < timeline.value.length - 1
          }, index < timeline.value.length - 1 ? {} : {}, {
            c: common_vendor.t(event.text),
            d: common_vendor.t(event.time),
            e: index
          });
        })
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-14610628"]]);
wx.createPage(MiniProgramPage);
