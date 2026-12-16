(function () {
  const raw = typeof monthlyCharts !== "undefined" ? monthlyCharts : "{}";
  let data;
  try { data = typeof raw === "string" ? JSON.parse(raw) : raw; } catch (e) { data = {}; }
  if (typeof Chart === "undefined") return;

  const palette = ["#c62836", "#2563eb", "#16a36a", "#9333ea", "#f59e0b", "#0891b2", "#db2777", "#64748b"];
  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: "bottom", labels: { usePointStyle: true, boxWidth: 8, padding: 15, font: { size: 10 } } },
      tooltip: { intersect: false, mode: "index" }
    }
  };

  function showPreview(noteId, isPreview) {
    const note = document.getElementById(noteId);
    if (note) note.hidden = !isPreview;
  }
  function chart(id, config) {
    const canvas = document.getElementById(id);
    if (canvas) new Chart(canvas, config);
  }
  function hasValues(values) {
    return Array.isArray(values) && values.some(v => Number(v) > 0);
  }
  function weeklyValues(total) {
    if (!total) return [2, 4, 3, 6, 5];
    const weights = [0.16, 0.22, 0.27, 0.20, 0.15];
    const values = weights.map(w => Math.floor(total * w));
    let remainder = total - values.reduce((a, b) => a + b, 0);
    for (let i = 0; remainder > 0; i = (i + 1) % values.length, remainder--) values[i]++;
    return values;
  }
  function metricChart(id, noteId, total, color, label, previewValues) {
    const preview = !(Number(total) > 0);
    showPreview(noteId, preview);
    const values = preview ? previewValues : weeklyValues(Number(total));
    chart(id, {
      type: "line",
      data: {
        labels: ["Week 1", "Week 2", "Week 3", "Week 4", "Week 5"],
        datasets: [{
          label: preview ? label + " (sample preview)" : label,
          data: values,
          borderColor: color,
          backgroundColor: color + "22",
          pointBackgroundColor: color,
          pointRadius: 4,
          pointHoverRadius: 6,
          borderWidth: 2.5,
          fill: true,
          tension: 0.38
        }]
      },
      options: {
        ...baseOptions,
        interaction: { intersect: false, mode: "index" },
        scales: {
          x: { title: { display: true, text: "X-axis: Week of month" }, grid: { display: false } },
          y: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "Y-axis: Count" } }
        }
      }
    });
  }

  const overview = data.overview || { values: [] };
  const totals = overview.values || [0, 0, 0, 0];
  metricChart("donorMetricChart", "donorMetricNote", totals[0] || 0, "#16a36a", "Donors", [2, 3, 4, 3, 6]);
  metricChart("requestMetricChart", "requestMetricNote", totals[1] || 0, "#dc3545", "Requests", [3, 5, 4, 7, 5]);
  metricChart("donationMetricChart", "donationMetricNote", totals[2] || 0, "#2563eb", "Successful donations", [1, 2, 3, 2, 4]);
  metricChart("pendingMetricChart", "pendingMetricNote", totals[3] || 0, "#9333ea", "Pending requests", [2, 3, 2, 4, 3]);

  const groups = data.bloodGroups || { labels: [], values: [] };
  const groupPreview = !hasValues(groups.values);
  showPreview("bloodGroupNote", groupPreview);
  chart("bloodGroupChart", {
    type: "doughnut",
    data: {
      labels: groups.labels && groups.labels.length ? groups.labels : ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
      datasets: [{
        data: groupPreview ? [5, 2, 4, 1, 2, 1, 6, 2] : groups.values,
        backgroundColor: palette,
        borderWidth: 2,
        borderColor: "#fff"
      }]
    },
    options: { ...baseOptions, cutout: "62%", plugins: { ...baseOptions.plugins, legend: { position: "right", labels: { usePointStyle: true, boxWidth: 8, padding: 10, font: { size: 10 } } } } }
  });

  const areas = data.areas || { labels: [], values: [] };
  const areaPreview = !hasValues(areas.values);
  showPreview("areaNote", areaPreview);
  chart("areaChart", {
    type: "bar",
    data: {
      labels: areaPreview ? ["Mirpur", "Uttara", "Dhanmondi", "Mohammadpur", "Badda"] : areas.labels,
      datasets: [{
        label: areaPreview ? "Sample donor count" : "Donors",
        data: areaPreview ? [6, 5, 4, 3, 2] : areas.values,
        backgroundColor: "#0a84ff",
        borderRadius: 6,
        maxBarThickness: 38
      }]
    },
    options: { ...baseOptions, indexAxis: "y", scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "X-axis: Number of donors" } }, y: { grid: { display: false }, title: { display: true, text: "Y-axis: Area" } } } }
  });

  const hospitals = data.hospitals || { labels: [], values: [] };
  const hospitalPreview = !hasValues(hospitals.values);
  showPreview("hospitalNote", hospitalPreview);
  chart("hospitalChart", {
    type: "bar",
    data: {
      labels: hospitalPreview ? ["Dhaka Medical", "Square", "Evercare", "Labaid", "Popular"] : hospitals.labels,
      datasets: [{
        label: hospitalPreview ? "Sample request count" : "Requests",
        data: hospitalPreview ? [5, 4, 3, 2, 1] : hospitals.values,
        backgroundColor: "#8b5cf6",
        borderRadius: 6,
        maxBarThickness: 42
      }]
    },
    options: { ...baseOptions, indexAxis: "y", scales: { x: { beginAtZero: true, ticks: { precision: 0 }, title: { display: true, text: "X-axis: Number of requests" } }, y: { grid: { display: false }, title: { display: true, text: "Y-axis: Hospital" } } } }
  });
})();