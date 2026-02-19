"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "detail",
  setup(__props) {
    const order = common_vendor.ref(null);
    const tracking = common_vendor.ref(null);
    const orderId = common_vendor.ref(0);
    const paying = common_vendor.ref(false);
    const countdown = common_vendor.ref(0);
    const statusBarHeight = common_vendor.ref(44);
    let timer = null;
    let trackingTimer = null;
    const mapScale = common_vendor.ref(16);
    const mapCenter = common_vendor.ref({ lat: 39.909, lng: 116.397 });
    const markers = common_vendor.ref([]);
    const polylines = common_vendor.ref([]);
    const statusMap = {
      created: "待付款",
      paid: "云端备货",
      dispatched: "无人机飞行中",
      in_transit: "无人机飞行中",
      delivered: "已送达",
      confirmed: "交易完成",
      cancelled: "已关闭"
    };
    const emojiMap = {
      created: "💸",
      paid: "📦",
      dispatched: "🚁",
      in_transit: "🚁",
      delivered: "🏠",
      confirmed: "🎉",
      cancelled: "⌛"
    };
    const descMap = {
      created: "请尽快完成支付以锁定配送时段",
      paid: "商品正在进行航路规划与冷链装箱",
      dispatched: "无人机正在飞往您的配送位点",
      in_transit: "无人机正在飞往您的配送位点",
      delivered: "货物已降落至您的私有仓位，请取件",
      confirmed: "感谢使用低空冷链，期待再次为您服务",
      cancelled: "订单已关闭"
    };
    function statusText(s) {
      return statusMap[s] || s;
    }
    function statusEmoji(s) {
      return emojiMap[s] || "📦";
    }
    function statusDesc(s) {
      return descMap[s] || "";
    }
    const hasActions = common_vendor.computed(() => {
      return order.value && ["created", "dispatched", "in_transit", "delivered"].includes(order.value.status);
    });
    const tempClass = common_vendor.computed(() => {
      if (!tracking.value || !tracking.value.temperature_c)
        return "";
      return "green";
    });
    common_vendor.onLoad((query) => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      orderId.value = Number((query == null ? void 0 : query.id) || 0);
      loadOrder();
    });
    common_vendor.onUnmounted(() => {
      if (timer)
        clearInterval(timer);
      if (trackingTimer)
        clearInterval(trackingTimer);
    });
    async function loadOrder() {
      try {
        const res = await utils_request.request({ url: `/orders/me/${orderId.value}` });
        order.value = res == null ? void 0 : res.data;
        if (order.value.status === "created")
          startCountdown();
        if (["dispatched", "in_transit"].includes(order.value.status)) {
          startTracking();
        }
      } catch {
      }
    }
    function startTracking() {
      fetchTracking();
      if (!trackingTimer) {
        trackingTimer = setInterval(fetchTracking, 4e3);
      }
    }
    async function fetchTracking() {
      try {
        const res = await utils_request.request({ url: `/orders/${orderId.value}/tracking` });
        tracking.value = res.data;
        updateMapData();
      } catch (e) {
        console.error("Tracking fetch failed", e);
      }
    }
    function updateMapData() {
      const t = tracking.value;
      if (!t)
        return;
      if (t.drone) {
        mapCenter.value = { lat: t.drone.lat, lng: t.drone.lng };
      }
      const newMarkers = [];
      if (t.destination) {
        newMarkers.push({
          id: 1,
          latitude: t.destination.lat,
          longitude: t.destination.lng,
          iconPath: "/static/tab/home-active.png",
          width: 32,
          height: 32,
          callout: { content: "收货地", padding: 4, borderRadius: 4, display: "ALWAYS" }
        });
      }
      if (t.drone) {
        newMarkers.push({
          id: 2,
          latitude: t.drone.lat,
          longitude: t.drone.lng,
          iconPath: "/static/tab/cart-active.png",
          // Using cart as drone placeholder
          width: 32,
          height: 32,
          anchor: { x: 0.5, y: 0.5 },
          callout: { content: "无人机配送中", padding: 4, borderRadius: 4, display: "ALWAYS", bgColor: "#3b82f6", color: "#fff" }
        });
      }
      markers.value = newMarkers;
      if (t.route && t.route.length > 0) {
        const points = t.route.map((p) => ({ latitude: p.lat, longitude: p.lng }));
        if (t.drone)
          points.unshift({ latitude: t.drone.lat, longitude: t.drone.lng });
        polylines.value = [{
          points,
          color: "#3b82f6",
          width: 4,
          dottedLine: true,
          arrowLine: true
        }];
      }
    }
    function startCountdown() {
      let createdStr = order.value.created_at;
      if (createdStr && !createdStr.endsWith("Z") && !createdStr.includes("+")) {
        createdStr += "Z";
      }
      const created = new Date(createdStr).getTime();
      const deadline = created + 20 * 60 * 1e3;
      const update = () => {
        const now = Date.now();
        countdown.value = Math.max(0, Math.floor((deadline - now) / 1e3));
        if (countdown.value <= 0) {
          clearInterval(timer);
          order.value.status = "cancelled";
        }
      };
      update();
      timer = setInterval(update, 1e3);
    }
    function formatCountdown(secs) {
      const m = Math.floor(secs / 60).toString().padStart(2, "0");
      const s = (secs % 60).toString().padStart(2, "0");
      return `${m}:${s}`;
    }
    async function payOrder() {
      if (paying.value)
        return;
      paying.value = true;
      try {
        await utils_request.request({ url: `/orders/${orderId.value}/pay`, method: "POST" });
        common_vendor.index.showToast({ title: "支付成功", icon: "success" });
        if (timer)
          clearInterval(timer);
        await loadOrder();
      } catch {
      } finally {
        paying.value = false;
      }
    }
    async function confirmReceipt() {
      common_vendor.index.showModal({
        title: "确认取货",
        content: "确认已从无人机降落仓安全取出货物？",
        success: async (r) => {
          if (r.confirm) {
            await utils_request.request({ url: `/orders/${orderId.value}/confirm`, method: "POST" });
            common_vendor.index.showToast({ title: "确认成功", icon: "success" });
            loadOrder();
          }
        }
      });
    }
    function goTracking() {
      fetchTracking();
    }
    function formatDate(d) {
      return d ? d.substring(0, 16).replace("T", " ") : "";
    }
    return (_ctx, _cache) => {
      var _a, _b, _c, _d, _e, _f;
      return common_vendor.e({
        a: order.value
      }, order.value ? common_vendor.e({
        b: ["dispatched", "in_transit"].includes(order.value.status)
      }, ["dispatched", "in_transit"].includes(order.value.status) ? {
        c: common_vendor.t(((_a = tracking.value) == null ? void 0 : _a.eta_minutes) || 0),
        d: common_vendor.t(((_c = (_b = tracking.value) == null ? void 0 : _b.temperature_c) == null ? void 0 : _c.toFixed(1)) || "--"),
        e: common_vendor.n(tempClass.value),
        f: common_vendor.t(((_f = (_e = (_d = tracking.value) == null ? void 0 : _d.drone) == null ? void 0 : _e.altitude_m) == null ? void 0 : _f.toFixed(0)) || "--"),
        g: mapCenter.value.lat,
        h: mapCenter.value.lng,
        i: mapScale.value,
        j: markers.value,
        k: polylines.value
      } : common_vendor.e({
        l: statusBarHeight.value + "px",
        m: common_vendor.t(statusEmoji(order.value.status)),
        n: common_vendor.t(statusText(order.value.status)),
        o: order.value.status === "created" && countdown.value > 0
      }, order.value.status === "created" && countdown.value > 0 ? {
        p: common_vendor.t(formatCountdown(countdown.value))
      } : {
        q: common_vendor.t(statusDesc(order.value.status))
      }, {
        r: order.value.status === "delivered"
      }, order.value.status === "delivered" ? {} : {}, {
        s: common_vendor.n("h-" + order.value.status)
      }), {
        t: common_vendor.t(order.value.ship_name),
        v: common_vendor.t(order.value.ship_phone),
        w: common_vendor.t(order.value.ship_city),
        x: common_vendor.t(order.value.ship_district),
        y: common_vendor.t(order.value.ship_detail),
        z: common_vendor.t(order.value.items.length),
        A: common_vendor.f(order.value.items, (item, k0, i0) => {
          return {
            a: item.image_url || "/static/placeholder.png",
            b: common_vendor.t(item.name),
            c: common_vendor.t(item.unit_price.toFixed(2)),
            d: common_vendor.t(item.quantity),
            e: item.id
          };
        }),
        B: common_vendor.t(order.value.order_no),
        C: common_vendor.t(formatDate(order.value.created_at)),
        D: common_vendor.t((order.value.total_price - (order.value.delivery_fee || 0)).toFixed(2)),
        E: common_vendor.t((order.value.delivery_fee || 0).toFixed(2)),
        F: common_vendor.t(order.value.total_price.toFixed(2)),
        G: hasActions.value
      }, hasActions.value ? common_vendor.e({
        H: order.value.status === "created"
      }, order.value.status === "created" ? {
        I: common_vendor.o(payOrder, "8d"),
        J: paying.value
      } : {}, {
        K: order.value.status === "dispatched"
      }, order.value.status === "dispatched" ? {
        L: common_vendor.o(goTracking, "57")
      } : {}, {
        M: order.value.status === "delivered"
      }, order.value.status === "delivered" ? {
        N: common_vendor.o(confirmReceipt, "1f")
      } : {}) : {}) : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-5511cfa9"]]);
wx.createPage(MiniProgramPage);
