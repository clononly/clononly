    (function () {
      function verySlowNetwork() {
        var connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
        if (!connection) return false;
        var type = String(connection.effectiveType || "");
        return type === "slow-2g" || type === "2g";
      }

      function keepPosterVisible() {
        document.documentElement.classList.add("slow-network");
      }

      function showHeroVideo() {
        document.documentElement.classList.remove("slow-network");
      }

      var video = document.querySelector(".hero-video");
      if (video) {
        var retryTimer = null;
        var retryAttempt = 0;

        video.muted = true;
        video.defaultMuted = true;
        video.loop = true;
        video.playsInline = true;
        video.setAttribute("muted", "");
        video.setAttribute("playsinline", "");
        video.setAttribute("loop", "");

        function playHero() {
          if (verySlowNetwork()) keepPosterVisible();
          else showHeroVideo();
          video.muted = true;
          var play = video.play();
          if (play && play.catch) play.catch(function () { scheduleRetry(); });
        }

        function scheduleRetry() {
          if (retryTimer) return;
          var delay = Math.min(8000, 400 * Math.pow(2, retryAttempt));
          retryAttempt += 1;
          retryTimer = window.setTimeout(function () {
            retryTimer = null;
            playHero();
          }, delay);
        }

        function retryNow() {
          if (retryTimer) {
            window.clearTimeout(retryTimer);
            retryTimer = null;
          }
          playHero();
        }

        video.addEventListener("playing", function () {
          retryAttempt = 0;
          if (!verySlowNetwork()) showHeroVideo();
        });
        video.addEventListener("canplay", retryNow);
        video.addEventListener("ended", function () {
          video.currentTime = 0;
          playHero();
        });
        video.addEventListener("stalled", scheduleRetry);
        video.addEventListener("waiting", scheduleRetry);
        video.addEventListener("error", scheduleRetry);

        document.addEventListener("visibilitychange", function () {
          if (document.visibilityState === "visible") retryNow();
        });
        window.addEventListener("online", retryNow);

        function retryOnGesture() {
          retryNow();
          window.removeEventListener("touchstart", retryOnGesture);
          window.removeEventListener("click", retryOnGesture);
          window.removeEventListener("scroll", retryOnGesture);
        }
        window.addEventListener("touchstart", retryOnGesture, { passive: true });
        window.addEventListener("click", retryOnGesture);
        window.addEventListener("scroll", retryOnGesture, { passive: true });

        var connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
        if (connection && connection.addEventListener) {
          connection.addEventListener("change", retryNow);
        }

        if (verySlowNetwork()) keepPosterVisible();
        playHero();
      }


      var previewAudio = new Audio();
      var previewButton = null;

      function setPreviewState(button, playing, paused) {
        if (!button) return;
        button.classList.toggle("is-playing", playing);
        button.classList.toggle("is-paused", paused);
        button.setAttribute("aria-pressed", playing ? "true" : "false");
        var title = button.getAttribute("data-title") || "preview";
        button.setAttribute("aria-label", (playing ? "Pause " : "Play ") + title + " preview");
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

      var form = document.getElementById("mc-form");
      var email = document.getElementById("email");
      var btn = document.getElementById("btn-text");
      var status = document.getElementById("success");

      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var value = email.value.trim();
        if (!value || value.indexOf("@") === -1) {
          status.hidden = false;
          status.textContent = "Enter a valid email.";
          status.scrollIntoView({ block: "nearest" });
          email.focus();
          return;
        }

        btn.disabled = true;
        btn.textContent = "Sending";
        status.hidden = true;

        window.mcCb = function (data) {
          btn.disabled = false;
          btn.textContent = "Subscribe";
          status.hidden = false;
          if (data && data.result === "success") {
            form.querySelector(".field").style.opacity = "0.45";
            form.querySelector(".field").style.pointerEvents = "none";
            status.textContent = "You’re in. Watch your inbox.";
          } else {
            var msg = data && data.msg ? String(data.msg).replace(/<[^>]*>/g, "").replace(/^\d+\s*-\s*/, "").substring(0, 90) : "Please try again.";
            status.textContent = msg;
          }
          status.scrollIntoView({ block: "nearest" });
        };

        var s = document.createElement("script");
        s.src = "https://gmail.us5.list-manage.com/subscribe/post-json?u=1d998699e582aafed45629b3b&id=70fc43841b&f_id=0052f2e0f0&EMAIL=" + encodeURIComponent(value) + "&c=mcCb";
        s.onerror = function () {
          btn.disabled = false;
          btn.textContent = "Subscribe";
          status.hidden = false;
          status.textContent = "Please try again.";
          status.scrollIntoView({ block: "nearest" });
        };
        document.head.appendChild(s);
      });

      var galleryPhotos = [{"src": "images/gallery/clon-only-navy-coat-dusk-1800.jpg", "srcset": "images/gallery/clon-only-navy-coat-dusk-640.jpg 640w, images/gallery/clon-only-navy-coat-dusk-1080.jpg 1080w, images/gallery/clon-only-navy-coat-dusk-1600.jpg 1600w, images/gallery/clon-only-navy-coat-dusk-1800.jpg 1800w", "webp": "images/gallery/clon-only-navy-coat-dusk-640.webp 640w, images/gallery/clon-only-navy-coat-dusk-1080.webp 1080w, images/gallery/clon-only-navy-coat-dusk-1600.webp 1600w, images/gallery/clon-only-navy-coat-dusk-1800.webp 1800w", "avif": "images/gallery/clon-only-navy-coat-dusk-640.avif 640w, images/gallery/clon-only-navy-coat-dusk-1080.avif 1080w, images/gallery/clon-only-navy-coat-dusk-1600.avif 1600w, images/gallery/clon-only-navy-coat-dusk-1800.avif 1800w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a navy coat and flat cap by a wall at dusk", "caption": "Navy coat at dusk", "width": 1800, "height": 2400}, {"src": "images/gallery/clon-only-sequin-teddy-1920.jpg", "srcset": "images/gallery/clon-only-sequin-teddy-640.jpg 640w, images/gallery/clon-only-sequin-teddy-1080.jpg 1080w, images/gallery/clon-only-sequin-teddy-1600.jpg 1600w, images/gallery/clon-only-sequin-teddy-1920.jpg 1920w", "webp": "images/gallery/clon-only-sequin-teddy-640.webp 640w, images/gallery/clon-only-sequin-teddy-1080.webp 1080w, images/gallery/clon-only-sequin-teddy-1600.webp 1600w, images/gallery/clon-only-sequin-teddy-1920.webp 1920w", "avif": "images/gallery/clon-only-sequin-teddy-640.avif 640w, images/gallery/clon-only-sequin-teddy-1080.avif 1080w, images/gallery/clon-only-sequin-teddy-1600.avif 1600w, images/gallery/clon-only-sequin-teddy-1920.avif 1920w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a sequin top holding a teddy bear, from the 00:00am cover shoot", "caption": "00:00am cover shoot", "width": 1920, "height": 2400}, {"src": "images/gallery/clon-only-green-sweater-cap-1350.jpg", "srcset": "images/gallery/clon-only-green-sweater-cap-640.jpg 640w, images/gallery/clon-only-green-sweater-cap-1080.jpg 1080w, images/gallery/clon-only-green-sweater-cap-1350.jpg 1350w", "webp": "images/gallery/clon-only-green-sweater-cap-640.webp 640w, images/gallery/clon-only-green-sweater-cap-1080.webp 1080w, images/gallery/clon-only-green-sweater-cap-1350.webp 1350w", "avif": "images/gallery/clon-only-green-sweater-cap-640.avif 640w, images/gallery/clon-only-green-sweater-cap-1080.avif 1080w, images/gallery/clon-only-green-sweater-cap-1350.avif 1350w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a close portrait wearing a green sweater and flat cap", "caption": "Green sweater", "width": 1350, "height": 2400}, {"src": "images/gallery/clon-only-stadium-seats-1350.jpg", "srcset": "images/gallery/clon-only-stadium-seats-640.jpg 640w, images/gallery/clon-only-stadium-seats-1080.jpg 1080w, images/gallery/clon-only-stadium-seats-1350.jpg 1350w", "webp": "images/gallery/clon-only-stadium-seats-640.webp 640w, images/gallery/clon-only-stadium-seats-1080.webp 1080w, images/gallery/clon-only-stadium-seats-1350.webp 1350w", "avif": "images/gallery/clon-only-stadium-seats-640.avif 640w, images/gallery/clon-only-stadium-seats-1080.avif 1080w, images/gallery/clon-only-stadium-seats-1350.avif 1350w", "alt": "Clon Only, Tanzanian Afrobeats artist, seated in stadium seats in a green sweater", "caption": "Stadium seats", "width": 1350, "height": 2400}, {"src": "images/gallery/clon-only-stadium-phone-1350.jpg", "srcset": "images/gallery/clon-only-stadium-phone-640.jpg 640w, images/gallery/clon-only-stadium-phone-1080.jpg 1080w, images/gallery/clon-only-stadium-phone-1350.jpg 1350w", "webp": "images/gallery/clon-only-stadium-phone-640.webp 640w, images/gallery/clon-only-stadium-phone-1080.webp 1080w, images/gallery/clon-only-stadium-phone-1350.webp 1350w", "avif": "images/gallery/clon-only-stadium-phone-640.avif 640w, images/gallery/clon-only-stadium-phone-1080.avif 1080w, images/gallery/clon-only-stadium-phone-1350.avif 1350w", "alt": "Clon Only, Tanzanian Afrobeats artist, looking at a phone while seated in stadium seats", "caption": "In the stands", "width": 1350, "height": 2400}, {"src": "images/gallery/clon-only-studio-sunglasses-640.jpg", "srcset": "images/gallery/clon-only-studio-sunglasses-640.jpg 640w", "webp": "images/gallery/clon-only-studio-sunglasses-640.webp 640w", "avif": "images/gallery/clon-only-studio-sunglasses-640.avif 640w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a studio portrait wearing sunglasses against a black background", "caption": "Studio portrait", "width": 640, "height": 640}, {"src": "images/gallery/clon-only-hooded-smoke-1080.jpg", "srcset": "images/gallery/clon-only-hooded-smoke-640.jpg 640w, images/gallery/clon-only-hooded-smoke-1080.jpg 1080w", "webp": "images/gallery/clon-only-hooded-smoke-640.webp 640w, images/gallery/clon-only-hooded-smoke-1080.webp 1080w", "avif": "images/gallery/clon-only-hooded-smoke-640.avif 640w, images/gallery/clon-only-hooded-smoke-1080.avif 1080w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a grainy black-and-white hooded portrait with smoke", "caption": "Hooded, in smoke", "width": 1080, "height": 1080}, {"src": "images/gallery/clon-only-wicker-chair-polo-1350.jpg", "srcset": "images/gallery/clon-only-wicker-chair-polo-640.jpg 640w, images/gallery/clon-only-wicker-chair-polo-1080.jpg 1080w, images/gallery/clon-only-wicker-chair-polo-1350.jpg 1350w", "webp": "images/gallery/clon-only-wicker-chair-polo-640.webp 640w, images/gallery/clon-only-wicker-chair-polo-1080.webp 1080w, images/gallery/clon-only-wicker-chair-polo-1350.webp 1350w", "avif": "images/gallery/clon-only-wicker-chair-polo-640.avif 640w, images/gallery/clon-only-wicker-chair-polo-1080.avif 1080w, images/gallery/clon-only-wicker-chair-polo-1350.avif 1350w", "alt": "Clon Only, Tanzanian Afrobeats artist, seated in a wicker chair in a striped polo and creepers", "caption": "Wicker chair", "width": 1350, "height": 2400}, {"src": "images/gallery/clon-only-wicker-chair-side-1350.jpg", "srcset": "images/gallery/clon-only-wicker-chair-side-640.jpg 640w, images/gallery/clon-only-wicker-chair-side-1080.jpg 1080w, images/gallery/clon-only-wicker-chair-side-1350.jpg 1350w", "webp": "images/gallery/clon-only-wicker-chair-side-640.webp 640w, images/gallery/clon-only-wicker-chair-side-1080.webp 1080w, images/gallery/clon-only-wicker-chair-side-1350.webp 1350w", "avif": "images/gallery/clon-only-wicker-chair-side-640.avif 640w, images/gallery/clon-only-wicker-chair-side-1080.avif 1080w, images/gallery/clon-only-wicker-chair-side-1350.avif 1350w", "alt": "Clon Only, Tanzanian Afrobeats artist, seated in a wicker chair, cropped side angle", "caption": "Side angle", "width": 1350, "height": 2400}, {"src": "images/gallery/clon-only-green-beanie-hand-1800.jpg", "srcset": "images/gallery/clon-only-green-beanie-hand-640.jpg 640w, images/gallery/clon-only-green-beanie-hand-1080.jpg 1080w, images/gallery/clon-only-green-beanie-hand-1600.jpg 1600w, images/gallery/clon-only-green-beanie-hand-1800.jpg 1800w", "webp": "images/gallery/clon-only-green-beanie-hand-640.webp 640w, images/gallery/clon-only-green-beanie-hand-1080.webp 1080w, images/gallery/clon-only-green-beanie-hand-1600.webp 1600w, images/gallery/clon-only-green-beanie-hand-1800.webp 1800w", "avif": "images/gallery/clon-only-green-beanie-hand-640.avif 640w, images/gallery/clon-only-green-beanie-hand-1080.avif 1080w, images/gallery/clon-only-green-beanie-hand-1600.avif 1600w, images/gallery/clon-only-green-beanie-hand-1800.avif 1800w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a green beanie with an outstretched hand in the foreground", "caption": "Green beanie", "width": 1800, "height": 2400}, {"src": "images/gallery/clon-only-green-beanie-fist-1800.jpg", "srcset": "images/gallery/clon-only-green-beanie-fist-640.jpg 640w, images/gallery/clon-only-green-beanie-fist-1080.jpg 1080w, images/gallery/clon-only-green-beanie-fist-1600.jpg 1600w, images/gallery/clon-only-green-beanie-fist-1800.jpg 1800w", "webp": "images/gallery/clon-only-green-beanie-fist-640.webp 640w, images/gallery/clon-only-green-beanie-fist-1080.webp 1080w, images/gallery/clon-only-green-beanie-fist-1600.webp 1600w, images/gallery/clon-only-green-beanie-fist-1800.webp 1800w", "avif": "images/gallery/clon-only-green-beanie-fist-640.avif 640w, images/gallery/clon-only-green-beanie-fist-1080.avif 1080w, images/gallery/clon-only-green-beanie-fist-1600.avif 1600w, images/gallery/clon-only-green-beanie-fist-1800.avif 1800w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a green beanie with a fist toward the camera", "caption": "Toward the camera", "width": 1800, "height": 2400}, {"src": "images/gallery/clon-only-exhaling-smoke-1080.jpg", "srcset": "images/gallery/clon-only-exhaling-smoke-640.jpg 640w, images/gallery/clon-only-exhaling-smoke-1080.jpg 1080w", "webp": "images/gallery/clon-only-exhaling-smoke-640.webp 640w, images/gallery/clon-only-exhaling-smoke-1080.webp 1080w", "avif": "images/gallery/clon-only-exhaling-smoke-640.avif 640w, images/gallery/clon-only-exhaling-smoke-1080.avif 1080w", "alt": "Clon Only, Tanzanian Afrobeats artist, in a grainy black-and-white portrait exhaling smoke", "caption": "Exhaling smoke", "width": 1080, "height": 1349}];
      var lightbox = document.getElementById("lightbox");
      var lightboxImage = document.getElementById("lightbox-image");
      var lightboxAvif = document.getElementById("lightbox-avif");
      var lightboxWebp = document.getElementById("lightbox-webp");
      var lightboxCaption = document.getElementById("lightbox-caption");
      var lightboxIndex = 0;
      var lightboxOpener = null;
      var touchX = null;

      function showPhoto(index) {
        lightboxIndex = (index + galleryPhotos.length) % galleryPhotos.length;
        var photo = galleryPhotos[lightboxIndex];
        lightboxAvif.srcset = photo.avif;
        lightboxWebp.srcset = photo.webp;
        lightboxImage.src = photo.src;
        lightboxImage.srcset = photo.srcset;
        lightboxImage.sizes = "100vw";
        lightboxImage.alt = photo.alt;
        lightboxImage.width = photo.width;
        lightboxImage.height = photo.height;
        lightboxCaption.textContent = photo.caption;
      }

      function openLightbox(index, opener) {
        lightboxOpener = opener || null;
        showPhoto(index);
        lightbox.hidden = false;
        document.body.classList.add("lightbox-open");
        lightbox.querySelector(".lightbox-close").focus();
      }

      function closeLightbox() {
        lightbox.hidden = true;
        document.body.classList.remove("lightbox-open");
        if (lightboxOpener) lightboxOpener.focus();
      }

      var galleryTrack = document.getElementById("gallery-track");
      var galleryCount = document.getElementById("gallery-count");
      var galleryShots = Array.prototype.slice.call(galleryTrack.querySelectorAll(".shot"));
      var galleryIndex = 0;
      var galleryPointerX = null;
      var galleryMoved = false;

      function padCount(value) {
        return value < 10 ? "0" + value : String(value);
      }

      function setGalleryIndex(index) {
        galleryIndex = Math.max(0, Math.min(galleryShots.length - 1, index));
        galleryShots.forEach(function (shot, shotIndex) {
          shot.classList.toggle("is-active", shotIndex === galleryIndex);
        });
        galleryCount.textContent = padCount(galleryIndex + 1) + " / " + padCount(galleryShots.length);
      }

      function scrollGalleryTo(index) {
        setGalleryIndex(index);
        var shot = galleryShots[galleryIndex];
        var left = shot.offsetLeft - (galleryTrack.clientWidth - shot.clientWidth) / 2;
        galleryTrack.scrollTo({ left: left, behavior: "smooth" });
      }

      function syncGalleryIndex() {
        var midpoint = galleryTrack.scrollLeft + galleryTrack.clientWidth / 2;
        var closest = 0;
        var closestDistance = Infinity;
        galleryShots.forEach(function (shot, shotIndex) {
          var center = shot.offsetLeft + shot.clientWidth / 2;
          var distance = Math.abs(center - midpoint);
          if (distance < closestDistance) {
            closestDistance = distance;
            closest = shotIndex;
          }
        });
        setGalleryIndex(closest);
      }

      galleryTrack.addEventListener("scroll", syncGalleryIndex, { passive: true });
      galleryTrack.addEventListener("pointerdown", function (event) {
        galleryPointerX = event.clientX;
        galleryMoved = false;
      });
      galleryTrack.addEventListener("pointermove", function (event) {
        if (galleryPointerX !== null && Math.abs(event.clientX - galleryPointerX) > 8) galleryMoved = true;
      });
      document.querySelector(".gallery-prev").addEventListener("click", function () {
        scrollGalleryTo(galleryIndex - 1);
      });
      document.querySelector(".gallery-next").addEventListener("click", function () {
        scrollGalleryTo(galleryIndex + 1);
      });
      setGalleryIndex(0);

      document.querySelectorAll(".shot").forEach(function (button) {
        button.addEventListener("click", function () {
          if (galleryMoved) return;
          openLightbox(Number(button.getAttribute("data-index")), button);
        });
      });

      lightbox.querySelector(".lightbox-close").addEventListener("click", closeLightbox);
      lightbox.querySelector(".lightbox-prev").addEventListener("click", function () { showPhoto(lightboxIndex - 1); });
      lightbox.querySelector(".lightbox-next").addEventListener("click", function () { showPhoto(lightboxIndex + 1); });

      lightbox.addEventListener("click", function (event) {
        if (event.target === lightbox) closeLightbox();
      });

      document.addEventListener("keydown", function (event) {
        if (lightbox.hidden) {
          if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
          if (event.target && (event.target.tagName === "INPUT" || event.target.tagName === "TEXTAREA")) return;
          var galleryBox = document.getElementById("gallery").getBoundingClientRect();
          if (galleryBox.bottom < 80 || galleryBox.top > window.innerHeight - 80) return;
          event.preventDefault();
          scrollGalleryTo(galleryIndex + (event.key === "ArrowRight" ? 1 : -1));
          return;
        }
        if (event.key === "Escape") closeLightbox();
        if (event.key === "ArrowLeft") showPhoto(lightboxIndex - 1);
        if (event.key === "ArrowRight") showPhoto(lightboxIndex + 1);
        if (event.key === "Tab") {
          var focusable = lightbox.querySelectorAll("button");
          var first = focusable[0];
          var last = focusable[focusable.length - 1];
          if (event.shiftKey && document.activeElement === first) {
            event.preventDefault();
            last.focus();
          } else if (!event.shiftKey && document.activeElement === last) {
            event.preventDefault();
            first.focus();
          }
        }
      });

      lightbox.addEventListener("touchstart", function (event) {
        touchX = event.changedTouches[0].clientX;
      }, { passive: true });

      lightbox.addEventListener("touchend", function (event) {
        if (touchX === null) return;
        var delta = event.changedTouches[0].clientX - touchX;
        touchX = null;
        if (Math.abs(delta) < 40) return;
        showPhoto(lightboxIndex + (delta < 0 ? 1 : -1));
      }, { passive: true });
    })();
  