__STATE_MANAGER_CODE__;

// ========== 公共 DOM 元素查询 ==========
const ctrlToggle = document.getElementById("ctrlToggle");
const ctrlPanel = document.getElementById("ctrlPanel");
const resetSettings = document.getElementById("resetSettings");
const toggleTheme = document.getElementById("toggleTheme");
const fontSlider = document.getElementById("fontSlider");
const spaceSlider = document.getElementById("spaceSlider");
const widthSlider = document.getElementById("widthSlider");
const fontInput = document.getElementById("fontInput");
const spaceInput = document.getElementById("spaceInput");
const widthInput = document.getElementById("widthInput");
const scrollTopBtn = document.getElementById("scrollTopBtn");
const toggleSaveProgress = document.getElementById("toggleSaveProgress");
const searchInput = document.getElementById("search");
const content = document.getElementById("content");

// 章节页面专属控件（在索引页面中为 null，所有引用处需判空）
const toggleSync = document.getElementById("toggleSync");
const positionSlider = document.getElementById("positionSlider");
const posInput = document.getElementById("posInput");
const clickActionSel = document.getElementById("clickAction");
const progressFill = document.getElementById("progressFill");

// 分段控件（共有，两种页面都用）
const langMode = document.getElementById("langMode");
const layoutMode = document.getElementById("layoutMode");

// ========== 公共变量和初始化 ==========
let isDarkTheme = true;
let ctrlPanelOpen = false;
// 将保存进度状态集中在 window 对象上，避免在多个模板中重复声明
window.saveReadingProgress = window.saveReadingProgress ?? true;
let saveReadingProgress = window.saveReadingProgress;
let scrollSaveTimer = null;

// 初始化状态管理器
stateManager.init();

// 读取全局初始状态并应用
const __globalInitialState = stateManager.getAll();
isDarkTheme = __globalInitialState.isDarkTheme;
ctrlPanelOpen = __globalInitialState.ctrlPanelOpen || false;
window.saveReadingProgress = __globalInitialState.saveReadingProgress;
saveReadingProgress = window.saveReadingProgress;

// Apply initial settings
document.documentElement.style.setProperty(
  "--font-size",
  __globalInitialState.fontSize + "px",
);
document.documentElement.style.setProperty(
  "--spacing",
  __globalInitialState.spacing,
);
document.documentElement.style.setProperty(
  "--container-width",
  __globalInitialState.containerWidth + "%",
);

// ========== 事件处理 ==========
if (toggleTheme) {
  toggleTheme.addEventListener("click", () => {
    isDarkTheme = !isDarkTheme;
    stateManager.set("isDarkTheme", isDarkTheme);
    syncStateToUI();
  });
}

if (fontSlider) {
  fontSlider.addEventListener("input", (e) => {
    const size = e.target.value;
    if (fontInput) fontInput.value = size;
    document.documentElement.style.setProperty("--font-size", size + "px");
    stateManager.set("fontSize", parseInt(size));
  });
}

if (spaceSlider) {
  spaceSlider.addEventListener("input", (e) => {
    const spacing = e.target.value;
    if (spaceInput) spaceInput.value = spacing;
    document.documentElement.style.setProperty("--spacing", spacing);
    stateManager.set("spacing", parseFloat(spacing));
  });
}

if (widthSlider) {
  widthSlider.addEventListener("input", (e) => {
    const width = e.target.value;
    if (widthInput) widthInput.value = width;
    document.documentElement.style.setProperty(
      "--container-width",
      width + "%",
    );
    stateManager.set("containerWidth", parseInt(width));
  });
}

// 数值输入框事件监听，确保与滑块同步
if (fontInput) {
  fontInput.addEventListener("input", (e) => {
    const size = parseInt(e.target.value);
    if (isNaN(size) || size < 12 || size > 28) return;
    if (fontSlider) fontSlider.value = size;
    document.documentElement.style.setProperty("--font-size", size + "px");
    stateManager.set("fontSize", size);
  });
}

if (spaceInput) {
  spaceInput.addEventListener("input", (e) => {
    const spacing = parseFloat(e.target.value);
    if (isNaN(spacing) || spacing < 0.5 || spacing > 3) return;
    if (spaceSlider) spaceSlider.value = spacing;
    document.documentElement.style.setProperty("--spacing", spacing);
    stateManager.set("spacing", spacing);
  });
}

if (widthInput) {
  widthInput.addEventListener("input", (e) => {
    const width = parseInt(e.target.value);
    if (isNaN(width) || width < 50 || width > 100) return;
    if (widthSlider) widthSlider.value = width;
    document.documentElement.style.setProperty(
      "--container-width",
      width + "%",
    );
    stateManager.set("containerWidth", width);
  });
}

if (posInput) {
  posInput.addEventListener("input", (e) => {
    const percent = parseFloat(e.target.value);
    if (isNaN(percent) || percent < 0 || percent > 100) return;
    if (positionSlider) positionSlider.value = percent;
    // goToPercent 由章节页面定义，使用 typeof 检查避免索引页面报错
    if (typeof goToPercent === "function") {
      if (typeof isUpdatingPositionFromScroll !== "undefined") {
        isUpdatingPositionFromScroll = true;
      }
      goToPercent(percent);
      if (typeof isUpdatingPositionFromScroll !== "undefined") {
        setTimeout(() => {
          isUpdatingPositionFromScroll = false;
        }, 150);
      }
    }
    if (saveReadingProgress) {
      stateManager.set("panelScrollPercent", percent);
    }
  });
}

// ========== 分段控件事件处理 ==========
if (langMode) {
  langMode.addEventListener("click", (e) => {
    const btn = e.target.closest(".ctrl-seg-btn");
    if (!btn) return;
    const mode = btn.dataset.mode;
    if (mode === "cn") {
      if (typeof syncMode !== "undefined") {
        syncMode = false;
        primaryDocIdx = 0;
        stateManager.set("syncMode", false);
        stateManager.set("primaryDocIdx", 0);
        stateManager.set("currentLanguage", "cn");
        if (typeof clearTempOverride === "function") clearTempOverride();
        if (typeof updatePageTitle === "function") updatePageTitle();
        if (typeof render === "function") render();
      } else {
        currentLanguage = "cn";
        stateManager.set("currentLanguage", "cn");
        if (typeof syncIndexToUI === "function") syncIndexToUI();
        if (typeof renderIndex === "function") renderIndex();
      }
    } else if (mode === "dual") {
      syncMode = true;
      primaryDocIdx = 0;
      stateManager.set("syncMode", true);
      stateManager.set("primaryDocIdx", 0);
      if (tempOverrideIdx !== null) clearTempOverride();
      stateManager.set("currentLanguage", "cn");
      if (typeof updatePageTitle === "function") updatePageTitle();
      if (typeof render === "function") render();
    } else if (mode === "en") {
      if (typeof syncMode !== "undefined") {
        syncMode = false;
        primaryDocIdx = 1;
        stateManager.set("syncMode", false);
        stateManager.set("primaryDocIdx", 1);
        if (typeof clearTempOverride === "function") clearTempOverride();
        if (typeof updatePageTitle === "function") updatePageTitle();
        if (typeof render === "function") render();
      } else {
        currentLanguage = "en";
        stateManager.set("currentLanguage", "en");
        if (typeof syncIndexToUI === "function") syncIndexToUI();
        if (typeof renderIndex === "function") renderIndex();
      }
    }
    syncStateToUI();
  });
}

if (layoutMode) {
  layoutMode.addEventListener("click", (e) => {
    const btn = e.target.closest(".ctrl-seg-btn");
    if (!btn) return;
    const layout = btn.dataset.layout;
    if (layout === orientation) return;
    const currentIdx =
      typeof findClosestVisibleIndexToCenter === "function"
        ? findClosestVisibleIndexToCenter()
        : 0;
    orientation = layout;
    stateManager.set("orientation", orientation);
    stateManager.set("userSetOrientation", true);
    Object.keys(pairHeights).forEach((k) => delete pairHeights[k]);
    syncStateToUI();
    if (typeof render === "function") render();
    requestAnimationFrame(() => {
      const targetWrapper = content
        ? content.querySelector(`.pair-wrapper[data-pair='${currentIdx}']`)
        : null;
      if (targetWrapper)
        targetWrapper.scrollIntoView({ behavior: "auto", block: "center" });
    });
  });
}

if (ctrlToggle) {
  ctrlToggle.addEventListener("click", (e) => {
    e.stopPropagation();
    ctrlPanelOpen = !ctrlPanelOpen;
    stateManager.set("ctrlPanelOpen", ctrlPanelOpen);
    if (ctrlPanelOpen && ctrlPanel) {
      _positionPanel();
    }
    syncStateToUI();
  });
}

// 面板定位：相对于开关控件，自动防溢出
function _positionPanel() {
  const toggleRect = ctrlToggle.getBoundingClientRect();
  const panelRect = ctrlPanel.getBoundingClientRect();
  const gap = 8;
  const vw = window.innerWidth;
  const vh = window.innerHeight;

  // 默认在控件上方弹出，右对齐
  let top = toggleRect.top - panelRect.height - gap;
  let left = toggleRect.right - panelRect.width;

  // 水平防溢出：太靠左则左对齐控件
  if (left < 8) {
    left = 8;
  }
  if (left + panelRect.width > vw - 8) {
    left = vw - panelRect.width - 8;
  }

  // 垂直防溢出：上方空间不够则在控件下方弹出
  if (top < 8) {
    top = toggleRect.bottom + gap;
  }
  if (top + panelRect.height > vh - 8) {
    top = vh - panelRect.height - 8;
  }

  ctrlPanel.style.left = Math.round(left) + "px";
  ctrlPanel.style.top = Math.round(top) + "px";
  ctrlPanel.style.right = "auto";
  ctrlPanel.style.bottom = "auto";
}

// 窗口尺寸变化时重定位面板
window.addEventListener("resize", () => {
  if (ctrlPanelOpen && ctrlPanel) {
    _positionPanel();
  }
});

// 点击面板外自动关闭
document.addEventListener("click", (e) => {
  if (
    ctrlPanelOpen &&
    ctrlPanel &&
    !ctrlPanel.contains(e.target) &&
    e.target !== ctrlToggle
  ) {
    ctrlPanelOpen = false;
    stateManager.set("ctrlPanelOpen", false);
    syncStateToUI();
  }
});

if (resetSettings) {
  resetSettings.addEventListener("click", () => {
    if (confirm("Reset all settings to default?")) {
      stateManager.reset();
      location.reload();
    }
  });
}

if (toggleSaveProgress) {
  toggleSaveProgress.addEventListener("click", () => {
    saveReadingProgress = !saveReadingProgress;
    stateManager.set("saveReadingProgress", saveReadingProgress);
    syncStateToUI();
  });
}

if (scrollTopBtn) {
  scrollTopBtn.addEventListener("click", () =>
    window.scrollTo({ top: 0, behavior: "smooth" }),
  );
}

window.addEventListener("scroll", () => {
  if (scrollTopBtn) {
    scrollTopBtn.classList.toggle("show", window.scrollY > 300);
  }
  if (saveReadingProgress) {
    if (scrollSaveTimer) clearTimeout(scrollSaveTimer);
    scrollSaveTimer = setTimeout(() => {
      stateManager.set("scrollTop", Math.round(window.scrollY));
    }, 200);
  }
});

window.addEventListener("beforeunload", () => {
  stateManager.save();
});

// ========== 唯一的 syncStateToUI 函数（覆盖所有控件，null-safe） ==========
function syncStateToUI() {
  const state = stateManager.getAll();

  // 确保 saveReadingProgress 始终从 state 中同步到全局变量
  window.saveReadingProgress = state.saveReadingProgress;
  saveReadingProgress = window.saveReadingProgress;

  // 同步面板展开状态
  if (ctrlPanel) {
    ctrlPanel.classList.toggle("open", state.ctrlPanelOpen);
  }
  if (ctrlToggle) {
    ctrlToggle.classList.toggle("active", state.ctrlPanelOpen);
  }

  // 同步滑块和输入值
  if (fontSlider) {
    fontSlider.value = state.fontSize;
    if (fontInput) fontInput.value = state.fontSize;
    document.documentElement.style.setProperty(
      "--font-size",
      state.fontSize + "px",
    );
  }

  if (spaceSlider) {
    spaceSlider.value = state.spacing;
    if (spaceInput) spaceInput.value = state.spacing;
    document.documentElement.style.setProperty("--spacing", state.spacing);
  }

  if (widthSlider) {
    widthSlider.value = state.containerWidth;
    if (widthInput) widthInput.value = state.containerWidth;
    document.documentElement.style.setProperty(
      "--container-width",
      state.containerWidth + "%",
    );
  }

  if (positionSlider) {
    positionSlider.value = state.panelScrollPercent;
    if (posInput)
      posInput.value = parseFloat(state.panelScrollPercent).toFixed(2);
  }

  // 同步分段控件
  if (langMode) {
    const langBtns = langMode.querySelectorAll(".ctrl-seg-btn");
    langBtns.forEach((btn) => {
      const mode = btn.dataset.mode;
      let isActive = false;
      if (mode === "cn") {
        isActive = state.currentLanguage === "cn" && !state.syncMode;
      } else if (mode === "dual") {
        isActive = !!state.syncMode;
      } else if (mode === "en") {
        isActive =
          state.currentLanguage === "en" ||
          (!state.syncMode && state.primaryDocIdx === 1);
      }
      btn.classList.toggle("active", isActive);
    });
  }

  if (layoutMode) {
    const layoutBtns = layoutMode.querySelectorAll(".ctrl-seg-btn");
    layoutBtns.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.layout === state.orientation);
    });
  }

  // 同步开关滑块（使用 .on class）
  if (toggleSync) {
    toggleSync.classList.toggle("on", state.syncMode);
  }

  // 同步主题（用开关表示暗色/亮色）
  if (state.isDarkTheme) {
    document.documentElement.classList.remove("light-theme");
  } else {
    document.documentElement.classList.add("light-theme");
  }
  if (toggleTheme) {
    toggleTheme.classList.toggle("on", state.isDarkTheme);
  }

  // 同步阅读进度保存设置
  if (toggleSaveProgress) {
    toggleSaveProgress.classList.toggle("on", state.saveReadingProgress);
  }

  // 同步搜索框
  if (searchInput) {
    searchInput.value = state.searchQuery || "";
  }

  // 同步点击行为选择器
  if (clickActionSel) {
    clickActionSel.value = state.clickAction || "swap";
  }
}

// 初始同步UI
syncStateToUI();
