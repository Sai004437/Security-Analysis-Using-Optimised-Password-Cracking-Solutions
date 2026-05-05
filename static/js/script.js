function confetti() {
  try {
    confetti_default({ particleCount: 100, spread: 70, origin: { y: 0.6 } });
  } catch (e) {
    // fallback to canvas-confetti global name
    if (window.confetti) confetti({ particleCount: 100, spread: 70, origin: { y: 0.6 } });
  }
}
// placeholder for charts - individual pages can initialize Chart.js as needed
document.addEventListener('DOMContentLoaded', ()=>{
  // no-op for now
});
