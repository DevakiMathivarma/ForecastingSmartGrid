const cards = document.querySelectorAll(".alert-card");
const data = window.ALERT_DATA;

const detail = document.querySelector(".alerts-detail");
const title = document.getElementById("detail-title");
const reasons = document.getElementById("detail-reasons");
const actions = document.getElementById("detail-actions");
const explanation = document.getElementById("chart-explanation");

let chart;

/* Chart logic */
function renderChart(level) {
  const ctx = document.getElementById("alertChart");

  if (chart) chart.destroy();

  let normal = 60;
  let actual = 60;
  let color = "#4fd1ff";
  let text = "";

  if (level === "info") {
    actual = 75;
    color = "#4fd1ff";
    text =
      "Electricity usage remained consistently high, increasing overall cost but not causing immediate grid stress.";
  }

  if (level === "warning") {
    actual = 85;
    color = "#ffd166";
    text =
      "Usage exceeded the normal threshold during peak hours, causing noticeable stress on the grid.";
  }

  if (level === "danger") {
    actual = 95;
    color = "#ff6b6b";
    text =
      "A sudden spike far above the normal range was detected, indicating a possible anomaly or faulty appliance.";
  }

  explanation.textContent = text;

  chart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["Normal Threshold", "Detected Usage"],
      datasets: [{
        data: [normal, actual],
        backgroundColor: ["#2b6a9e", color]
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false }
      },
      scales: {
        y: {
          max: 100,
          ticks: { color: "#ffffff" }
        },
        x: {
          ticks: { color: "#ffffff" }
        }
      }
    }
  });
}

/* Click handling */
cards.forEach(card => {
  card.addEventListener("click", () => {

    cards.forEach(c => c.classList.remove("active"));
    card.classList.add("active");

    const alert = data.find(a => a.id == card.dataset.id);

    title.textContent = alert.title;
    detail.classList.remove("empty");

    reasons.innerHTML = "";
    alert.reasons.forEach(r => {
      const li = document.createElement("li");
      li.textContent = r;
      reasons.appendChild(li);
    });

    actions.innerHTML = "";
    alert.actions.forEach(a => {
      const li = document.createElement("li");
      li.textContent = a;
      actions.appendChild(li);
    });

    renderChart(alert.level);

    gsap.to(detail, {
      x: 0,
      scale: 1,
      opacity: 1,
      duration: 0.4,
      ease: "power2.out"
    });
  });
});

/* Entry animation */
gsap.from(".alert-card", {
  opacity: 0,
  y: 20,
  stagger: 0.12,
  duration: 0.5,
  ease: "power2.out"
});
