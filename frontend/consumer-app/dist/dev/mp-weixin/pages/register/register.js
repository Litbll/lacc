"use strict";
const common_vendor = require("../../common/vendor.js");
const stores_user = require("../../stores/user.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "register",
  setup(__props) {
    const userStore = stores_user.useUserStore();
    const name = common_vendor.ref("");
    const phone = common_vendor.ref("");
    const password = common_vendor.ref("");
    const confirmPassword = common_vendor.ref("");
    const submitting = common_vendor.ref(false);
    const statusBarHeight = common_vendor.ref(44);
    const focusField = common_vendor.ref("");
    common_vendor.index.getSystemInfo({ success: (i) => {
      statusBarHeight.value = i.statusBarHeight || 44;
    } });
    const canSubmit = common_vendor.computed(
      () => name.value.length >= 2 && phone.value.length >= 2 && password.value.length >= 6 && confirmPassword.value === password.value
    );
    async function handleRegister() {
      if (!canSubmit.value || submitting.value)
        return;
      if (password.value !== confirmPassword.value) {
        common_vendor.index.showToast({ title: "两次输入的密码不一致", icon: "none" });
        return;
      }
      submitting.value = true;
      try {
        await userStore.register(name.value, phone.value, password.value);
        common_vendor.index.showToast({ title: "注册成功", icon: "success" });
        setTimeout(() => {
          common_vendor.index.switchTab({ url: "/pages/index/index" });
        }, 800);
      } catch {
      } finally {
        submitting.value = false;
      }
    }
    function goLogin() {
      common_vendor.index.navigateBack();
    }
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: common_vendor.o(($event) => focusField.value = "name", "94"),
        c: common_vendor.o(($event) => focusField.value = "", "7a"),
        d: name.value,
        e: common_vendor.o(($event) => name.value = $event.detail.value, "f9"),
        f: focusField.value === "name" ? 1 : "",
        g: common_vendor.o(($event) => focusField.value = "phone", "2a"),
        h: common_vendor.o(($event) => focusField.value = "", "98"),
        i: phone.value,
        j: common_vendor.o(($event) => phone.value = $event.detail.value, "6b"),
        k: focusField.value === "phone" ? 1 : "",
        l: common_vendor.o(($event) => focusField.value = "password", "cc"),
        m: common_vendor.o(($event) => focusField.value = "", "35"),
        n: password.value,
        o: common_vendor.o(($event) => password.value = $event.detail.value, "81"),
        p: focusField.value === "password" ? 1 : "",
        q: common_vendor.o(($event) => focusField.value = "confirm", "f7"),
        r: common_vendor.o(($event) => focusField.value = "", "09"),
        s: common_vendor.o(handleRegister, "c1"),
        t: confirmPassword.value,
        v: common_vendor.o(($event) => confirmPassword.value = $event.detail.value, "6b"),
        w: focusField.value === "confirm" ? 1 : "",
        x: !submitting.value
      }, !submitting.value ? {} : {}, {
        y: !submitting.value
      }, !submitting.value ? {} : {}, {
        z: !canSubmit.value ? 1 : "",
        A: submitting.value ? 1 : "",
        B: common_vendor.o(handleRegister, "87"),
        C: common_vendor.o(goLogin, "55")
      });
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-97bb96ad"]]);
wx.createPage(MiniProgramPage);
