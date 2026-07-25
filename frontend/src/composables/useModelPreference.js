import { ref } from "vue";
import { fetchModels } from "../api/models.js";

const STORAGE_KEY = "research-agent:model";

const BUILTIN_DEFAULT = {
  default: { provider: "deepseek", model: "deepseek-v4-pro" },
  providers: [
    {
      id: "deepseek",
      label: "DeepSeek",
      available: true,
      models: [{ id: "deepseek-v4-pro", label: "deepseek-v4-pro" }],
    },
    {
      id: "ollama",
      label: "Ollama",
      available: false,
      error: "无法加载模型列表",
      models: [],
    },
  ],
};

function readStored() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function isSelectable(catalog, provider, model) {
  const p = catalog.providers.find((x) => x.id === provider);
  if (!p || !p.available) return false;
  return p.models.some((m) => m.id === model);
}

export function useModelPreference() {
  const providers = ref(BUILTIN_DEFAULT.providers);
  const selected = ref({ ...BUILTIN_DEFAULT.default });
  const fallbackNotice = ref("");
  const loadingModels = ref(false);

  async function loadModels() {
    loadingModels.value = true;
    fallbackNotice.value = "";
    let catalog = BUILTIN_DEFAULT;
    try {
      catalog = await fetchModels();
      providers.value = catalog.providers;
    } catch {
      providers.value = BUILTIN_DEFAULT.providers;
      fallbackNotice.value = "无法加载模型列表，已使用 DeepSeek 默认项";
    } finally {
      loadingModels.value = false;
    }

    const stored = readStored();
    if (stored && isSelectable(catalog, stored.provider, stored.model)) {
      selected.value = { provider: stored.provider, model: stored.model };
    } else {
      if (stored && (stored.provider !== catalog.default.provider || stored.model !== catalog.default.model)) {
        fallbackNotice.value =
          fallbackNotice.value || "原选模型不可用，已回退到 DeepSeek";
      }
      selected.value = { ...catalog.default };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(selected.value));
    }
  }

  function selectModel(provider, model) {
    selected.value = { provider, model };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(selected.value));
    fallbackNotice.value = "";
  }

  return {
    providers,
    selected,
    fallbackNotice,
    loadingModels,
    loadModels,
    selectModel,
  };
}
