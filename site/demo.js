// The demo page's "Create demo user" button: asks the demo installation for a temporary user
// (POST /api/demo/users, no cookies) and shows its user name and password once.
(function () {
  var DEMO_API = "https://demo.goeasyerp.org/api/demo/users";

  function byId(id) { return document.getElementById(id); }

  function showError(text) {
    var error = byId("demo-user-error");
    error.textContent = text;
    error.hidden = false;
  }

  function formatExpiry(iso) {
    var date = new Date(iso);
    if (isNaN(date.getTime())) return iso;
    try {
      return date.toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
    } catch (e) {
      return date.toLocaleString();
    }
  }

  function copy(button) {
    var target = byId(button.getAttribute("data-copy"));
    if (!target || !navigator.clipboard) return;
    navigator.clipboard.writeText(target.textContent).then(function () {
      var label = button.textContent;
      button.textContent = "Copied";
      setTimeout(function () { button.textContent = label; }, 1500);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var button = byId("create-demo-user");
    if (!button) return;
    byId("demo-user-nojs").hidden = true;
    button.hidden = false;

    var copyButtons = document.querySelectorAll("[data-copy]");
    for (var i = 0; i < copyButtons.length; i++) {
      copyButtons[i].addEventListener("click", function (event) { copy(event.currentTarget); });
    }

    button.addEventListener("click", function () {
      button.disabled = true;
      button.textContent = "Creating…";
      byId("demo-user-error").hidden = true;
      fetch(DEMO_API, { method: "POST", credentials: "omit" })
        .then(function (response) {
          return response.json().catch(function () { return {}; }).then(function (body) {
            return { status: response.status, body: body };
          });
        })
        .then(function (result) {
          var data = result.body && result.body.data;
          if (result.status === 200 && data && data.user_id) {
            byId("demo-user-id").textContent = data.user_id;
            byId("demo-user-password").textContent = data.password;
            byId("demo-user-expires").textContent = formatExpiry(data.expires_at);
            byId("demo-user-result").hidden = false;
            button.hidden = true;
            return;
          }
          if (result.status === 429) {
            showError("You have created several demo users in the last hour. Please use one of them, or try again later.");
          } else {
            showError((result.body && result.body.error) || "The demo user could not be created. Please try again later.");
          }
          button.disabled = false;
          button.textContent = "Create demo user";
        })
        .catch(function () {
          showError("The demo could not be reached. Please try again later.");
          button.disabled = false;
          button.textContent = "Create demo user";
        });
    });
  });
})();
