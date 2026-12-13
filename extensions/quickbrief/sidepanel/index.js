import DOMPurify from '../vendor/dompurify.js';
import { marked } from '../vendor/marked.js';

const MAX_MODEL_CHARS = 4000;

let pageContent = '';

const summaryElement = document.body.querySelector('#summary');
const warningElement = document.body.querySelector('#warning');
const summaryTypeSelect = document.querySelector('#type');
const summaryFormatSelect = document.querySelector('#format');
const summaryLengthSelect = document.querySelector('#length');

const compressionBadge = document.querySelector('#compression-badge');
const currentSourceTokensEl = document.querySelector('#current-source-tokens');
const currentSummaryTokensEl = document.querySelector('#current-summary-tokens');
const currentSavedTokensEl = document.querySelector('#current-saved-tokens');
const currentRatioEl = document.querySelector('#current-ratio');

const totalSessionsEl = document.querySelector('#total-sessions');
const totalSourceTokensEl = document.querySelector('#total-source-tokens');
const totalSummaryTokensEl = document.querySelector('#total-summary-tokens');
const totalSavedTokensEl = document.querySelector('#total-saved-tokens');
const resetStatsBtn = document.querySelector('#reset-stats-btn');

export function estimateTokens(text) {
  if (!text) return 0;
  const trimmed = text.trim();
  if (!trimmed) return 0;
  return Math.ceil(trimmed.length / 4);
}

export function calculateSavings(sourceTokens, summaryTokens) {
  if (!sourceTokens || sourceTokens <= 0) {
    return { tokensSaved: 0, percentage: 0 };
  }
  const tokensSaved = Math.max(0, sourceTokens - summaryTokens);
  const percentage = Math.round((tokensSaved / sourceTokens) * 100);
  return { tokensSaved, percentage };
}

function updateCurrentMetricsUI({ sourceTokens, summaryTokens, savedTokens, pct, ratio }) {
  if (currentSourceTokensEl) currentSourceTokensEl.textContent = sourceTokens.toLocaleString();
  if (currentSummaryTokensEl) currentSummaryTokensEl.textContent = summaryTokens.toLocaleString();
  if (currentSavedTokensEl) currentSavedTokensEl.textContent = savedTokens.toLocaleString();
  if (currentRatioEl) currentRatioEl.textContent = ratio;
  if (compressionBadge) {
    compressionBadge.textContent = `${pct}% Saved`;
    if (pct > 0) {
      compressionBadge.classList.remove('neutral');
    } else {
      compressionBadge.classList.add('neutral');
    }
  }
}

function resetCurrentMetricsUI() {
  if (currentSourceTokensEl) currentSourceTokensEl.textContent = '-';
  if (currentSummaryTokensEl) currentSummaryTokensEl.textContent = '-';
  if (currentSavedTokensEl) currentSavedTokensEl.textContent = '-';
  if (currentRatioEl) currentRatioEl.textContent = '-';
  if (compressionBadge) {
    compressionBadge.textContent = '0% Saved';
    compressionBadge.classList.add('neutral');
  }
}

function updateCumulativeMetricsUI(stats) {
  if (!stats) return;
  if (totalSessionsEl) totalSessionsEl.textContent = (stats.totalSessions || 0).toLocaleString();
  if (totalSourceTokensEl) totalSourceTokensEl.textContent = (stats.totalSourceTokens || 0).toLocaleString();
  if (totalSummaryTokensEl) totalSummaryTokensEl.textContent = (stats.totalSummaryTokens || 0).toLocaleString();
  if (totalSavedTokensEl) totalSavedTokensEl.textContent = (stats.netTokensSaved || 0).toLocaleString();
}

async function getCumulativeStats() {
  return new Promise((resolve) => {
    if (typeof chrome === 'undefined' || !chrome.storage || !chrome.storage.local) {
      resolve({
        totalSessions: 0,
        totalSourceTokens: 0,
        totalSummaryTokens: 0,
        netTokensSaved: 0
      });
      return;
    }
    chrome.storage.local.get(
      ['tokenStats', 'totalSessions', 'totalSourceTokens', 'totalSummaryTokens', 'netTokensSaved'],
      (res) => {
        if (res && res.tokenStats) {
          resolve(res.tokenStats);
        } else if (res && res.totalSessions !== undefined) {
          resolve({
            totalSessions: Number(res.totalSessions) || 0,
            totalSourceTokens: Number(res.totalSourceTokens) || 0,
            totalSummaryTokens: Number(res.totalSummaryTokens) || 0,
            netTokensSaved: Number(res.netTokensSaved) || 0
          });
        } else {
          resolve({
            totalSessions: 0,
            totalSourceTokens: 0,
            totalSummaryTokens: 0,
            netTokensSaved: 0
          });
        }
      }
    );
  });
}

async function recordSummaryStats(sourceTokens, summaryTokens, netSaved) {
  const current = await getCumulativeStats();
  const updated = {
    totalSessions: (current.totalSessions || 0) + 1,
    totalSourceTokens: (current.totalSourceTokens || 0) + sourceTokens,
    totalSummaryTokens: (current.totalSummaryTokens || 0) + summaryTokens,
    netTokensSaved: (current.netTokensSaved || 0) + netSaved
  };

  if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
    await new Promise((resolve) => {
      chrome.storage.local.set({
        tokenStats: updated,
        totalSessions: updated.totalSessions,
        totalSourceTokens: updated.totalSourceTokens,
        totalSummaryTokens: updated.totalSummaryTokens,
        netTokensSaved: updated.netTokensSaved
      }, resolve);
    });
  }
  updateCumulativeMetricsUI(updated);
  return updated;
}

async function resetCumulativeStats() {
  const resetStats = {
    totalSessions: 0,
    totalSourceTokens: 0,
    totalSummaryTokens: 0,
    netTokensSaved: 0
  };
  if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
    await new Promise((resolve) => {
      chrome.storage.local.set({
        tokenStats: resetStats,
        totalSessions: 0,
        totalSourceTokens: 0,
        totalSummaryTokens: 0,
        netTokensSaved: 0
      }, resolve);
    });
  }
  updateCumulativeMetricsUI(resetStats);
  return resetStats;
}

if (resetStatsBtn) {
  resetStatsBtn.addEventListener('click', async () => {
    await resetCumulativeStats();
  });
}

getCumulativeStats().then((stats) => {
  updateCumulativeMetricsUI(stats);
});

function onConfigChange() {
  const oldContent = pageContent;
  pageContent = '';
  onContentChange(oldContent);
}

[summaryTypeSelect, summaryFormatSelect, summaryLengthSelect].forEach((e) =>
  e.addEventListener('change', onConfigChange)
);

chrome.storage.session.get('pageContent', ({ pageContent }) => {
  onContentChange(pageContent);
});

chrome.storage.session.onChanged.addListener((changes) => {
  const pageContent = changes['pageContent'];
  if (pageContent) {
    onContentChange(pageContent.newValue);
  }
});

async function onContentChange(newContent) {
  if (pageContent == newContent) {
    return;
  }
  pageContent = newContent;
  let summary;
  if (newContent) {
    if (newContent.length > MAX_MODEL_CHARS) {
      updateWarning(
        `Text is too long for summarization with ${newContent.length} characters (maximum supported content length is ~4000 characters).`
      );
    } else {
      updateWarning('');
    }
    showSummary('Loading...');
    summary = await generateSummary(newContent);
  } else {
    summary = "There's nothing to summarize";
  }
  showSummary(summary);

  const isSuccess =
    summary &&
    !summary.startsWith('Error: ') &&
    !summary.startsWith('Summarizer API is not available') &&
    summary !== "There's nothing to summarize" &&
    summary !== 'Loading...';

  if (isSuccess && newContent) {
    const sourceTokens = estimateTokens(newContent);
    const summaryTokens = estimateTokens(summary);
    const savings = calculateSavings(sourceTokens, summaryTokens);
    const savedTokens = savings.tokensSaved;
    const pct = savings.percentage;
    const ratio = summaryTokens > 0
      ? (sourceTokens / summaryTokens).toFixed(1) + 'x'
      : (sourceTokens > 0 ? sourceTokens + 'x' : '1.0x');

    updateCurrentMetricsUI({ sourceTokens, summaryTokens, savedTokens, pct, ratio });
    await recordSummaryStats(sourceTokens, summaryTokens, savedTokens);
  } else {
    resetCurrentMetricsUI();
  }
}

async function generateSummary(text) {
  try {
    const availability = await Summarizer.availability();
    if (availability === 'unavailable') {
      return 'Summarizer API is not available on this device.';
    }

    const options = {
      sharedContext: 'this is a website',
      type: summaryTypeSelect.value,
      format: summaryFormatSelect.value,
      length: summaryLengthSelect.value,
      outputLanguage: 'en',
      monitor(m) {
        m.addEventListener('downloadprogress', (e) => {
          console.log(`Downloaded ${Math.round(e.loaded * 100)}%`);
        });
      }
    };

    const summarizer = await Summarizer.create(options);
    const summary = await summarizer.summarize(text);
    summarizer.destroy();
    return summary;
  } catch (e) {
    console.log('Summary generation failed');
    console.error(e);
    return 'Error: ' + e.message;
  }
}

async function showSummary(text) {
  summaryElement.innerHTML = DOMPurify.sanitize(marked.parse(text));
}

async function updateWarning(warning) {
  warningElement.textContent = warning;
  if (warning) {
    warningElement.removeAttribute('hidden');
  } else {
    warningElement.setAttribute('hidden', '');
  }
}