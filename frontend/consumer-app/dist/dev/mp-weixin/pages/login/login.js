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
        b: common_vendor.o(($event) => focusField.value = "phone", "fa"),
        c: common_vendor.o(($event) => focusField.value = "", "d3"),
        d: phone.value,
        e: common_vendor.o(($event) => phone.value = $event.detail.value, "44"),
        f: focusField.value === "phone" ? 1 : "",
        g: common_vendor.o(($event) => focusField.value = "password", "f2"),
        h: common_vendor.o(($event) => focusField.value = "", "7c"),
        i: common_vendor.o(handleLogin, "76"),
        j: password.value,
        k: common_vendor.o(($event) => password.value = $event.detail.value, "75"),
        l: focusField.value === "password" ? 1 : "",
        m: !submitting.value
      }, !submitting.value ? {} : {}, {
        n: !submitting.value
      }, !submitting.value ? {} : {}, {
        o: !canSubmit.value ? 1 : "",
        p: submitting.value ? 1 : "",
        q: common_vendor.o(handleLogin, "80"),
        r: common_vendor.o(goRegister, "49")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-cdfe2409"]]);
wx.createPage(MiniProgramPage);
