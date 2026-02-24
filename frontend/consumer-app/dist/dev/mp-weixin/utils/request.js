"use strict";
const common_vendor = require("../common/vendor.js");
let BASE_URL = "/api/v1";
BASE_URL = "http://127.0.0.1:8000/api/v1";
const getHostUrl = () => {
  return "http://127.0.0.1:8000";
};
function formatImageUrl(url) {
  if (!url)
    return "/static/placeholder.png";
  if (url.startsWith("http://") || url.startsWith("https://") || url.startsWith("data:")) {
    return url;
  }
  const host = getHostUrl();
  return url.startsWith("/") ? `${host}${url}` : `${host}/${url}`;
}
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
        const currentRetry = options._retryCount || 0;
        const maxRetries = 2;
        if (res.statusCode >= 500 && currentRetry < maxRetries) {
          setTimeout(() => {
            resolve(request({ ...options, _retryCount: currentRetry + 1 }));
          }, 1e3 * (currentRetry + 1));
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
        const currentRetry = options._retryCount || 0;
        const maxRetries = 2;
        if (currentRetry < maxRetries) {
          setTimeout(() => {
            resolve(request({ ...options, _retryCount: currentRetry + 1 }));
          }, 1e3 * (currentRetry + 1));
          return;
        }
        if (showError) {
          common_vendor.index.showToast({ title: "网络异常，请稍后重试", icon: "none" });
        }
        reject(err);
      }
    });
  });
}
exports.clearToken = clearToken;
exports.formatImageUrl = formatImageUrl;
exports.getToken = getToken;
exports.request = request;
exports.setToken = setToken;
