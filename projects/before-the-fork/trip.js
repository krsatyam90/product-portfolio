'use strict';

function describeTrip(trip, now) {
  if (!trip || typeof trip.label !== 'string' || !Number.isFinite(trip.savedAt))
    return 'No saved exit.';
  const age = now - trip.savedAt;
  if (age < 0 || age >= 600000) return 'Saved note expired. Check station signs or ask staff.';
  return trip.label + ' · Saved ' + Math.floor(age/60000) + ' min ago. Check signs for changes.';
}

if (typeof module !== 'undefined') module.exports = describeTrip;
else {
  const key = 'metro-exit-v1';
  const output = document.getElementById('trip-note');
  let trip;
  try { trip = JSON.parse(localStorage.getItem(key)); } catch {}
  function refreshNote() {
    output.textContent = describeTrip(trip, Date.now());
    if (trip && (Date.now()-trip.savedAt >= 600000 || Date.now()<trip.savedAt)) {
      trip = null;
      try { localStorage.removeItem(key); } catch {}
    }
  }
  document.getElementById('trip').onsubmit = event => {
    event.preventDefault();
    const label = event.target.elements.landmark.value.trim();
    if (!label) return;
    trip = {label, savedAt:Date.now()};
    try { localStorage.setItem(key, JSON.stringify(trip)); }
    catch { document.getElementById('storage').textContent = 'Storage unavailable. Keep this tab open.'; }
    refreshNote();
    event.target.reset();
  };
  document.getElementById('clear-note').onclick = () => {
    trip = null;
    try { localStorage.removeItem(key); }
    catch { document.getElementById('storage').textContent = 'Unable to clear browser storage.'; }
    refreshNote();
  };
  document.addEventListener('visibilitychange',refreshNote);
  setInterval(refreshNote,1000);
  refreshNote();
}
