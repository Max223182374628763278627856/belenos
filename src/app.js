(function () {
  var box = document.getElementById("seo-toggle");
  if (!box) return;
  var on = false;
  try { on = localStorage.getItem("belenos-seo") === "1"; } catch (e) {}
  if (/[?&]seo=1/.test(location.search)) on = true;
  box.checked = on;
  document.body.classList.toggle("seo", on);
  box.addEventListener("change", function () {
    document.body.classList.toggle("seo", box.checked);
    try { localStorage.setItem("belenos-seo", box.checked ? "1" : "0"); } catch (e) {}
  });
})();
