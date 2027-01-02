(function () {
  var previewAudio = new Audio();
  var previewButton = null;
  function setPreviewState(button, playing, paused) {
    if (!button) return;
    button.classList.toggle("is-playing", playing);
    button.classList.toggle("is-paused", paused);
    button.setAttribute("aria-pressed", playing ? "true" : "false");
    var label = button.getAttribute("data-title") || "preview";
    button.setAttribute("aria-label", (playing ? "Pause " : "Play ") + label + " preview");
  }
  function stopPreview() {
    previewAudio.pause();
    if (previewButton) {
      var bar = previewButton.querySelector(".preview-progress span");
      if (bar) bar.style.width = "0%";
      setPreviewState(previewButton, false, false);
    }
    previewButton = null;
  }
  document.querySelectorAll(".preview").forEach(function (button) {
    var label = button.getAttribute("aria-label") || "";
    button.setAttribute("data-title", label.replace(/^Play /, "").replace(/ preview$/, ""));
    button.addEventListener("click", function () {
      var src = button.getAttribute("data-preview");
      if (!src) return;
      if (previewButton === button && !previewAudio.paused) {
        previewAudio.pause();
        setPreviewState(button, false, true);
        return;
      }
      if (previewButton === button && previewAudio.paused && previewAudio.currentTime > 0) {
        previewAudio.play();
        setPreviewState(button, true, false);
        return;
      }
      stopPreview();
      previewButton = button;
      previewAudio.src = src;
      previewAudio.play();
      setPreviewState(button, true, false);
    });
  });
  previewAudio.addEventListener("timeupdate", function () {
    if (!previewButton || !previewAudio.duration) return;
    var bar = previewButton.querySelector(".preview-progress span");
    if (bar) bar.style.width = ((previewAudio.currentTime / previewAudio.duration) * 100).toFixed(2) + "%";
  });
  previewAudio.addEventListener("ended", stopPreview);
  previewAudio.addEventListener("error", function () {
    if (!previewButton) return;
    var src = previewButton.getAttribute("data-preview");
    var attempt = Number(previewAudio.dataset.retryCount || "0");
    if (!src || attempt >= 3) {
      stopPreview();
      return;
    }
    previewAudio.dataset.retryCount = String(attempt + 1);
    window.setTimeout(function () {
      previewAudio.src = src;
      previewAudio.play();
    }, 500 * Math.pow(2, attempt));
  });
  window.addEventListener("online", function () {
    if (previewButton && previewAudio.error) {
      previewAudio.dataset.retryCount = "0";
      previewAudio.src = previewButton.getAttribute("data-preview");
      previewAudio.play();
    }
  });
})();
