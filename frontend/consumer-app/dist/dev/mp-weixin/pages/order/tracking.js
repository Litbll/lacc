"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "tracking",
  setup(__props) {
    const orderId = common_vendor.ref(0);
    const tracking = common_vendor.ref({});
    let pollTimer = null;
    let wsTask = null;
    const showDeliveryModal = common_vendor.ref(false);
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
    function connectWebSocket() {
      let host = "localhost:8000";
      if (typeof window !== "undefined" && window.location && window.location.host) {
        if (!window.location.host.includes(":5173") && !window.location.host.includes(":8080")) {
          host = window.location.host;
        }
      }
      const protocol = typeof window !== "undefined" && window.location.protocol === "https:" ? "wss:" : "ws:";
      const wsUrl = `${protocol}//${host}/ws/orders/${orderId.value}`;
      wsTask = common_vendor.index.connectSocket({
        url: wsUrl,
        success: () => console.log("WS connected to tracking")
      });
      const onMsg = (res) => {
        try {
          const msg = JSON.parse(res.data);
          if (msg.type === "tracking_update") {
            const telemetry = msg.telemetry;
            if (tracking.value) {
              tracking.value.temperature_c = telemetry.temperature_c;
              tracking.value.humidity_pct = telemetry.humidity_pct;
              tracking.value.speed_mps = telemetry.speed_mps;
              tracking.value.altitude_m = telemetry.altitude_m;
              tracking.value.battery_pct = telemetry.battery_pct;
            }
          } else if (msg.type === "status_update") {
            if (tracking.value)
              tracking.value.status = msg.status;
            if (msg.status === "delivered") {
              if (tracking.value)
                tracking.value.proof_photo_url = msg.proof_photo_url;
              showDeliveryModal.value = true;
              common_vendor.index.vibrateLong && common_vendor.index.vibrateLong({ success: () => {
              } });
            }
          }
        } catch (e) {
        }
      };
      if (wsTask && wsTask.onMessage) {
        wsTask.onMessage(onMsg);
      } else {
        common_vendor.index.onSocketMessage(onMsg);
      }
    }
    common_vendor.onLoad((query) => {
      orderId.value = Number((query == null ? void 0 : query.id) || 0);
      loadTracking();
      pollTimer = setInterval(loadTracking, 3e3);
      connectWebSocket();
    });
    common_vendor.onUnmounted(() => {
      if (pollTimer)
        clearInterval(pollTimer);
      if (wsTask && wsTask.close)
        wsTask.close();
      else if (wsTask)
        common_vendor.index.closeSocket();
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
        g: common_vendor.t(tracking.value.humidity_pct || "--"),
        h: common_vendor.t(tracking.value.speed_mps ? (tracking.value.speed_mps * 3.6).toFixed(0) : "--"),
        i: common_vendor.t(((_b = tracking.value.altitude_m) == null ? void 0 : _b.toFixed(0)) || "--"),
        j: common_vendor.t(tracking.value.battery_pct || "--"),
        k: (tracking.value.battery_pct || 0) < 20 ? 1 : "",
        l: tracking.value.temperature_c != null
      }, tracking.value.temperature_c != null ? {
        m: tempPercent.value + "%",
        n: common_vendor.n(tempAnomaly.value ? "temp-danger" : "temp-normal"),
        o: common_vendor.t(tempAnomaly.value ? "⚠️ 温度异常" : "✅ 温度正常")
      } : {}, {
        p: common_vendor.f(timeline.value, (event, index, i0) => {
          return common_vendor.e({
            a: index === 0 ? 1 : "",
            b: index < timeline.value.length - 1
          }, index < timeline.value.length - 1 ? {} : {}, {
            c: common_vendor.t(event.text),
            d: common_vendor.t(event.time),
            e: index
          });
        }),
        q: showDeliveryModal.value
      }, showDeliveryModal.value ? common_vendor.e({
        r: tracking.value.proof_photo_url
      }, tracking.value.proof_photo_url ? {
        s: tracking.value.proof_photo_url
      } : {}, {
        t: common_vendor.o(($event) => showDeliveryModal.value = false, "70"),
        v: common_vendor.o(() => {
        }, "3f"),
        w: common_vendor.o(($event) => showDeliveryModal.value = false, "f4")
      }) : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-14610628"]]);
wx.createPage(MiniProgramPage);
