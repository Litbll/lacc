"use strict";
const common_vendor = require("../../common/vendor.js");
const utils_request = require("../../utils/request.js");
const _sfc_main = /* @__PURE__ */ common_vendor.defineComponent({
  __name: "index",
  setup(__props) {
    const membership = common_vendor.ref(null);
    const tiers = common_vendor.ref([]);
    const statusBarHeight = common_vendor.ref(44);
    const tierEmojis = { 1: "🥉", 2: "🥈", 3: "🥇", 4: "💎" };
    const tierLabels = {
      tier_1: "白银会员",
      tier_2: "黄金会员",
      tier_3: "铂金会员",
      tier_4: "钻石会员"
    };
    const tierEmoji = common_vendor.computed(() => {
      var _a;
      const level = ((_a = membership.value) == null ? void 0 : _a.tier_level) || 1;
      return tierEmojis[level] || "🥉";
    });
    const tierLabel = common_vendor.computed(() => {
      var _a;
      return tierLabels[(_a = membership.value) == null ? void 0 : _a.tier] || "白银会员";
    });
    const sortedTiers = common_vendor.computed(() => {
      return [...tiers.value].sort((a, b) => a.level - b.level);
    });
    const nextThreshold = common_vendor.computed(() => {
      if (!membership.value || !tiers.value.length)
        return null;
      const currentLevel = membership.value.tier_level || 1;
      const next = tiers.value.find((t) => t.level === currentLevel + 1);
      return next ? next.quarter_spend_threshold : null;
    });
    const progressPercent = common_vendor.computed(() => {
      if (!membership.value || !nextThreshold.value)
        return 100;
      const spend = membership.value.quarter_spend || 0;
      return Math.min(100, spend / nextThreshold.value * 100);
    });
    function getTierEmoji(level) {
      return tierEmojis[level] || "🥉";
    }
    common_vendor.onMounted(async () => {
      common_vendor.index.getSystemInfo({ success: (i) => {
        statusBarHeight.value = i.statusBarHeight || 44;
      } });
      try {
        const [mRes, tRes] = await Promise.all([
          utils_request.request({ url: "/memberships/me" }),
          utils_request.request({ url: "/memberships/tiers" })
        ]);
        membership.value = mRes == null ? void 0 : mRes.data;
        tiers.value = (tRes == null ? void 0 : tRes.data) || [];
      } catch {
      }
    });
    return (_ctx, _cache) => {
      return common_vendor.e({
        a: statusBarHeight.value + "px",
        b: membership.value
      }, membership.value ? common_vendor.e({
        c: common_vendor.t(tierEmoji.value),
        d: common_vendor.t(membership.value.tier_name || tierLabel.value),
        e: common_vendor.t((1e4 + (membership.value.id || 888)).toString().slice(1)),
        f: common_vendor.t(membership.value.points || 0),
        g: progressPercent.value + "%",
        h: common_vendor.t((membership.value.quarter_spend || 0).toFixed(0)),
        i: nextThreshold.value
      }, nextThreshold.value ? {
        j: common_vendor.t((nextThreshold.value - (membership.value.quarter_spend || 0)).toFixed(0))
      } : {}) : {}, {
        k: tiers.value.length
      }, tiers.value.length ? {
        l: common_vendor.f(sortedTiers.value, (t, k0, i0) => {
          var _a;
          return {
            a: common_vendor.t(getTierEmoji(t.level)),
            b: common_vendor.t(t.name),
            c: common_vendor.t(t.level > 1 ? t.level : "1.0"),
            d: common_vendor.t(t.quarter_spend_threshold),
            e: t.id,
            f: t.code === ((_a = membership.value) == null ? void 0 : _a.tier) ? 1 : ""
          };
        })
      } : {});
    };
  }
});
const MiniProgramPage = /* @__PURE__ */ common_vendor._export_sfc(_sfc_main, [["__scopeId", "data-v-97d9768f"]]);
wx.createPage(MiniProgramPage);
