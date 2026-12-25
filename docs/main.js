(function () {
  "use strict";

  var FALLBACK_ORIGIN = "https://toolbox.eunofield.com";

  function getLlmsUrl() {
    var origin = window.location.origin;
    if (!origin || origin === "null" || window.location.protocol === "file:") {
      origin = FALLBACK_ORIGIN;
    }
    return origin.replace(/\/+$/, "") + "/llms.txt";
  }

  function buildAgentPrompt() {
    return (
      "请先阅读这份经过核验的 AI 工具箱索引（" +
      getLlmsUrl() +
      "），再结合你自己的知识，帮我为下面的任务选择合适的工具并给出执行步骤。我的任务是："
    );
  }

  function copyTextFallback(text) {
    var textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.top = "-9999px";
    textarea.style.left = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();
    var ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (_err) {
      ok = false;
    }
    document.body.removeChild(textarea);
    return ok;
  }

  function setupCopyPrompt() {
    var btn = document.getElementById("copy-agent-prompt");
    var feedback = document.getElementById("copy-feedback");
    var preview = document.getElementById("prompt-preview-text");
    if (preview) {
      preview.textContent = buildAgentPrompt();
    }
    if (!btn) return;

    btn.addEventListener("click", function () {
      var promptText = buildAgentPrompt();
      var onDone = function (success) {
        if (!feedback) return;
        if (success) {
          feedback.textContent = "已复制，可直接粘贴给 AI 助手。";
        } else {
          feedback.textContent = "当前环境限制自动复制，请手动复制下方提示词。";
        }
      };

      if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
        navigator.clipboard.writeText(promptText).then(
          function () { onDone(true); },
          function () { onDone(copyTextFallback(promptText)); }
        );
      } else {
        onDone(copyTextFallback(promptText));
      }
    });
  }

  function setupToolFilter() {
    var searchInput = document.getElementById("tool-search");
    var filterButtons = Array.prototype.slice.call(document.querySelectorAll(".filter-btn"));
    var rows = Array.prototype.slice.call(document.querySelectorAll("#tool-table tbody tr"));
    var emptyState = document.getElementById("tool-empty");
    if (!rows.length) return;

    var activeCategory = "全部";

    function applyFilter() {
      var query = searchInput ? searchInput.value.trim().toLowerCase() : "";
      var visibleCount = 0;

      rows.forEach(function (row) {
        var cat = row.getAttribute("data-category") || "";
        var searchText = row.getAttribute("data-search") || "";
        var matchCat = activeCategory === "全部" || cat === activeCategory;
        var matchQuery = !query || searchText.indexOf(query) !== -1;
        var show = matchCat && matchQuery;
        row.hidden = !show;
        if (show) visibleCount += 1;
      });

      if (emptyState) {
        emptyState.hidden = visibleCount > 0;
      }
    }

    filterButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        activeCategory = btn.getAttribute("data-filter") || "全部";
        filterButtons.forEach(function (b) {
          var isCurrent = b === btn;
          b.classList.toggle("is-active", isCurrent);
          b.setAttribute("aria-pressed", isCurrent ? "true" : "false");
        });
        applyFilter();
      });
    });

    if (searchInput) {
      searchInput.addEventListener("input", applyFilter);
    }
  }

  setupCopyPrompt();
  setupToolFilter();
})();
