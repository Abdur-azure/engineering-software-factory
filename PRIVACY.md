# Privacy Policy for QuickBrief & TableSnap Chrome Extensions

**Last Updated:** December 2026

## Overview
This Privacy Policy applies to the following Chrome extensions published under the `EscapeArtist` project:
* **QuickBrief: Instant AI Page Summarizer**
* **TableSnap: Point-and-Click Web Table & Data Scraper**

Both extensions ("the Extensions") process all webpage content 100% locally inside your browser and do not collect, store, transmit, or sell any personal or browsing data.

---

## Data Collection and Processing

### 1. No Personal Data Collected
We do not collect, log, or transmit your name, email address, IP address, browsing history, keystrokes, or usage analytics.

### 2. Local On-Device Processing Only
* **QuickBrief:** When activated by the user, QuickBrief reads the visible text of the active browser tab locally to generate a concise summary using Chrome's built-in on-device Summarizer API.
* **TableSnap:** When activated by the user, TableSnap inspects HTML tables and structured DOM elements on the active webpage locally so you can preview and export them into CSV, JSON, or Excel files.

In both extensions, webpage content is processed exclusively in your browser's local memory and is **never** sent to external servers or third-party AI APIs.

### 3. Local Storage & File Downloads
* **Local Preferences & Stats (`chrome.storage.local`):** Both extensions use `chrome.storage.local` solely to save user settings, preferences, and local session statistics (such as QuickBrief's token-savings counters) on your device. You can clear this data at any time through the extension interface or by removing the extension.
* **Local File Exports (`chrome.downloads`):** TableSnap uses the `downloads` permission exclusively when you explicitly export extracted table data, saving the resulting file directly to your local device.

---

## Third-Party Sharing
We do not share, sell, rent, or transfer any user data or webpage content to third parties. Neither extension uses third-party advertising, tracking scripts, or external analytics services.

---

## Permissions Justification
All requested browser permissions (`activeTab`, `storage`, `scripting`, `downloads`, and host access where required for user-initiated DOM inspection) are used strictly to deliver core on-device functionality and never for background tracking.

---

## Contact
For privacy-related questions or support inquiries, please reach out using the contact details listed on each extension's Chrome Web Store listing.
