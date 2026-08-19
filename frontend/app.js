const BACKEND_BASE = "http://127.0.0.1:8000";

const jarvisButton = document.getElementById("jarvisButton");
const status = document.getElementById("status");
const pageLog = document.getElementById("page-log-entries");
const userSelect = document.getElementById("userSelect");
const analyticsEl = document.getElementById("analytics");
const noteText = document.getElementById("noteText");
const historyEl = document.getElementById("history");
const typingIndicator = document.getElementById("typingIndicator");
const waveformEl = document.getElementById("waveform");
const analyticsCanvas = document.getElementById("analyticsChart");

function logPage(message) {
  try {
    if (!pageLog) return;
    const el = document.createElement("div");
    el.textContent = `${new Date().toLocaleTimeString()} - ${message}`;
    pageLog.prepend(el);
    // keep only recent 30
    while (pageLog.children.length > 30) pageLog.removeChild(pageLog.lastChild);
  } catch (e) {
    console.error("logPage error", e);
  }
}

window.addEventListener("error", (ev) => {
  logPage("ERROR: " + (ev.error ? ev.error.message : ev.message));
});

logPage("script loaded");

let conversation = [];

async function loadUsers() {
  try {
    const res = await fetch(`${BACKEND_BASE}/mock/users/u123/profile`);
    if (!res.ok) return;
    const u = await res.json();
    userSelect.innerHTML = "";
    const opt = document.createElement("option");
    opt.value = u.id;
    opt.textContent = `${u.name} — ${u.role}`;
    userSelect.appendChild(opt);
  } catch (e) {
    console.warn("loadUsers failed", e);
  }
}

async function loadNote() {
  try {
    const res = await fetch(`${BACKEND_BASE}/mock/notes/help`);
    if (!res.ok) return;
    const js = await res.json();
    noteText.textContent = js.note || noteText.textContent;
  } catch (e) {
    console.warn("loadNote failed", e);
  }
}

function addHistory(who, text) {
  if (!historyEl) return;
  const div = document.createElement("div");
  div.className = `entry ${who === "user" ? "user" : "jarvis"}`;
  div.textContent = `${who === "user" ? "You" : "JARVIS"}: ${text}`;
  historyEl.prepend(div);
  while (historyEl.children.length > 40)
    historyEl.removeChild(historyEl.lastChild);
}

loadUsers();
loadNote();

// Waveform animation: simple bars
let _waveInterval = null;
function startWaveform() {
  if (!waveformEl) return;
  waveformEl.innerHTML = '';
  const bars = 40;
  for (let i = 0; i < bars; i++) {
    const b = document.createElement('div');
    b.style.display = 'inline-block';
    b.style.width = `${100/bars}%`;
    b.style.height = '8px';
    b.style.marginRight = '1px';
    b.style.background = 'linear-gradient(180deg, rgba(0,230,184,0.18), rgba(0,0,0,0.05))';
    b.style.verticalAlign = 'bottom';
    b.style.borderRadius = '2px';
    waveformEl.appendChild(b);
  }

  _waveInterval = setInterval(() => {
    const children = waveformEl.children;
    for (let i = 0; i < children.length; i++) {
      const h = 6 + Math.round(Math.random() * 50);
      children[i].style.height = h + 'px';
      children[i].style.opacity = 0.5 + Math.random() * 0.5;
    }
  }, 120);
}

function stopWaveform() {
  if (!waveformEl) return;
  if (_waveInterval) clearInterval(_waveInterval);
  _waveInterval = null;
  waveformEl.innerHTML = '';
}

// Chart rendering
let _chart = null;
function renderAnalyticsChart(data) {
  try {
    if (!analyticsCanvas || !window.Chart) return;
    const labels = data.top_channels.map(c => c.name);
    const values = data.top_channels.map(c => c.revenue);
    const ctx = analyticsCanvas.getContext('2d');
    if (_chart) _chart.destroy();
    _chart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{ label: 'Revenue', data: values, backgroundColor: ['#00e6b8','#007aff','#ffb86b'] }]
      },
      options: { responsive:true, maintainAspectRatio:false }
    });
  } catch (e) { console.warn('chart error', e); }
}

jarvisButton.addEventListener("click", async () => {
  logPage("jarvisButton clicked");
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    const recorder = new MediaRecorder(stream);
    const chunks = [];

    recorder.ondataavailable = (event) => {
      chunks.push(event.data);
    };

    recorder.onstart = () => logPage("recording started");
    recorder.onstart = () => startWaveform();

    recorder.onstop = async () => {
      jarvisButton.classList.remove("recording");
      stopWaveform();
      const audioBlob = new Blob(chunks, { type: "audio/webm" });
      stream.getTracks().forEach((track) => track.stop());

      status.textContent = "⏳ JARVIS is thinking...";

      try {
        // show typing indicator while processing
        if (typingIndicator) typingIndicator.hidden = false;
        jarvisButton.classList.add('listening');
        const formData = new FormData();
        formData.append("file", audioBlob, "recording.webm");

        const response = await fetch(`${BACKEND_BASE}/jarvis/audio`, {
          method: "POST",
          body: formData,
        });

        if (!response.ok) throw new Error(`Server error: ${response.status}`);

        const data = await response.json();

        const userTextEl = document.getElementById("userText");
        const jarvisTextEl = document.getElementById("jarvisText");

        if (data.transcript) {
          userTextEl.textContent = `You: ${data.transcript}`;
          addHistory("user", data.transcript);
        }

        jarvisTextEl.textContent = `JARVIS: ${data.response}`;
        status.textContent = data.response;
        addHistory("jarvis", data.response);

        // hide typing indicator
        if (typingIndicator) typingIndicator.hidden = true;
        jarvisButton.classList.remove('listening');

        const playBtn = document.getElementById("playButton");
        const stopBtn = document.getElementById("stopButton");
        const ttsPlayer = document.getElementById("ttsPlayer");

        if (data.tts_url && ttsPlayer) {
          ttsPlayer.hidden = false;
          const src = data.tts_url.startsWith("http")
            ? data.tts_url
            : `${BACKEND_BASE}${data.tts_url}`;
          ttsPlayer.src = src;
          if (playBtn && stopBtn) {
            playBtn.disabled = false;
            stopBtn.disabled = false;
          }
          ttsPlayer
            .play()
            .catch((e) => console.warn("Audio autoplay blocked", e));
        } else if (window.speechSynthesis && data.response) {
          window.speechSynthesis.cancel();
          const utter = new SpeechSynthesisUtterance(data.response);
          window.currentUtterance = utter;
          if (playBtn && stopBtn) {
            playBtn.disabled = false;
            stopBtn.disabled = false;
          }
          try {
            window.speechSynthesis.speak(utter);
          } catch (e) {
            console.error(e);
          }
        }
      } catch (error) {
        console.error(error);
        status.textContent = "❌ Could not connect to JARVIS";
        if (typingIndicator) typingIndicator.hidden = true;
        jarvisButton.classList.remove('listening');
      }
    };

    recorder.start();
    status.textContent = "🎤 Listening...";
    jarvisButton.classList.add("recording");

    // auto-stop after 10s
    setTimeout(() => {
      if (recorder.state === "recording") recorder.stop();
    }, 10000);
  } catch (error) {
    console.error(error);
    status.textContent = "❌ Microphone permission denied";
  }
});

// Playback control handlers
const playBtn = document.getElementById("playButton");
const stopBtn = document.getElementById("stopButton");

if (playBtn && stopBtn) {
  playBtn.addEventListener("click", () => {
    const ttsPlayer = document.getElementById("ttsPlayer");

    if (ttsPlayer && !ttsPlayer.hidden) {
      // If audio is paused or ended, play; otherwise restart
      if (ttsPlayer.paused || ttsPlayer.ended) {
        ttsPlayer.play();
      } else {
        ttsPlayer.currentTime = 0;
        ttsPlayer.play();
      }
      return;
    }

    // Fallback: browser TTS
    if (!window.speechSynthesis) return;
    if (window.speechSynthesis.speaking) {
      window.speechSynthesis.cancel();
      setTimeout(() => {
        if (window.currentUtterance)
          window.speechSynthesis.speak(window.currentUtterance);
      }, 50);
    } else if (window.currentUtterance) {
      window.speechSynthesis.speak(window.currentUtterance);
    }
  });

  stopBtn.addEventListener("click", () => {
    const ttsPlayer = document.getElementById("ttsPlayer");
    if (ttsPlayer && !ttsPlayer.hidden) {
      ttsPlayer.pause();
      ttsPlayer.currentTime = 0;
      return;
    }

    if (!window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    playBtn.textContent = "Play";
  });
}

// Mock-data UI handlers
const btnSales = document.getElementById("btnSales");
const btnAnalytics = document.getElementById("btnAnalytics");
const btnUserProfile = document.getElementById("btnUserProfile");

if (btnSales)
  btnSales.addEventListener("click", async () => {
    try {
      const res = await fetch(`${BACKEND_BASE}/mock/sales/summary`);
      const js = await res.json();
      analyticsEl.textContent = `Period: ${js.period}\nSales: ${js.summary.total_sales} (${js.summary.total_value})`;
      addHistory(
        "jarvis",
        `Sales summary: ${js.summary.total_sales} sales, value ${js.summary.total_value}`,
      );
    } catch (e) {
      console.error(e);
    }
  });

if (btnAnalytics)
  btnAnalytics.addEventListener("click", async () => {
    try {
      const res = await fetch(
        `${BACKEND_BASE}/mock/analytics/business-summary`,
      );
      const js = await res.json();
      analyticsEl.innerHTML = `<div>Revenue this month: ${js.revenue.this_month}</div><div>Active users: ${js.active_users.this_month}</div>`;
      renderAnalyticsChart(js);
      addHistory(
        "jarvis",
        `Analytics fetched: revenue ${js.revenue.this_month}`,
      );
    } catch (e) {
      console.error(e);
    }
  });

if (btnUserProfile)
  btnUserProfile.addEventListener("click", async () => {
    try {
      const uid = userSelect.value || "u123";
      const res = await fetch(`${BACKEND_BASE}/mock/users/${uid}/profile`);
      const js = await res.json();
      addHistory("jarvis", `User: ${js.name} (${js.role})`);
    } catch (e) {
      console.error(e);
    }
  });
