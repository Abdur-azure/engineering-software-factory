# TableSnap - Chrome Web Store Listing & Privacy Reference

## Store Listing Tab
- **Category:** Productivity
- **Language:** English
- **Icon to Upload:** `extensions/tablesnap/icons/icon128.png`
- **Screenshot to Upload:** `extensions/tablesnap/screenshot-1280x800.png`

### Detailed Description
TableSnap lets you extract HTML tables and structured data from any webpage into clean, ready-to-use files with a single click.

KEY FEATURES:
- Point-and-Click Selection: Hover over and select any HTML table or repeating data list directly on the page.
- Multi-Format Export: Download extracted data instantly as CSV, JSON, or Excel files.
- 100% Local & Private: All table detection, parsing, and file generation happen locally inside your browser. Your webpage data never leaves your device.
- Zero Setup Required: Click the TableSnap icon on any page to inspect and export structured tables immediately.

---

## Privacy Practices Tab

### Single Purpose Description
TableSnap allows users to visually select HTML tables and structured data elements on a webpage and export them locally into CSV, JSON, or Excel files.

### Permission Justifications
- **activeTab:** Required to access the currently active tab when the user clicks the TableSnap icon so the extension can detect and highlight HTML tables for extraction.
- **downloads:** Required to save the user-exported CSV, JSON, or Excel files directly to the user's local downloads folder.
- **host_permissions (<all_urls>):** Required because users need to extract HTML tables and structured data from any website they visit (such as public datasets, documentation pages, or web apps), rather than a single fixed domain. All DOM inspection runs strictly locally on-device only when initiated by the user.
- **scripting:** Required to inject the interactive table-selection overlay and DOM extraction script into the user's active webpage when table scraping is triggered.
- **storage:** Required to save user export preferences (such as preferred file format settings) locally on the user's device via chrome.storage.local.

### Privacy Policy URL
https://github.com
