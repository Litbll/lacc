"use strict";
const common_vendor = require("../common/vendor.js");
const utils_request = require("../utils/request.js");
const useUserStore = common_vendor.defineStore("user", () => {
  const token = common_vendor.ref("");
  const userInfo = common_vendor.ref(null);
  const summary = common_vendor.ref(null);
  const isLoggedIn = common_vendor.computed(() => !!token.value);
  function loadFromStorage() {
    token.value = utils_request.getToken();
  }
  async function register(name, phone, password) {
    const res = await utils_request.request({
      url: "/auth/user/register",
      method: "POST",
      data: { name, phone, password },
      skipToken: true
    });
    token.value = res.data.token;
    userInfo.value = res.data.user;
    utils_request.setToken(res.data.token);
    return res;
  }
  async function login(phone, password) {
    const res = await utils_request.request({
      url: "/auth/user/login",
      method: "POST",
      data: { phone, password },
      skipToken: true
    });
    token.value = res.data.token;
    userInfo.value = res.data.user;
    utils_request.setToken(res.data.token);
    return res;
  }
  async function fetchUserInfo() {
    if (!token.value)
      return;
    const res = await utils_request.request({ url: "/auth/user/me" });
    userInfo.value = res.data;
  }
  async function fetchSummary() {
    if (!token.value)
      return;
    const res = await utils_request.request({ url: "/users/me/summary" });
    summary.value = res.data;
  }
  function logout() {
    token.value = "";
    userInfo.value = null;
    summary.value = null;
    utils_request.clearToken();
    common_vendor.index.removeStorageSync("cart_checked");
  }
  function requireLogin() {
    if (isLoggedIn.value)
      return true;
    common_vendor.index.navigateTo({ url: "/pages/login/login" });
    return false;
  }
  return {
    token,
    userInfo,
    summary,
    isLoggedIn,
    loadFromStorage,
    register,
    login,
    fetchUserInfo,
    fetchSummary,
    logout,
    requireLogin
  };
});
exports.useUserStore = useUserStore;
