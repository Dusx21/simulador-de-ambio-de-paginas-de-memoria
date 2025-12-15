const API = "/api";

/* =========================================================
   ESTADO GLOBAL DE LA SIMULACIÓN
========================================================= */
let simulationSteps = [];
let currentStep = 0;
let playInterval = null;
let comparisonChart = null;


/* =========================================================
   HELPERS
========================================================= */
function getAlgorithm() {
  return document.querySelector('input[name="algo"]:checked').value;
}

function clearUI() {
  document.getElementById("simGrid").innerHTML = "";
  pauseSimulation();
}

/* =========================================================
   EVENTOS DE UI
========================================================= */
document.getElementById("framesRange").addEventListener("input", e => {
  document.getElementById("framesValue").textContent = e.target.value;
});

document.getElementById("btnRun").addEventListener("click", runSimulation);
document.getElementById("btnCompare").addEventListener("click", compareAlgorithms);

document.getElementById("btnPlay").addEventListener("click", playSimulation);
document.getElementById("btnPause").addEventListener("click", pauseSimulation);
document.getElementById("btnNext").addEventListener("click", nextStep);
document.getElementById("btnPrev").addEventListener("click", prevStep);

/* =========================================================
   EJECUTAR SIMULACIÓN
========================================================= */
async function runSimulation() {
  clearUI();

  const reference = document.getElementById("reference").value;
  const frames = parseInt(document.getElementById("framesRange").value);
  const algorithm = getAlgorithm();

  const res = await fetch(`${API}/simulate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      reference_string: reference,
      frames,
      algorithm
    })
  });

  const data = await res.json();
  if (!data.ok) {
    showToast(data.error.message, "error");
    return;
  }

  // Guardar pasos para animación
  simulationSteps = data.result.steps;
  currentStep = 0;

  document.getElementById("stepTotal").textContent = simulationSteps.length;
  updateStepIndicator();

  renderSummaryCards(data.result);
  renderSimulationGrid(simulationSteps, currentStep);
  showToast("Simulation completed successfully", "success");

}

/* =========================================================
   TARJETAS RESUMEN
========================================================= */
function renderSummaryCards(result) {
  document.getElementById("faultsValue").textContent = result.faults;
  document.getElementById("hitsValue").textContent = result.hits;

  const ratio = Math.round(result.hit_rate * 100);
  document.getElementById("hitRatioValue").textContent = ratio + "%";
  document.getElementById("hitRatioBar").style.width = ratio + "%";
}

/* =========================================================
  ANIMACIÓN PASO A PASO
========================================================= */
function updateStepIndicator() {
  document.getElementById("stepCurrent").textContent = currentStep;
}

function playSimulation() {
  if (playInterval) return;

  playInterval = setInterval(() => {
    if (currentStep < simulationSteps.length) {
      currentStep++;
      renderSimulationGrid(simulationSteps, currentStep);
      updateStepIndicator();
    } else {
      pauseSimulation();
    }
  }, 700);
}

function pauseSimulation() {
  clearInterval(playInterval);
  playInterval = null;
}

function nextStep() {
  pauseSimulation();
  if (currentStep < simulationSteps.length) {
    currentStep++;
    renderSimulationGrid(simulationSteps, currentStep);
    updateStepIndicator();
  }
}

function prevStep() {
  pauseSimulation();
  if (currentStep > 0) {
    currentStep--;
    renderSimulationGrid(simulationSteps, currentStep);
    updateStepIndicator();
  }
}

/* =========================================================
   RENDERIZAR GRILLA DE SIMULACIÓN
========================================================= */
function renderSimulationGrid(steps, limit) {
  const grid = document.getElementById("simGrid");
  if (!steps.length) return;

  const visibleSteps = steps.slice(0, limit);
  const framesCount = steps[0].frames_after.length;

  let html = "";

  // Header de pasos
  html += `<div class="flex gap-2 mb-3">
    <div class="w-20"></div>
    ${visibleSteps.map((_, i) =>
      `<div class="w-10 text-center text-xs text-slate-400">${i + 1}</div>`
    ).join("")}
  </div>`;

  // Input row
  html += `<div class="flex gap-2 mb-4">
    <div class="w-20 text-right pr-4 text-xs font-bold">Input</div>
    ${visibleSteps.map(s =>
      `<div class="w-10 h-10 bg-slate-100 rounded flex items-center justify-center font-mono">${s.page}</div>`
    ).join("")}
  </div>`;

  // Frames
  for (let f = 0; f < framesCount; f++) {
    html += `<div class="flex gap-2 mb-2">
      <div class="w-20 text-right pr-4 text-xs">Frame ${f}</div>
      ${visibleSteps.map(s => {
        const value = s.frames_after[f];
        const highlight = s.victim === value && !s.hit;
        return `
          <div class="w-10 h-10 border rounded flex items-center justify-center font-mono
            ${highlight ? "border-primary-500 text-primary-600 font-bold shadow" : ""}">
            ${value ?? ""}
          </div>`;
      }).join("")}
    </div>`;
  }

  // Result dots
  html += `<div class="flex gap-2 mt-3 pt-3 border-t">
    <div class="w-20 text-right pr-4 text-xs font-bold">Result</div>
    ${visibleSteps.map(s =>
      `<div class="w-10 flex justify-center">
        <div class="w-2 h-2 rounded-full ${s.hit ? "bg-success" : "bg-error"}"></div>
      </div>`
    ).join("")}
  </div>`;

  grid.innerHTML = html;
}

/* =========================================================
   COMPARAR ALGORITMOS
========================================================= */
async function compareAlgorithms() {
  const reference = document.getElementById("reference").value;
  const frames = parseInt(document.getElementById("framesRange").value);

  const res = await fetch(`${API}/compare`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      reference_string: reference,
      frames
    })
  });

  const data = await res.json();
  if (!data.ok) {
    showToast(data.error.message, "error");
    return;
  }

  data.comparison.results.forEach(r => {
    if (r.algorithm === "FIFO") {
      document.getElementById("fifoFaultsText").textContent = `${r.faults} Faults`;
      document.getElementById("barFIFO").style.width = r.fault_rate * 100 + "%";
    }
    if (r.algorithm === "LRU") {
      document.getElementById("lruFaultsText").textContent = `${r.faults} Faults`;
      document.getElementById("barLRU").style.width = r.fault_rate * 100 + "%";
    }
    if (r.algorithm === "OPT") {
      document.getElementById("optFaultsText").textContent = `${r.faults} Faults`;
      document.getElementById("barOPT").style.width = r.fault_rate * 100 + "%";
    }
  });
  renderComparisonChart(data.comparison.results);
  showComparisonAlert(data.comparison.best_algorithm);
  showToast("Algorithms compared successfully", "info");

}

document.getElementById("btnBelady").addEventListener("click", runBeladyTest);

async function runBeladyTest() {
  const reference = document.getElementById("reference").value;
  const maxFrames = parseInt(document.getElementById("framesRange").max);

  const beladyNote = document.getElementById("beladyNote");
  beladyNote.textContent = "Running Belady anomaly test...";
  beladyNote.className =
    "mt-4 text-sm bg-slate-100 border border-slate-200 p-3 rounded animate-pulse";

  let previousFaults = null;
  let detected = false;
  let detectedAt = null;

  for (let frames = 1; frames <= maxFrames; frames++) {
    const result = await simulateFIFO(reference, frames);

    if (previousFaults !== null && result.faults > previousFaults) {
      detected = true;
      detectedAt = { from: frames - 1, to: frames };
      break;
    }

    previousFaults = result.faults;
  }

  if (detected) {
    beladyNote.className =
      "mt-4 text-sm bg-yellow-50 border border-yellow-300 p-3 rounded text-yellow-800";
    beladyNote.innerHTML = `
      ⚠️ <strong>Belady's anomaly detected</strong><br>
      Page faults increased when frames changed from
      <strong>${detectedAt.from}</strong> to
      <strong>${detectedAt.to}</strong>.
    `;
  } else {
    beladyNote.className =
      "mt-4 text-sm bg-green-50 border border-green-300 p-3 rounded text-green-800";
    beladyNote.innerHTML = `
      ✅ <strong>No Belady anomaly detected</strong><br>
      Increasing the number of frames did not increase page faults.
    `;
  }
  showToast("Belady anomaly detected using FIFO", "warning");
  showToast("No Belady anomaly detected", "success");

}

async function simulateFIFO(reference, frames) {
  const res = await fetch(`${API}/simulate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      reference_string: reference,
      frames,
      algorithm: "FIFO"
    })
  });

  const data = await res.json();
  if (!data.ok) {
    throw new Error(data.error.message);
  }

  return data.result;
}

function renderComparisonChart(results) {
  const ctx = document.getElementById("comparisonChart").getContext("2d");

  const labels = results.map(r => r.algorithm);
  const faults = results.map(r => r.faults);

  const colors = results.map(r => {
    if (r.algorithm === "OPT") return "#10b981"; // verde
    if (r.algorithm === "LRU") return "#3b82f6"; // azul
    return "#94a3b8"; // gris FIFO
  });

  if (comparisonChart) {
    comparisonChart.destroy();
  }

  comparisonChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: "Page Faults",
        data: faults,
        backgroundColor: colors,
        borderRadius: 8
      }]
    },
    options: {
      responsive: true,
      animation: {
        duration: 900,
        easing: "easeOutQuart"
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => ` ${ctx.raw} faults`
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: { precision: 0 }
        }
      }
    }
  });
}

function showComparisonAlert(bestAlgorithm) {
  const alert = document.getElementById("comparisonAlert");

  if (bestAlgorithm === "OPT") {
    alert.className =
      "mt-4 text-sm bg-green-50 border border-green-300 text-green-800 rounded px-4 py-3 animate-fade-in";
    alert.innerHTML = `
      ⭐ <strong>Optimal algorithm performs best</strong><br>
      It results in the lowest number of page faults.
    `;
  } else {
    alert.className =
      "mt-4 text-sm bg-blue-50 border border-blue-300 text-blue-800 rounded px-4 py-3 animate-fade-in";
    alert.innerHTML = `
      ℹ️ <strong>${bestAlgorithm}</strong> performed best for this workload.
    `;
  }

  alert.classList.remove("hidden");
}

/* =========================================================
   🔔 TOASTS / ALERTAS ANIMADAS (FASE E)
========================================================= */
function showToast(message, type = "info") {
  const container = document.getElementById("toastContainer");
  if (!container) return;

  const colors = {
    success: "bg-green-500",
    error: "bg-red-500",
    warning: "bg-yellow-400 text-slate-900",
    info: "bg-slate-800"
  };

  const toast = document.createElement("div");
  toast.className = `
    ${colors[type]}
    text-white px-4 py-3 rounded-lg shadow-lg
    text-sm font-medium
    transition-all duration-300
  `;
  toast.textContent = message;

  container.appendChild(toast);

  setTimeout(() => {
    toast.classList.add("opacity-0", "translate-x-4");
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}
