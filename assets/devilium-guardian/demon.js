(() => {
  const $ = id => document.getElementById(id);

  function normalizeDomain(raw) {
    let s = String(raw || "").trim().toLowerCase();
    s = s.replace(/^[a-z]+:\/\//, "").replace(/^www\./, "").split(/[/?#:]/)[0];
    return s;
  }

  function fmt(sec) {
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  let state = null;

  async function load() {
    state = await new Promise(r => chrome.runtime.sendMessage({ type: "GET_STATE" }, r));
    render();
  }

  async function persist() {
    await new Promise(r => chrome.runtime.sendMessage({
      type: "SAVE_STATE",
      limits: state.limits,
      settings: state.settings,
      usage: state.usage
    }, r));
    render();
  }

  function render() {
    if (!state) return;
    const keys = Object.keys(state.limits).sort();
    $("statSites").textContent = keys.filter(k => state.limits[k].enabled).length;
    const totalSec = Object.values(state.usage || {}).reduce((a, b) => a + (Number(b) || 0), 0);
    $("statUsed").textContent = `${Math.floor(totalSec / 60)}m`;
    $("statBurns").textContent = state.burns || 0;
    $("optSound").checked = !!(state.settings && state.settings.sound);
    $("optAutoClose").checked = !!(state.settings && state.settings.autoClose);

    const list = $("rulesList");
    list.innerHTML = "";
    if (!keys.length) {
      list.innerHTML = `<div style="color:#c89e9e;font-size:13px;padding:10px 0;">Zatím žádné limity — přidej si třeba youtube.com výše.</div>`;
      return;
    }

    keys.forEach(domain => {
      const rule = state.limits[domain];
      const usedSec = Number((state.usage || {})[domain]) || 0;
      const limitMin = (Number(rule.minutes) || 0) + (Number(rule.snoozeMinutes) || 0);
      const limitSec = Math.max(1, limitMin * 60);
      const pct = Math.min(100, Math.round((usedSec / limitSec) * 100));

      const row = document.createElement("div");
      row.className = "rule" + (rule.enabled ? "" : " off");
      row.innerHTML = `
        <div>
          <div class="rule-top">
            <span class="rule-domain">${domain}${rule.snoozeMinutes ? ` <span style="color:#ff8844;font-size:11px;">(+${rule.snoozeMinutes}m milost)</span>` : ""}</span>
            <span class="rule-time">${fmt(usedSec)} / ${limitMin}:00 (${pct}%)</span>
          </div>
          <div class="bar"><div style="width:${pct}%"></div></div>
        </div>
        <div class="rule-btns">
          <button class="btn btn-sm" data-act="toggle">${rule.enabled ? "Pauza" : "Zapnout"}</button>
          <button class="btn btn-sm" data-act="snooze">+5m</button>
          <button class="btn btn-sm" data-act="reset">Reset</button>
          <button class="btn btn-sm" data-act="del">Smazat</button>
        </div>
      `;

      row.querySelector('[data-act="toggle"]').onclick = () => { rule.enabled = !rule.enabled; persist(); };
      row.querySelector('[data-act="snooze"]').onclick = () => { rule.snoozeMinutes = (Number(rule.snoozeMinutes) || 0) + 5; persist(); };
      row.querySelector('[data-act="reset"]').onclick = async () => {
        await new Promise(r => chrome.runtime.sendMessage({ type: "RESET_DOMAIN", domain }, r));
        load();
      };
      row.querySelector('[data-act="del"]').onclick = () => { delete state.limits[domain]; persist(); };
      list.appendChild(row);
    });
  }

  $("addForm").onsubmit = e => {
    e.preventDefault();
    const d = normalizeDomain($("domainInput").value);
    const m = Math.max(1, Math.min(1440, parseInt($("minutesInput").value, 10) || 30));
    if (!d) return;
    state.limits[d] = { minutes: m, enabled: true, snoozeMinutes: 0 };
    $("domainInput").value = "";
    persist();
  };

  document.querySelectorAll(".chip").forEach(ch => {
    ch.onclick = () => {
      state.limits[ch.dataset.d] = { minutes: parseInt(ch.dataset.m, 10), enabled: true, snoozeMinutes: 0 };
      persist();
    };
  });

  $("btnResetAll").onclick = () => {
    state.usage = {};
    Object.values(state.limits).forEach(r => r.snoozeMinutes = 0);
    persist();
  };

  $("optSound").onchange = () => { state.settings.sound = $("optSound").checked; persist(); };
  $("optAutoClose").onchange = () => { state.settings.autoClose = $("optAutoClose").checked; persist(); };

  $("btnTestBurn").onclick = () => {
    if (window.DeviliumBurnDemo) {
      window.DeviliumBurnDemo({
        domain: "youtube.com (DEMO)",
        usedSec: 1800,
        limitSec: 1800,
        sound: $("optSound").checked,
        autoClose: false,
        demo: true
      });
    }
  };

  $("btnCavehouse").onclick = () => chrome.tabs.create({ url: "file:///home/mates/devilium/assets/cavehouse.html" });
  $("btnHidden").onclick = () => chrome.tabs.create({ url: "file:///home/mates/devilium/assets/hidden.html" });

  load();
  setInterval(load, 2000);
})();
