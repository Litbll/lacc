"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const limit = 10;
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "list",
  setup(__props) {
    const orders = common_vendor.ref([]);
    const currentStatus = common_vendor.ref("");
    const loading = common_vendor.ref(false);
    const refreshing = common_vendor.ref(false);
    const noMore = common_vendor.ref(false);
    const offset = common_vendor.ref(0);
    const statusBarHeight = common_vendor.ref(44);
    const tabs = [
      { label: "全部", value: "" },
      { label: "待付款", value: "created" },
      { label: "配送中", value: "dispatched" },
      { label: "已完成", value: "confirmed" },
      { label: "已取消", value: "cancelled" }
    ];
    const statusMap = {
      created: "待付款",
      paid: "等候出库",
      dispatched: "无人机配送",
      delivered: "已送达",
      confirmed: "已完成",
      cancelled: "已关闭"
    };
    function statusText(s) {
      return statusMap[s] || s;
    }
    common_vendor.onLoad((query) => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      if (query == null ? void 0 : query.status)
        currentStatus.value = query.status;
    });
    common_vendor.onShow(() => {
      refresh();
    });
    function switchTab(s) {
      currentStatus.value = s;
      refresh();
    }
    function refresh() {
      offset.value = 0;
      noMore.value = false;
      orders.value = [];
      loadOrders();
    }
    function onRefresh() {
      refreshing.value = true;
      refresh();
    }
    async function loadOrders() {
      loading.value = true;
      try {
        let url = `/orders/me?limit=${limit}&offset=${offset.value}`;
        if (currentStatus.value)
          url += `&status=${currentStatus.value}`;
        const res = await utils_request.request({ url });
        const data = (res == null ? void 0 : res.data) || [];
        if (offset.value === 0)
          orders.value = data;
        else
          orders.value.push(...data);
        offset.value += data.length;
        noMore.value = data.length < limit;
      } catch {
      } finally {
        loading.value = false;
        refreshing.value = false;
      }
    }
    function loadMore() {
      if (!noMore.value && !loading.value)
        loadOrders();
    }
    function hasActions(order) {
      return ["created", "dispatched", "delivered"].includes(order.status);
    }
    async function confirmReceipt(id) {
      common_vendor.index.showModal({
        title: "签收回执",
        content: "确认货物已从无人机降落仓安全取出？",
        confirmColor: "#3b82f6",
        success: async (r) => {
          if (r.confirm) {
            await utils_request.request({ url: `/orders/${id}/confirm`, method: "POST" });
            common_vendor.index.showToast({ title: "已确认收货", icon: "success" });
            refresh();
          }
        }
      });
    }
    function formatDate(d) {
      return d ? d.substring(0, 16).replace("T", " ") : "";
    }
    function goDetail(id) {
      common_vendor.index.navigateTo({ url: `/pages/order/detail?id=${id}` });
    }
    function goPay(id) {
      common_vendor.index.navigateTo({ url: `/pages/order/detail?id=${id}&pay=1` });
    }
    function goTracking(id) {
      common_vendor.index.navigateTo({ url: `/pages/order/tracking?id=${id}` });
    }
    function goShopping() {
      common_vendor.index.switchTab({ url: "/pages/index/index" });
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: common_vendor.f(tabs, (tab, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(tab.label),
            b: currentStatus.value === tab.value
          }, currentStatus.value === tab.value ? {} : {}, {
            c: tab.value,
            d: currentStatus.value === tab.value ? 1 : "",
            e: common_vendor.o(($event) => switchTab(tab.value), tab.value)
          });
        }),
        c: !loading.value && !orders.value.length
      }, !loading.value && !orders.value.length ? {
        d: common_vendor.o(goShopping, "11")
      } : {}, {
        e: common_vendor.f(orders.value, (order, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(order.order_no.slice(-8)),
            b: common_vendor.t(statusText(order.status)),
            c: common_vendor.n("s-" + order.status),
            d: common_vendor.f((order.items || []).slice(0, 3), (item, k1, i1) => {
              return {
                a: item.image_url || "/static/placeholder.png",
                b: common_vendor.t(item.name),
                c: common_vendor.t(item.quantity),
                d: item.id
              };
            }),
            e: (order.items || []).length > 3
          }, (order.items || []).length > 3 ? {
            f: common_vendor.t(order.items.length - 3)
          } : {}, {
            g: common_vendor.t(formatDate(order.created_at)),
            h: common_vendor.t(order.total_price.toFixed(2)),
            i: hasActions(order)
          }, hasActions(order) ? common_vendor.e({
            j: order.status === "created"
          }, order.status === "created" ? {
            k: common_vendor.o(($event) => goPay(order.id), order.id)
          } : {}, {
            l: order.status === "dispatched"
          }, order.status === "dispatched" ? {
            m: common_vendor.o(($event) => goTracking(order.id), order.id)
          } : {}, {
            n: order.status === "delivered"
          }, order.status === "delivered" ? {
            o: common_vendor.o(($event) => confirmReceipt(order.id), order.id)
          } : {}) : {}, {
            p: order.id,
            q: common_vendor.o(($event) => goDetail(order.id), order.id)
          });
        }),
        f: orders.value.length
      }, orders.value.length ? {
        g: common_vendor.t(noMore.value ? "— 所有的新鲜都在这里了 —" : "正在对接云端数据...")
      } : {}, {
        h: common_vendor.o(loadMore, "e3"),
        i: refreshing.value,
        j: common_vendor.o(onRefresh, "86")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-80f8e5f8"]]);
wx.createPage(MiniProgramPage);
