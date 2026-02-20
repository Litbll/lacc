"use strict";
const common_vendor = require("../common/vendor.js");
let BASE_URL = "/api/v1";
BASE_URL = "http://192.168.0.106:8000/api/v1";
function getToken() {
  return common_vendor.index.getStorageSync("token") || "";
}
function setToken(token) {
  common_vendor.index.setStorageSync("token", token);
}
function clearToken() {
  common_vendor.index.removeStorageSync("token");
}
function request(options) {
  const { url, method = "GET", data, header = {}, showError = true, skipToken = false } = options;
  const token = getToken();
  if (token && !skipToken) {
    header["Authorization"] = `Bearer ${token}`;
  }
  return new Promise((resolve, reject) => {
    common_vendor.index.request({
      url: `${BASE_URL}${url}`,
      method,
      data,
      header: {
        "Content-Type": "application/json",
        ...header
      },
      success: (res) => {
        var _a;
        if (res.statusCode === 401) {
          clearToken();
          common_vendor.index.showToast({ title: "登录已过期，请重新登录", icon: "none" });
          setTimeout(() => {
            common_vendor.index.navigateTo({ url: "/pages/login/login" });
          }, 1500);
          reject(new Error("Unauthorized"));
          return;
        }
        if (res.statusCode >= 400) {
          let msg = ((_a = res.data) == null ? void 0 : _a.detail) || "请求失败";
          if (Array.isArray(msg)) {
            msg = msg.map((m) => m.msg || JSON.stringify(m)).join("; ");
          }
          if (typeof msg !== "string") {
            msg = JSON.stringify(msg);
          }
          if (showError) {
            common_vendor.index.showToast({ title: msg, icon: "none" });
          }
          reject(new Error(msg));
          return;
        }
        resolve(res.data);
      },
      fail: (err) => {
        if (showError) {
          common_vendor.index.showToast({ title: "网络异常，请稍后重试", icon: "none" });
        }
        reject(err);
      }
    });
  });
}
exports.clearToken = clearToken;
exports.getToken = getToken;
exports.request = request;
exports.setToken = setToken;
