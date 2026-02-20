"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "list",
  setup(__props) {
    const addressList = common_vendor.ref([]);
    const loading = common_vendor.ref(false);
    const statusBarHeight = common_vendor.ref(44);
    const isSelecting = common_vendor.ref(false);
    common_vendor.onLoad((query) => {
      isSelecting.value = !!query.select;
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
    });
    common_vendor.onShow(fetchList);
    async function fetchList() {
      loading.value = true;
      try {
        const res = await utils_request.request({ url: "/addresses" });
        addressList.value = (res == null ? void 0 : res.data) || [];
      } catch (err) {
      } finally {
        loading.value = false;
      }
    }
    function selectAddress(item) {
      if (isSelecting.value) {
        common_vendor.index.setStorageSync("selected_address", JSON.stringify(item));
        common_vendor.index.navigateBack();
      }
    }
    function formatPhone(p) {
      if (!p)
        return "";
      return p.replace(/(\d{3})\d{4}(\d{4})/, "$1****$2");
    }
    function goAdd() {
      common_vendor.index.navigateTo({ url: "/pages/address/edit" });
    }
    function goEdit(id) {
      common_vendor.index.navigateTo({ url: `/pages/address/edit?id=${id}` });
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: !loading.value && !addressList.value.length
      }, !loading.value && !addressList.value.length ? {} : {
        c: common_vendor.f(addressList.value, (item, k0, i0) => {
          return common_vendor.e({
            a: common_vendor.t(item.name),
            b: item.tag
          }, item.tag ? {
            c: common_vendor.t(item.tag)
          } : {}, {
            d: item.is_default === "Y"
          }, item.is_default === "Y" ? {} : {}, {
            e: common_vendor.o(($event) => goEdit(item.id), item.id),
            f: common_vendor.t(formatPhone(item.phone)),
            g: common_vendor.t(item.city),
            h: common_vendor.t(item.district),
            i: common_vendor.t(item.detail),
            j: item.id,
            k: common_vendor.o(($event) => selectAddress(item), item.id)
          });
        })
      }, {
        d: common_vendor.o(goAdd, "82")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-b9746c2a"]]);
wx.createPage(MiniProgramPage);
