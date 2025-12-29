/*************************************************
 * GLOBALS
 *************************************************/
let currentRange = "day";
const DATA = window.DASHBOARD_DATA;
const COST_DATA = window.COST_DATA;

/*************************************************
 * SIDEBAR SECTION SWITCH
 *************************************************/
document.querySelectorAll(".sidebar a").forEach(link => {
  link.onclick = () => {
    document.querySelectorAll(".sidebar a").forEach(l => l.classList.remove("active"));
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));

    link.classList.add("active");
    document.getElementById(link.dataset.target).classList.add("active");
       if (link.dataset.target === "dashboard") {
      gsap.set("#dashboard .card", { clearProps: "all" });
      animateDashboard();
    }
  };
});

/*************************************************
 * RANGE TOGGLE (DAY / MONTH / YEAR)
 *************************************************/
document.querySelectorAll(".toggle button").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll(".toggle button").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");

    currentRange = btn.dataset.range;

    renderUsage();
    renderCost();
  };
});

/*************************************************
 * COMMON CHART OPTIONS
 *************************************************/
function commonOptions(xLabel, yLabel, unit) {
  return {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 1200, easing: "easeOutQuart" },
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: ctx => `${ctx.parsed.y} ${unit}`
        }
      }
    },
    scales: {
      x: {
        title: {
          display: true,
          text: xLabel,
          color: "#c7d2fe",
          font: { size: 13 }
        },
        ticks: { color: "#94a3b8" },
        grid: { color: "rgba(255,255,255,0.05)" }
      },
      y: {
        title: {
          display: true,
          text: `${yLabel} (${unit})`,
          color: "#c7d2fe",
          font: { size: 13 }
        },
        ticks: {
          color: "#94a3b8",
          callback: v => `${v}`
        },
        grid: { color: "rgba(255,255,255,0.08)" }
      }
    }
  };
}

/*************************************************
 * USAGE LINE CHART
 *************************************************/
let usageChart;

function renderUsage() {
  if (usageChart) usageChart.destroy();

  usageChart = new Chart(document.getElementById("usageChart"), {
    type: "line",
    data: {
      labels: Object.keys(DATA[currentRange]),
      datasets: [{
        label: "Energy Usage",
        data: Object.values(DATA[currentRange]),
        borderColor: "#3df5c6",
        backgroundColor: "rgba(61,245,198,0.15)",
        tension: 0.35,
        pointRadius: 4,
        pointBackgroundColor: "#3df5c6",
        fill: true
      }]
    },
    options: commonOptions(
      currentRange === "day" ? "Hour of Day" :
      currentRange === "month" ? "Day of Month" : "Month",
      "Energy Usage",
      "kWh"
    )
  });
}

/*************************************************
 * COST BAR CHART (FIXED)
 *************************************************/
let costChart;

function renderCost() {
  if (costChart) costChart.destroy();

  costChart = new Chart(document.getElementById("costChart"), {
    type: "bar",
    data: {
      labels: Object.keys(COST_DATA[currentRange]),
      datasets: [{
        label: "Cost",
        data: Object.values(COST_DATA[currentRange]),
        backgroundColor: "#22d3ee",
        borderRadius: 6,
        barThickness: 22
      }]
    },
    options: {
  ...commonOptions(
    currentRange === "day" ? "Hour of Day" :
    currentRange === "month" ? "Day of Month" : "Month",
    "Cost",
    "₹"
  ),
  scales: {
    y: {
      beginAtZero: true,
      ticks: {
        color: "#94a3b8",
        callback: v => `₹${v}`
      }
    }
  }
}
  });
}

/*************************************************
 * APPLIANCES BAR CHART
 *************************************************/
new Chart(document.getElementById("applianceChart"), {
  type: "bar",
  data: {
    labels: Object.keys(DATA.appliances || {}),
    datasets: [{
      label: "Energy Usage",
      data: Object.values(DATA.appliances || {}),
      backgroundColor: "#a855f7",
      borderRadius: 6,
      barThickness: 26
    }]
  },
  options: commonOptions("Appliance Type", "Energy Usage", "kWh")
});

/*************************************************
 * CARBON EMISSIONS LINE CHART
 *************************************************/
new Chart(document.getElementById("carbonChart"), {
  type: "line",
  data: {
    labels: Object.keys(DATA.month),
    datasets: [{
      label: "Carbon Emissions",
      data: Object.values(DATA.month),
      borderColor: "#fde047",
      backgroundColor: "rgba(253,224,71,0.15)",
      tension: 0.35,
      pointRadius: 4,
      fill: true
    }]
  },
  options: commonOptions("Day of Month", "Carbon Emissions", "kg CO₂")
});

/*************************************************
 * INITIAL RENDER
 *************************************************/
renderUsage();
renderCost();

/*************************************************
 * GSAP ENTRY ANIMATION
 *************************************************/
gsap.from(".card", {
  opacity: 0,
  y: 40,
  stagger: 0.12,
  duration: 1.2,
  ease: "power4.out"
});

