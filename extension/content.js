'use strict';

var enabled = true;
// Whether the panel key has ever been stored. The legacy global
// `enabled` key (the single switch up to v1.3.6) is inherited only
// while the panel key has never been stored.
var panelKeySet = false;

function applyStored(items) {
  if (items.enabledPanel !== undefined) {
    enabled = items.enabledPanel !== false;
    panelKeySet = true;
  } else if (items.enabled !== undefined) {
    enabled = items.enabled !== false;
  }
}

try {
  chrome.storage.local.get(['enabledPanel', 'enabled'], applyStored);
  chrome.storage.onChanged.addListener(function (changes, area) {
    if (area !== 'local') return;
    if (changes.enabledPanel) {
      enabled = changes.enabledPanel.newValue !== false;
      panelKeySet = true;
    } else if (changes.enabled && !panelKeySet) {
      enabled = changes.enabled.newValue !== false;
    }
  });
} catch (e) {
  // Without storage the safe failure mode is to keep blocking (on).
}

function hasPlaylist() {
  try {
    return new URL(location.href).searchParams.has('list');
  } catch (e) {
    return /[?&]list=/.test(location.href);
  }
}

var ROW = 'ytd-playlist-panel-video-renderer';
// Menus and buttons stay live even inside a row: blocking them would
// break the row's menu actions (e.g. "Remove from Watch Later"), which
// are the main actions on a row.
var EXCLUDE = 'ytd-menu-renderer, yt-icon-button, button, tp-yt-paper-menu-button, ytd-menu-popup-renderer';

function inRow(target) {
  return target && target.closest && target.closest(ROW);
}
function inExcluded(target) {
  return target && target.closest && target.closest(EXCLUDE);
}

// Capture phase, so the block lands before the page's own drag handling.
document.addEventListener('dragstart', function (e) {
  if (enabled && hasPlaylist() && inRow(e.target)) {
    e.preventDefault();
    e.stopPropagation();
    e.stopImmediatePropagation();
  }
}, true);

['mousedown', 'pointerdown'].forEach(function (type) {
  document.addEventListener(type, function (e) {
    if (!enabled) return;
    if (!hasPlaylist()) return;
    if (!inRow(e.target)) return;
    if (inExcluded(e.target)) return;
    e.stopPropagation();
  }, true);
});
