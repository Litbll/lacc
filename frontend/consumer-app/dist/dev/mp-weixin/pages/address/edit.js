"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const AMAP_KEY = "66bb08e87324b18d2ee73528ac479815";
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "edit",
  setup(__props) {
    const isEdit = common_vendor.ref(false);
    const addressId = common_vendor.ref(0);
    const saving = common_vendor.ref(false);
    const statusBarHeight = common_vendor.ref(44);
    const focusField = common_vendor.ref("");
    const suggestions = common_vendor.ref([]);
    const tagOptions = [
      { label: "家", icon: "🏠" },
      { label: "公司", icon: "🏢" },
      { label: "学校", icon: "🎓" }
    ];
    const form = common_vendor.reactive({
      name: "",
      phone: "",
      province: "",
      city: "",
      district: "",
      detail: "",
      tag: "",
      is_default: "N",
      lat: 22.5431,
      lng: 114.0579
    });
    common_vendor.onLoad(async (query) => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      if (query == null ? void 0 : query.id) {
        isEdit.value = true;
        addressId.value = Number(query.id);
        loadDetails();
      }
    });
    async function loadDetails() {
      try {
        const res = await utils_request.request({ url: "/addresses" });
        const addr = ((res == null ? void 0 : res.data) || []).find((a) => a.id == addressId.value);
        if (addr) {
          Object.assign(form, {
            name: addr.name,
            phone: addr.phone,
            province: addr.province || "",
            // Backend might need adjustment for province
            city: addr.city,
            district: addr.district,
            detail: addr.detail,
            tag: addr.tag || "",
            is_default: addr.is_default,
            lat: addr.lat,
            lng: addr.lng
          });
        }
      } catch {
      }
    }
    function onRegionChange(e) {
      const vals = e.detail.value;
      form.province = vals[0];
      form.city = vals[1];
      form.district = vals[2];
    }
    function onDefaultChange(e) {
      form.is_default = e.detail.value ? "Y" : "N";
    }
    let inputTimer = null;
    function onDetailInput(e) {
      const code = e.detail.value;
      if (!code || code.length < 2) {
        suggestions.value = [];
        return;
      }
      clearTimeout(inputTimer);
      inputTimer = setTimeout(() => {
        fetchSuggestions(code);
      }, 400);
    }
    function fetchSuggestions(keyword) {
      const city = form.city || "";
      common_vendor.index.request({
        url: `/amap-api/v3/assistant/inputtips?key=${AMAP_KEY}&keywords=${encodeURIComponent(keyword)}&city=${encodeURIComponent(city)}`,
        success: (res) => {
          var _a;
          if ((_a = res.data) == null ? void 0 : _a.tips) {
            suggestions.value = res.data.tips.filter((t) => typeof t.location === "string" && t.location.length > 0);
          }
        },
        fail: () => {
          suggestions.value = [];
        }
      });
    }
    function selectPOI(poi) {
      form.detail = poi.name;
      if (poi.location) {
        const [lng, lat] = poi.location.split(",");
        form.lng = parseFloat(lng);
        form.lat = parseFloat(lat);
      }
      if (!form.district && poi.district)
        ;
      suggestions.value = [];
    }
    function onDetailBlur() {
      setTimeout(() => {
        suggestions.value = [];
        focusField.value = "";
      }, 200);
    }
    async function saveAddress() {
      if (!form.name || !form.phone || !form.city || !form.detail) {
        common_vendor.index.showToast({ title: "请完善收货信息", icon: "none" });
        return;
      }
      if (!/^1[3-9]\d{9}$/.test(form.phone)) {
        common_vendor.index.showToast({ title: "手机号格式不正确", icon: "none" });
        return;
      }
      saving.value = true;
      try {
        const data = { ...form };
        if (isEdit.value) {
          await utils_request.request({ url: `/addresses/${addressId.value}`, method: "PUT", data });
        } else {
          await utils_request.request({ url: "/addresses", method: "POST", data });
        }
        common_vendor.index.showToast({ title: "保存成功", icon: "success" });
        setTimeout(() => common_vendor.index.navigateBack(), 800);
      } catch (err) {
        common_vendor.index.showToast({ title: "保存失败", icon: "none" });
      } finally {
        saving.value = false;
      }
    }
    function handleDelete() {
      common_vendor.index.showModal({
        title: "确认删除",
        content: "删除后无法恢复，确定继续吗？",
        confirmColor: "#f43f5e",
        success: async (res) => {
          if (res.confirm) {
            try {
              await utils_request.request({ url: `/addresses/${addressId.value}`, method: "DELETE" });
              common_vendor.index.showToast({ title: "已删除", icon: "success" });
              setTimeout(() => common_vendor.index.navigateBack(), 800);
            } catch {
              common_vendor.index.showToast({ title: "删除失败", icon: "none" });
            }
          }
        }
      });
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: common_vendor.t(isEdit.value ? "编辑收货地址" : "新增收货地址"),
        c: common_vendor.o(($event) => focusField.value = "name", "7b"),
        d: common_vendor.o(($event) => focusField.value = "", "1a"),
        e: form.name,
        f: common_vendor.o(($event) => form.name = $event.detail.value, "84"),
        g: focusField.value === "name" ? 1 : "",
        h: common_vendor.o(($event) => focusField.value = "phone", "34"),
        i: common_vendor.o(($event) => focusField.value = "", "e2"),
        j: form.phone,
        k: common_vendor.o(($event) => form.phone = $event.detail.value, "32"),
        l: focusField.value === "phone" ? 1 : "",
        m: common_vendor.t(form.city ? `${form.province} ${form.city} ${form.district}` : "点击选择省/市/区"),
        n: !form.city ? 1 : "",
        o: focusField.value === "region" ? 1 : "",
        p: common_vendor.o(onRegionChange, "4d"),
        q: [form.province, form.city, form.district],
        r: common_vendor.o([($event) => form.detail = $event.detail.value, onDetailInput], "0e"),
        s: common_vendor.o(($event) => focusField.value = "detail", "ab"),
        t: common_vendor.o(onDetailBlur, "37"),
        v: form.detail,
        w: suggestions.value.length > 0
      }, suggestions.value.length > 0 ? {
        x: common_vendor.f(suggestions.value, (s, idx, i0) => {
          return {
            a: common_vendor.t(s.name),
            b: common_vendor.t(s.district),
            c: common_vendor.t(s.address),
            d: idx,
            e: common_vendor.o(($event) => selectPOI(s), idx)
          };
        })
      } : {}, {
        y: focusField.value === "detail" ? 1 : "",
        z: common_vendor.f(tagOptions, (t, k0, i0) => {
          return {
            a: common_vendor.t(t.icon),
            b: common_vendor.t(t.label),
            c: t.label,
            d: form.tag === t.label ? 1 : "",
            e: common_vendor.o(($event) => form.tag = form.tag === t.label ? "" : t.label, t.label)
          };
        }),
        A: form.is_default === "Y",
        B: common_vendor.o(onDefaultChange, "fd"),
        C: !saving.value
      }, !saving.value ? {} : {}, {
        D: !saving.value
      }, !saving.value ? {} : {}, {
        E: saving.value ? 1 : "",
        F: common_vendor.o(saveAddress, "93"),
        G: isEdit.value
      }, isEdit.value ? {
        H: common_vendor.o(handleDelete, "7d")
      } : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-24ed4d92"]]);
wx.createPage(MiniProgramPage);
