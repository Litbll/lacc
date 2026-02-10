import { get } from '@/utils/request';

export interface AppConfig {
  home?: {
    brand?: { title: string; subtitle: string };
    banners?: Array<{ title: string; desc: string; tag: string; gradient: string }>;
    category_styles?: Record<string, { emoji: string; gradient: string }>;
    category_fallbacks?: Array<{ emoji: string; gradient: string }>;
    product_decor?: {
      colors?: string[];
      emojis?: string[];
      new_limit?: number;
      subtitle_max?: number;
      time_tag?: string;
    };
  };
  category?: {
    default_gradient?: string;
    product_decor?: { colors?: string[]; emojis?: string[]; new_limit?: number };
  };
  user_center?: {
    order_status?: Array<{ label: string; emoji: string; status: string }>;
    menus?: Array<{ label: string; icon: string; route: string }>;
    membership_banner?: { title: string; desc: string; action: string };
    tier_labels?: Record<string, string>;
    avatar_emojis?: string[];
  };
  order_list?: {
    status_tabs?: Array<{ label: string; value: string }>;
    status_map?: Record<string, { text: string; color: string }>;
  };
  logistics?: {
    search_placeholder?: string;
    contact_phone?: string;
    quick_actions?: Array<{ label: string; icon: string; gradient: string; action: string }>;
    faqs?: Array<{ question: string; answer: string }>;
  };
  help?: {
    search_placeholder?: string;
    service_cards?: Array<{ type: string; icon: string; name: string; desc: string }>;
    categories?: Array<{ id: string; name: string; icon: string }>;
    faqs?: Record<string, Array<{ question: string; answer: string }>>;
    feedback_entry?: { title: string; desc: string };
  };
  coupons?: {
    tabs?: Array<{ label: string; value: string }>;
    my?: Array<{ id: string; name: string; amount: number }>;
    list?: Array<{
      id: string;
      name: string;
      amount: number;
      minSpend: number;
      desc: string;
      time: string;
      type: string;
      claimed: boolean;
      expired: boolean;
    }>;
  };
  temperature?: {
    presets?: Array<{ name: string; icon: string; min: number; max: number; desc: string }>;
    product_types?: Array<{ name: string; icon: string }>;
    defaults?: {
      selected_preset?: string;
      temp_range?: number[];
      preferences?: {
        constantTemp?: boolean;
        priorityCold?: boolean;
        tempAlert?: boolean;
        productTypes?: string[];
      };
    };
    slider?: { min?: number; max?: number; step?: number };
  };
  checkout?: {
    temp_modes?: Array<{ label: string; val: 'cold' | 'frozen' }>;
  };
}

let configCache: AppConfig | null = null;
let inflight: Promise<AppConfig> | null = null;

export function clearAppConfigCache() {
  configCache = null;
  inflight = null;
}

export async function getAppConfig(force = false): Promise<AppConfig> {
  if (!force && configCache) return configCache;
  if (!force && inflight) return inflight;

  inflight = get<AppConfig>('/app/config')
    .then((config) => {
      configCache = config;
      inflight = null;
      return config;
    })
    .catch((err) => {
      inflight = null;
      throw err;
    });

  return inflight;
}
