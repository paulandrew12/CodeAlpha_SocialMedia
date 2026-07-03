// ConnectHub JS: AJAX like + follow toggles (no page reload).
(function () {
  "use strict";

  function getCookie(name) {
    const match = document.cookie.match("(^|;)\\s*" + name + "\\s*=\\s*([^;]+)");
    return match ? match.pop() : "";
  }

  function post(url) {
    return fetch(url, {
      method: "POST",
      headers: {
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRFToken": getCookie("csrftoken"),
      },
    }).then((r) => r.json());
  }

  // Like toggles — update heart + count in place.
  document.querySelectorAll(".like-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      post(btn.getAttribute("data-url"))
        .then((data) => {
          if (!data.ok) return;
          const icon = btn.querySelector("i");
          const count = btn.querySelector(".like-count");
          if (icon) {
            icon.classList.toggle("bi-heart-fill", data.liked);
            icon.classList.toggle("text-danger", data.liked);
            icon.classList.toggle("bi-heart", !data.liked);
          }
          if (count) count.textContent = data.like_count;
        })
        .catch(() => {});
    });
  });

  // "Who to follow" buttons — flip label in place.
  document.querySelectorAll(".follow-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      post(btn.getAttribute("data-url"))
        .then((data) => {
          if (!data.ok) return;
          btn.textContent = data.following ? "Following" : "Follow";
          btn.classList.toggle("btn-outline-primary", !data.following);
          btn.classList.toggle("btn-outline-secondary", data.following);
        })
        .catch(() => {});
    });
  });
})();
