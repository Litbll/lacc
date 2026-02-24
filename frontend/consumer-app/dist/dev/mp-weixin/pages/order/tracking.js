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
    const emojiMap = {
      created: "💸",
      paid: "📦",
      dispatched: "🚁",
      in_transit: "🚁",
      delivered: "🏠",
      confirmed: "🎉",
      cancelled: "⌛"
    };
    const statusEmoji = common_vendor.computed(() => {
      return emojiMap[tracking.value.status] || "🚁";
    });
    const statusText = common_vendor.computed(() => {
      if (["dispatched", "in_transit"].includes(tracking.value.status))
        return "正在全速配送中...";
      if (tracking.value.status === "delivered")
        return "货物已安全送达";
      if (tracking.value.status === "created")
        return "等待支付";
      if (tracking.value.status === "paid")
        return "云端调度备货中";
      if (tracking.value.status === "confirmed")
        return "交易已成功完成";
      return "订单准备中";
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
    function formatTimeParts(timeStr) {
      if (!timeStr)
        return { t: "", dt: "" };
      let formatted = timeStr;
      if (formatted && !formatted.endsWith("Z") && !formatted.includes("+")) {
        formatted += "Z";
      }
      const date = new Date(formatted);
      const isInvalid = isNaN(date.getTime());
      if (isInvalid)
        return { t: "", dt: "" };
      const m = (date.getMonth() + 1).toString().padStart(2, "0");
      const d = date.getDate().toString().padStart(2, "0");
      const hh = date.getHours().toString().padStart(2, "0");
      const mm = date.getMinutes().toString().padStart(2, "0");
      return { t: `${hh}:${mm}`, dt: `${m}/${d}` };
    }
    const timeline = common_vendor.computed(() => {
      const events = [];
      const d = tracking.value;
      function pushD(timeStr, title, desc, isActive = false) {
        const { t, dt } = formatTimeParts(timeStr);
        events.push({ time: t, date: dt, title, desc, isActive });
      }
      if (d.created_at)
        pushD(d.created_at, "订单已创建", "系统已确认您的配送请求", false);
      if (d.paid_at)
        pushD(d.paid_at, "支付已完成", "冷链中心自动接单", false);
      if (d.status === "paid" && !d.dispatched_at)
        pushD("", "分拣装箱中", "货物即将搭载无人机", true);
      if (d.dispatched_at)
        pushD(d.dispatched_at, "无人机已起飞", "正在全速飞往您的位置", ["dispatched", "in_transit"].includes(d.status));
      if (d.delivered_at)
        pushD(d.delivered_at, "已送达", "已安全降落至接收仓", d.status === "delivered");
      if (d.eta_minutes && ["dispatched", "in_transit"].includes(d.status)) {
        pushD("", `预计 ${d.eta_minutes} 分钟后送达`, "", false);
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
          tracking.value = Object.assign({}, tracking.value, res.data);
      } catch {
      }
    }
    return (_ctx, _cache) => {
      var _a, _b;
      return common_vendor.e({
        a: common_vendor.t(statusEmoji.value),
        b: tracking.value.status === "dispatched" || tracking.value.status === "in_transit" ? 1 : "",
        c: common_vendor.t(statusText.value),
        d: common_vendor.t(tracking.value.order_no || "--"),
        e: tracking.value.eta_minutes && (tracking.value.status === "dispatched" || tracking.value.status === "in_transit")
      }, tracking.value.eta_minutes && (tracking.value.status === "dispatched" || tracking.value.status === "in_transit") ? {
        f: common_vendor.t(tracking.value.eta_minutes)
      } : {}, {
        g: common_vendor.t(((_a = tracking.value.temperature_c) == null ? void 0 : _a.toFixed(1)) || "--"),
        h: tempAnomaly.value ? 1 : "",
        i: common_vendor.t(tracking.value.humidity_pct || "--"),
        j: common_vendor.t(tracking.value.speed_mps ? (tracking.value.speed_mps * 3.6).toFixed(0) : "--"),
        k: common_vendor.t(((_b = tracking.value.altitude_m) == null ? void 0 : _b.toFixed(0)) || "--"),
        l: (tracking.value.battery_pct || 0) + "%",
        m: (tracking.value.battery_pct || 0) < 20 ? 1 : "",
        n: common_vendor.t(tracking.value.battery_pct || "--"),
        o: (tracking.value.battery_pct || 0) < 20 ? 1 : "",
        p: tracking.value.temperature_c != null
      }, tracking.value.temperature_c != null ? {
        q: common_vendor.t(tempAnomaly.value ? "温度异常" : "温度正常"),
        r: common_vendor.n(tempAnomaly.value ? "danger" : "safe"),
        s: tempPercent.value + "%",
        t: common_vendor.n(tempAnomaly.value ? "bg-danger" : "bg-safe")
      } : {}, {
        v: common_vendor.f(timeline.value, (event, index, i0) => {
          return common_vendor.e({
            a: common_vendor.t(event.time),
            b: common_vendor.t(event.date),
            c: event.isActive
          }, event.isActive ? {} : {}, {
            d: index < timeline.value.length - 1
          }, index < timeline.value.length - 1 ? {} : {}, {
            e: common_vendor.t(event.title),
            f: event.desc
          }, event.desc ? {
            g: common_vendor.t(event.desc)
          } : {}, {
            h: index,
            i: event.isActive ? 1 : ""
          });
        }),
        w: showDeliveryModal.value
      }, showDeliveryModal.value ? common_vendor.e({
        x: tracking.value.proof_photo_url
      }, tracking.value.proof_photo_url ? {
        y: common_vendor.unref(utils_request.formatImageUrl)(tracking.value.proof_photo_url)
      } : {}, {
        z: common_vendor.o(($event) => showDeliveryModal.value = false, "c8"),
        A: common_vendor.o(() => {
        }, "5d"),
        B: common_vendor.o(($event) => showDeliveryModal.value = false, "58")
      }) : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-14610628"]]);
wx.createPage(MiniProgramPage);
