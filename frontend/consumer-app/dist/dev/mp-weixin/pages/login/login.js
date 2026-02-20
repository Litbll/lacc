"use strict";
const common_vendor = require("../../common/vendor.js");
const stores_user = require("../../stores/user.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "login",
  setup(__props) {
    const userStore = stores_user.useUserStore();
    const phone = common_vendor.ref("");
    const password = common_vendor.ref("");
    const submitting = common_vendor.ref(false);
    const statusBarHeight = common_vendor.ref(44);
    const focusField = common_vendor.ref("");
    const canSubmit = common_vendor.computed(() => phone.value.length >= 2 && password.value.length >= 6);
    common_vendor.index.getSystemInfo({ success: (i) => {
      statusBarHeight.value = i.statusBarHeight || 44;
    } });
    async function handleLogin() {
      if (!canSubmit.value || submitting.value)
        return;
      submitting.value = true;
      try {
        await userStore.login(phone.value, password.value);
        common_vendor.index.showToast({ title: "验证通过", icon: "success" });
        setTimeout(() => {
          common_vendor.index.switchTab({ url: "/pages/index/index" });
        }, 800);
      } catch {
      } finally {
        submitting.value = false;
      }
    }
    function goRegister() {
      common_vendor.index.navigateTo({ url: "/pages/register/register" });
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: common_vendor.o(($event) => focusField.value = "phone", "01"),
        c: common_vendor.o(($event) => focusField.value = "", "6b"),
        d: phone.value,
        e: common_vendor.o(($event) => phone.value = $event.detail.value, "25"),
        f: focusField.value === "phone" ? 1 : "",
        g: common_vendor.o(($event) => focusField.value = "password", "53"),
        h: common_vendor.o(($event) => focusField.value = "", "96"),
        i: common_vendor.o(handleLogin, "ae"),
        j: password.value,
        k: common_vendor.o(($event) => password.value = $event.detail.value, "8c"),
        l: focusField.value === "password" ? 1 : "",
        m: !submitting.value
      }, !submitting.value ? {} : {}, {
        n: !canSubmit.value ? 1 : "",
        o: submitting.value ? 1 : "",
        p: common_vendor.o(handleLogin, "40"),
        q: common_vendor.o(goRegister, "4a")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-cdfe2409"]]);
wx.createPage(MiniProgramPage);
