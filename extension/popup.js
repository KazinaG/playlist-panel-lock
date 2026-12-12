'use strict';

document.documentElement.lang = chrome.i18n.getUILanguage();
document.getElementById('extName').textContent = chrome.i18n.getMessage('extName');
document.getElementById('panelLabel').textContent = chrome.i18n.getMessage('popupPanelLabel');
document.getElementById('panelNote').textContent = chrome.i18n.getMessage('popupNotePanel');

var panelBox = document.getElementById('enabledPanel');

// Until the panel key exists, inherit the legacy global `enabled`
// value (the single switch up to v1.3.6), then write the resolved
// value back under the panel key.
chrome.storage.local.get(['enabledPanel', 'enabled'], function (items) {
  var panel = true;
  if (items.enabledPanel !== undefined) {
    panel = items.enabledPanel !== false;
  } else if (items.enabled !== undefined) {
    panel = items.enabled !== false;
  }
  panelBox.checked = panel;
  if (items.enabledPanel === undefined) {
    chrome.storage.local.set({ enabledPanel: panel });
  }
});

panelBox.addEventListener('change', function () {
  chrome.storage.local.set({ enabledPanel: panelBox.checked });
});
