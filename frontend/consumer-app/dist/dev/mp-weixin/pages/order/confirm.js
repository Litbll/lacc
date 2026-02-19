"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "confirm",
  setup(__props) {
    const items = common_vendor.ref([]);
    const address = common_vendor.ref(null);
    const slots = common_vendor.ref([]);
    const selectedSlot = common_vendor.ref(null);
    const notes = common_vendor.ref("");
    const submitting = common_vendor.ref(false);
    const deliveryFee = common_vendor.ref(5);
    const statusBarHeight = common_vendor.ref(44);
    const itemsTotal = common_vendor.computed(() => items.value.reduce((sum, i) => sum + i.unit_price * i.quantity, 0));
    const totalQty = common_vendor.computed(() => items.value.reduce((sum, i) => sum + i.quantity, 0));
    const finalTotal = common_vendor.computed(() => itemsTotal.value + deliveryFee.value);
    common_vendor.onLoad(() => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
    });
    common_vendor.onMounted(async () => {
      var _a, _b;
      const raw = common_vendor.index.getStorageSync("checkout_items");
      if (raw)
        items.value = JSON.parse(raw);
      try {
        const res2 = await utils_request.request({ url: "/addresses" });
        const addrs = (res2 == null ? void 0 : res2.data) || [];
        address.value = addrs.find((a) => a.is_default === "Y" || a.is_default === "1") || addrs[0] || null;
      } catch {
      }
      const formatDateKey = (d) => {
        const year = d.getFullYear();
        const month = String(d.getMonth() + 1).padStart(2, "0");
        const day = String(d.getDate()).padStart(2, "0");
        return `${year}-${month}-${day}`;
      };
      let targetDate = /* @__PURE__ */ new Date();
      let dateStr = formatDateKey(targetDate);
      let res = await utils_request.request({ url: `/appointments/available?date=${dateStr}` });
      let allSlots = ((_a = res == null ? void 0 : res.data) == null ? void 0 : _a.slots) || [];
      const now = /* @__PURE__ */ new Date();
      slots.value = allSlots.filter((s) => new Date(s.end_time) > now);
      if (slots.value.length === 0) {
        targetDate.setDate(targetDate.getDate() + 1);
        dateStr = formatDateKey(targetDate);
        res = await utils_request.request({ url: `/appointments/available?date=${dateStr}` });
        slots.value = ((_b = res == null ? void 0 : res.data) == null ? void 0 : _b.slots) || [];
      }
      const recommended = slots.value.find((s) => s.recommended === "Y" && s.remaining > 0);
      if (recommended)
        selectedSlot.value = recommended.id;
      else {
        const first = slots.value.find((s) => s.remaining > 0);
        if (first)
          selectedSlot.value = first.id;
      }
    });
    common_vendor.onShow(() => {
      const selected = common_vendor.index.getStorageSync("selected_address");
      if (selected) {
        address.value = JSON.parse(selected);
        common_vendor.index.removeStorageSync("selected_address");
      }
    });
    function formatSlotTime(slot) {
      var _a, _b;
      const st = ((_a = slot.start_time) == null ? void 0 : _a.substring(11, 16)) || "";
      const et = ((_b = slot.end_time) == null ? void 0 : _b.substring(11, 16)) || "";
      return `${st}-${et}`;
    }
    function chooseAddress() {
      common_vendor.index.navigateTo({ url: "/pages/address/list?select=1" });
    }
    async function submitOrder() {
      var _a, _b;
      if (submitting.value)
        return;
      if (!address.value) {
        common_vendor.index.showToast({ title: "请选择收货地址", icon: "none" });
        return;
      }
      if (!selectedSlot.value) {
        common_vendor.index.showToast({ title: "请选择配送时段", icon: "none" });
        return;
      }
      submitting.value = true;
      try {
        const orderData = {
          address_id: address.value.id,
          appointment_slot_id: Number(selectedSlot.value),
          notes: notes.value || "",
          items: items.value.map((i) => ({
            product_id: i.product_id,
            quantity: i.quantity
          })),
          cold_chain_type: "standard",
          payment_method: "online"
        };
        const res = await utils_request.request({
          url: "/orders/create",
          method: "POST",
          data: orderData
        });
        const orderId = ((_a = res == null ? void 0 : res.data) == null ? void 0 : _a.id) || ((_b = res == null ? void 0 : res.data) == null ? void 0 : _b.order_id);
        common_vendor.index.removeStorageSync("checkout_items");
        common_vendor.index.redirectTo({ url: `/pages/order/detail?id=${orderId}&pay=1` });
      } catch {
      } finally {
        submitting.value = false;
      }
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: address.value
      }, address.value ? {
        c: common_vendor.t(address.value.name),
        d: common_vendor.t(address.value.phone),
        e: common_vendor.t(address.value.province),
        f: common_vendor.t(address.value.city),
        g: common_vendor.t(address.value.district),
        h: common_vendor.t(address.value.detail)
      } : {}, {
        i: common_vendor.o(chooseAddress, "7b"),
        j: common_vendor.f(slots.value, (slot, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(formatSlotTime(slot)),
            b: slot.remaining > 0
          }, slot.remaining > 0 ? {
            c: common_vendor.t(slot.remaining > 3 ? "充足" : "告急")
          } : {}, {
            d: slot.id,
            e: selectedSlot.value === slot.id ? 1 : "",
            f: slot.remaining <= 0 ? 1 : "",
            g: common_vendor.o(($event) => slot.remaining > 0 && (selectedSlot.value = slot.id), slot.id)
          });
        }),
        k: common_vendor.t(totalQty.value),
        l: common_vendor.f(items.value, (item, k0, i0) => {
          return {
            a: item.image_url || "/static/placeholder.png",
            b: common_vendor.t(item.name),
            c: common_vendor.t(item.unit_price.toFixed(2)),
            d: common_vendor.t(item.quantity),
            e: item.product_id
          };
        }),
        m: common_vendor.t(itemsTotal.value.toFixed(2)),
        n: common_vendor.t(deliveryFee.value.toFixed(2)),
        o: notes.value,
        p: common_vendor.o(($event) => notes.value = $event.detail.value, "e0"),
        q: common_vendor.t(finalTotal.value.toFixed(2)),
        r: common_vendor.t(finalTotal.value.toFixed(2)),
        s: !submitting.value
      }, !submitting.value ? {} : {}, {
        t: !submitting.value
      }, !submitting.value ? {} : {}, {
        v: submitting.value ? 1 : "",
        w: common_vendor.o(submitOrder, "73")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-36cb8dad"]]);
wx.createPage(MiniProgramPage);
