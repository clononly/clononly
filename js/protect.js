(function () {
  if (window.top !== window.self) {
    try {
      window.top.location = window.self.location;
    } catch (err) {}
  }

  var failedImages = [];
  var reloadWhenOnline = false;

  function backoff(attempt) {
    return Math.min(8000, 500 * Math.pow(2, attempt));
  }

  function retryImage(img) {
    if (!img || img.dataset.retrying === "1") return;
    var attempt = Number(img.dataset.retryCount || "0");
    if (attempt >= 4) return;
    img.dataset.retrying = "1";
    img.dataset.retryCount = String(attempt + 1);
    window.setTimeout(function () {
      var src = img.getAttribute("src");
      var srcset = img.getAttribute("srcset");
      img.dataset.retrying = "0";
      if (srcset) img.setAttribute("srcset", srcset);
      if (src) {
        img.removeAttribute("src");
        img.setAttribute("src", src);
      }
    }, backoff(attempt));
  }

  document.addEventListener("error", function (event) {
    var target = event.target;
    if (!target || target.tagName !== "IMG") return;
    if (failedImages.indexOf(target) === -1) failedImages.push(target);
    retryImage(target);
  }, true);

  window.addEventListener("offline", function () {
    reloadWhenOnline = true;
  });

  window.addEventListener("online", function () {
    failedImages.slice().forEach(function (img) {
      img.dataset.retryCount = "0";
      retryImage(img);
    });
    var video = document.querySelector(".hero-video");
    if (video && video.querySelector("source") && video.paused && !document.documentElement.classList.contains("slow-network")) {
      var play = video.play();
      if (play && play.catch) play.catch(function () {});
    }
    if (reloadWhenOnline) {
      reloadWhenOnline = false;
      window.location.reload();
    }
  });

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("/sw.js").catch(function () {});
    });
  }
})();
