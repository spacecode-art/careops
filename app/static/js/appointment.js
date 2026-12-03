(function () {
  const facility = document.getElementById("id_facility");
  const service = document.getElementById("id_service");
  if (!facility || !service) return;

  function filterServices() {
    let selectedHidden = false;
    for (const opt of service.options) {
      if (!opt.value) continue;
      const match = !facility.value || opt.dataset.facility === facility.value;
      opt.hidden = !match;
      opt.disabled = !match;
      if (!match && opt.selected) selectedHidden = true;
    }
    if (selectedHidden) service.value = "";
  }

  facility.addEventListener("change", filterServices);
  filterServices();
})();