(function () {
  var box = document.getElementById("ann-toggle");
  if (!box) return;
  var on = true;
  try { on = localStorage.getItem("belenos-ann") !== "0"; } catch (e) {}
  box.checked = on;
  document.body.classList.toggle("no-ann", !on);
  box.addEventListener("change", function () {
    document.body.classList.toggle("no-ann", !box.checked);
    try { localStorage.setItem("belenos-ann", box.checked ? "1" : "0"); } catch (e) {}
  });
})();
