![Playlist Panel Lock — Drag all you want. Nothing reorders.](store-assets/cover.png)

# Playlist Panel Lock

English | [日本語](README.ja.md)

**Drag all you want. Nothing reorders.** Playlist Panel Lock is a tiny Chrome extension that stops accidental drags in the playlist panel on YouTube watch pages, so the sort order never flips to "Manual" when all you wanted was to open the menu and remove a video. The Watch Later panel is the classic case.

Free and open source (MIT License).

**Install it from the [Chrome Web Store](https://chrome.google.com/webstore/detail/fodjdgpeehebljcokdidgjjgonlkdmpg).**

![Dragging a row in the Watch Later panel does not reorder it](store-assets/screenshot-1-panel.png)

## What it does

Playlists like Watch Later are save-and-delete lists for most people, not playlists they curate. While a video plays, the playlist panel sits beside the player — and the whole row is draggable: grab a row by mistake — for example when aiming for the three-dot menu — and the drag starts, the order changes, and the sort switches to "Manual".

This extension blocks only the drag-start signal on rows in that panel. Nothing else changes:

- It works in the playlist panel on watch pages, whenever a playlist is open beside the player (a `list` parameter in the URL). The panel is the only place rows get dragged by mistake. Playlist pages themselves are untouched.
- The three-dot menu ("Remove from Watch Later" and friends), title and thumbnail clicks, and scrolling all keep working.
- It never rewrites the page. It only stops the drag from starting.
- Screenshots on this page are mock recreations with dummy videos.

## Turn it off when you want to reorder

The toolbar popup has one switch, on by default. Turn it off and the panel rows can be dragged again; turn it back on when you are done. The setting is stored only in your browser.

![The toolbar popup with the on/off switch](store-assets/screenshot-2-toggle-popup.png)

The popup and the extension name follow your browser's language (English or Japanese).

## Install

Install it from the [Chrome Web Store](https://chrome.google.com/webstore/detail/fodjdgpeehebljcokdidgjjgonlkdmpg).

To run the latest source instead, install it unpacked:

1. Download this repository (or clone it) and unzip it if needed.
2. Open `chrome://extensions`.
3. Turn on **Developer mode**.
4. Click **Load unpacked** and select the `extension` folder.

## Uninstall

Open `chrome://extensions`, find **Playlist Panel Lock**, and click **Remove**. The only stored setting (the on/off switch) is deleted with it.

## Privacy

Playlist Panel Lock collects no data and makes no network requests. It has no analytics. Its only permission beyond running on YouTube pages is `storage`, used solely to remember the on/off switch inside your browser.

## Troubleshooting

- **Rows still drag:** check that the switch in the toolbar popup is on, and reload the tab after installing or updating the extension.
- **The menu stopped working:** it should not — the menu is deliberately left alone. Please report it in Issues with your Chrome version.

## Feedback

Questions and bug reports are welcome in [GitHub Issues](https://github.com/KazinaG/playlist-panel-lock/issues).

## License

[MIT](LICENSE) © 2026 Kazina.

YouTube is a trademark of Google LLC. Use of this trademark is subject to Google Permissions. This is an unofficial extension, not affiliated with YouTube or Google.
