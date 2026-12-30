const STORAGE_KEY = "devilium_demon_v1";

function todayKey() {
  const d = new Date();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${m}-${day}`;
}

function defaultState() {
  return {
    date: todayKey(),
    limits: {
      "youtube.com": { minutes: 45, enabled: true, snoozeMinutes: 0 },
      "tiktok.com": { minutes: 15, enabled: true, snoozeMinutes: 0 },
      "instagram.com": { minutes: 20, enabled: true, snoozeMinutes: 0 },
      "reddit.com": { minutes: 30, enabled: true, snoozeMinutes: 0 }
    },
    usage: {},
    burns: 0,
    settings: {
      sound: true,
      autoClose: false
    }
  };
}

function normalizeDomain(raw) {
  let s = String(raw || "").trim().toLowerCase();
  s = s.replace(/^[a-z]+:\/\//, "").replace(/^www\./, "").split(/[/?#:]/)[0];
  return s;
}

function matchLimitDomain(url, limits) {
  try {
    const u = new URL(url);
    if (u.protocol !== "http:" && u.protocol !== "https:") return null;
    const host = u.hostname.toLowerCase().replace(/^www\./, "");
    for (const key of Object.keys(limits)) {
      const d = normalizeDomain(key);
      if (!d) continue;
      if (host === d || host.endsWith("." + d)) return d;
    }
  } catch {}
  return null;
}

async function getState() {
  const res = await chrome.storage.local.get(STORAGE_KEY);
  let st = res[STORAGE_KEY] || defaultState();
  if (!st.settings) st.settings = { sound: true, autoClose: false };
  if (!st.limits) st.limits = {};
  if (!st.usage) st.usage = {};
  if (typeof st.burns !== "number") st.burns = 0;

  const tk = todayKey();
  if (st.date !== tk) {
    st.date = tk;
    st.usage = {};
    for (const k of Object.keys(st.limits)) {
      st.limits[k].snoozeMinutes = 0;
    }
    await chrome.storage.local.set({ [STORAGE_KEY]: st });
  }
  return st;
}

async function saveState(st) {
  await chrome.storage.local.set({ [STORAGE_KEY]: st });
}

const burnedTabs = new Set();
let ticking = false;

async function tick() {
  if (ticking) return;
  ticking = true;
  try {
    const tabs = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
    const tab = tabs && tabs[0];
    if (!tab || !tab.url || !tab.id) return;

    const st = await getState();
    const domain = matchLimitDomain(tab.url, st.limits);
    if (!domain) return;

    const rule = st.limits[domain];
    if (!rule || !rule.enabled) return;

    const limitSec = Math.max(1, Math.round(((Number(rule.minutes) || 0) + (Number(rule.snoozeMinutes) || 0)) * 60));
    const usedSec = (Number(st.usage[domain]) || 0) + 1;
    st.usage[domain] = usedSec;

    if (usedSec >= limitSec) {
      if (!burnedTabs.has(`${tab.id}:${domain}:${limitSec}`)) {
        burnedTabs.add(`${tab.id}:${domain}:${limitSec}`);
        st.burns += 1;
        await saveState(st);
        chrome.tabs.sendMessage(tab.id, {
          type: "DEVILIUM_BURN",
          domain,
          usedSec,
          limitSec,
          sound: !!st.settings.sound,
          autoClose: !!st.settings.autoClose
        }).catch(() => {});
        return;
      }
    }
    await saveState(st);
  } catch {} finally {
    ticking = false;
  }
}

setInterval(tick, 1000);
chrome.alarms.create("devilium_keepalive", { periodInMinutes: 0.5 });
chrome.alarms.onAlarm.addListener(() => tick());

chrome.tabs.onRemoved.addListener(tabId => {
  for (const k of [...burnedTabs]) {
    if (k.startsWith(tabId + ":")) burnedTabs.delete(k);
  }
});

chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (changeInfo.status !== "complete" || !tab || !tab.url) return;
  const st = await getState();
  const domain = matchLimitDomain(tab.url, st.limits);
  if (!domain) return;
  const rule = st.limits[domain];
  if (!rule || !rule.enabled) return;
  const limitSec = Math.max(1, Math.round(((Number(rule.minutes) || 0) + (Number(rule.snoozeMinutes) || 0)) * 60));
  const usedSec = Number(st.usage[domain]) || 0;
  if (usedSec >= limitSec) {
    chrome.tabs.sendMessage(tabId, {
      type: "DEVILIUM_BURN",
      domain,
      usedSec,
      limitSec,
      sound: !!st.settings.sound,
      autoClose: !!st.settings.autoClose
    }).catch(() => {});
  }
});

if (chrome.action && chrome.action.onClicked) {
  chrome.action.onClicked.addListener(() => {
    chrome.tabs.create({ url: chrome.runtime.getURL("demon.html") });
  });
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  (async () => {
    if (msg.type === "GET_STATE") {
      sendResponse(await getState());
      return;
    }
    if (msg.type === "SAVE_STATE") {
      const st = await getState();
      if (msg.limits) st.limits = msg.limits;
      if (msg.settings) st.settings = msg.settings;
      if (msg.usage) st.usage = msg.usage;
      await saveState(st);
      sendResponse({ ok: true, state: st });
      return;
    }
    if (msg.type === "SNOOZE_DOMAIN") {
      const st = await getState();
      const d = normalizeDomain(msg.domain);
      if (st.limits[d]) {
        st.limits[d].snoozeMinutes = (Number(st.limits[d].snoozeMinutes) || 0) + (Number(msg.minutes) || 5);
        await saveState(st);
      }
      if (sender.tab && sender.tab.id) {
        for (const k of [...burnedTabs]) {
          if (k.startsWith(sender.tab.id + ":" + d + ":")) burnedTabs.delete(k);
        }
      }
      sendResponse({ ok: true, state: st });
      return;
    }
    if (msg.type === "RESET_DOMAIN") {
      const st = await getState();
      const d = normalizeDomain(msg.domain);
      delete st.usage[d];
      if (st.limits[d]) st.limits[d].snoozeMinutes = 0;
      await saveState(st);
      for (const k of [...burnedTabs]) {
        if (k.includes(":" + d + ":")) burnedTabs.delete(k);
      }
      sendResponse({ ok: true, state: st });
      return;
    }
    if (msg.type === "CLOSE_TAB") {
      if (sender.tab && sender.tab.id) {
        chrome.tabs.remove(sender.tab.id).catch(() => {});
      }
      sendResponse({ ok: true });
      return;
    }
    if (msg.type === "OPEN_DEMON") {
      chrome.tabs.create({ url: chrome.runtime.getURL("demon.html") });
      sendResponse({ ok: true });
      return;
    }
    sendResponse({ ok: false });
  })();
  return true;
});
