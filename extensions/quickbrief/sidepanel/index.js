import DOMPurify from '../vendor/dompurify.js';
import { marked } from '../vendor/marked.js';

const MAX_MODEL_CHARS = 4000;

let pageContent = '';
let currentSlides = [];
let currentSlideIndex = 0;

const summaryElement = document.body.querySelector('#summary');
const slideshowContainer = document.body.querySelector('#slideshow-container');
const slideshowContentEl = document.body.querySelector('#slideshow-content');
const slideshowCounterEl = document.body.querySelector('#slideshow-counter');
const slideshowPrevBtn = document.body.querySelector('#slideshow-prev-btn');
const slideshowNextBtn = document.body.querySelector('#slideshow-next-btn');

const warningElement = document.body.querySelector('#warning');
const summaryTypeSelect = document.querySelector('#type');
const summaryFormatSelect = document.querySelector('#format');
const summaryLengthSelect = document.querySelector('#length');
const aiPatternToggle = document.querySelector('#ai-pattern-toggle');

const authenticityBadge = document.querySelector('#authenticity-badge');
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

export const AI_BOILERPLATE_MARKERS = [
  'in conclusion',
  'delve into',
  'it is important to note',
  'it is worth noting',
  "in today's digital age",
  "in today's fast-paced",
  'rich tapestry',
  'testament to',
  'beacon of',
  'game-changer',
  'ever-evolving',
  'holistic approach',
  'furthermore',
  'moreover',
  'seamlessly',
  'pivotal role',
  'underscores the importance',
  'by and large'
];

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

export function chunkTextIntoSlides(text, maxCharsPerSlide = 350) {
  if (!text || typeof text !== 'string') return ['No content available.'];
  const cleaned = text.trim();
  if (!cleaned) return ['No content available.'];

  // Split by semantic paragraph boundaries or sentence breaks
  const rawParagraphs = cleaned.split(/\n+|(?<=[.!?])\s+/);
  const slides = [];
  let currentSlide = '';

  for (const p of rawParagraphs) {
    const trimmedP = p.trim();
    if (!trimmedP) continue;

    if ((currentSlide + ' ' + trimmedP).trim().length <= maxCharsPerSlide) {
      currentSlide = (currentSlide + ' ' + trimmedP).trim();
    } else {
      if (currentSlide) {
        slides.push(currentSlide);
      }
      if (trimmedP.length > maxCharsPerSlide) {
        // Chunk long paragraphs further
        let remaining = trimmedP;
        while (remaining.length > 0) {
          slides.push(remaining.slice(0, maxCharsPerSlide).trim());
          remaining = remaining.slice(maxCharsPerSlide).trim();
        }
        currentSlide = '';
      } else {
        currentSlide = trimmedP;
      }
    }
  }

  if (currentSlide) {
    slides.push(currentSlide);
  }

  return slides.length > 0 ? slides : [cleaned];
}

export function analyzeAuthenticity(text) {
  if (!text || typeof text !== 'string') {
    return {
      score: 100,
      label: 'High Authenticity',
      badgeClass: 'authenticity-high',
      totalMatches: 0,
      density: 0
    };
  }

  const normalized = text.toLowerCase();
  let totalMatches = 0;
  for (const phrase of AI_BOILERPLATE_MARKERS) {
    const escaped = phrase.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const regex = new RegExp(`\\b${escaped}\\b`, 'gi');
    const matched = normalized.match(regex);
    if (matched) {
      totalMatches += matched.length;
    }
  }

  const words = text.trim().split(/\s+/).filter(Boolean);
  const wordCount = words.length;
  const density = wordCount > 0 ? (totalMatches / wordCount) * 100 : 0;

  let label = 'High Authenticity';
  let badgeClass = 'authenticity-high';
  let score = 98;

  if (density >= 2.5 || totalMatches >= 3) {
    score = Math.max(15, Math.round(100 - (density * 18 + totalMatches * 8)));
    label = 'AI-Heavy Patterns';
    badgeClass = 'authenticity-low';
  } else if (density >= 0.8 || totalMatches >= 1) {
    score = Math.max(45, Math.round(100 - (density * 12 + totalMatches * 6)));
    label = 'Mixed Patterns';
    badgeClass = 'authenticity-mixed';
  }

  return { score, label, badgeClass, totalMatches, density };
}

export function updateAuthenticityBadge(analysis, enabled = true) {
  if (!authenticityBadge) return;
  if (!enabled) {
    authenticityBadge.textContent = 'Check Disabled';
    authenticityBadge.className = 'badge neutral';
    authenticityBadge.title = 'AI Pattern Check is currently disabled';
    return;
  }
  if (!analysis) {
    authenticityBadge.textContent = 'Authenticity: -';
    authenticityBadge.className = 'badge neutral';
    authenticityBadge.title = 'Awaiting summary...';
    return;
  }
  authenticityBadge.textContent = analysis.label;
  authenticityBadge.className = `badge ${analysis.badgeClass}`;
  authenticityBadge.title = `Authenticity Score: ${analysis.score}% (Markers detected: ${analysis.totalMatches})`;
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
  const isEnabled = aiPatternToggle ? aiPatternToggle.checked : true;
  updateAuthenticityBadge(null, isEnabled);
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

if (slideshowPrevBtn) {
  slideshowPrevBtn.addEventListener('click', () => {
    if (currentSlideIndex > 0) {
      currentSlideIndex--;
      renderCurrentSlide();
    }
  });
}

if (slideshowNextBtn) {
  slideshowNextBtn.addEventListener('click', () => {
    if (currentSlideIndex < currentSlides.length - 1) {
      currentSlideIndex++;
      renderCurrentSlide();
    }
  });
}

function renderCurrentSlide() {
  if (!slideshowContentEl || !slideshowCounterEl) return;
  if (currentSlides.length === 0) {
    slideshowContentEl.innerHTML = 'No slides to display.';
    slideshowCounterEl.textContent = 'Slide 0 of 0';
    return;
  }
  const slideText = currentSlides[currentSlideIndex];
  slideshowContentEl.innerHTML = DOMPurify.sanitize(marked.parse(slideText));
  slideshowCounterEl.textContent = `Slide ${currentSlideIndex + 1} of ${currentSlides.length}`;

  if (slideshowPrevBtn) slideshowPrevBtn.disabled = currentSlideIndex === 0;
  if (slideshowNextBtn) slideshowNextBtn.disabled = currentSlideIndex === currentSlides.length - 1;
}

if (aiPatternToggle) {
  aiPatternToggle.addEventListener('change', () => {
    const enabled = aiPatternToggle.checked;
    if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
      chrome.storage.local.set({ aiPatternCheckEnabled: enabled });
    }
    const currentSummaryText = summaryFormatSelect.value === 'slideshow'
      ? currentSlides.join(' ')
      : (summaryElement ? summaryElement.innerText || summaryElement.textContent : '');
    if (enabled && currentSummaryText && currentSummaryText !== 'Nothing to show...' && currentSummaryText !== 'Loading...') {
      const analysis = analyzeAuthenticity(currentSummaryText);
      updateAuthenticityBadge(analysis, true);
    } else {
      updateAuthenticityBadge(null, enabled);
    }
  });

  if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
    chrome.storage.local.get(['aiPatternCheckEnabled'], (res) => {
      if (res && res.aiPatternCheckEnabled !== undefined) {
        aiPatternToggle.checked = Boolean(res.aiPatternCheckEnabled);
        if (!aiPatternToggle.checked) {
          updateAuthenticityBadge(null, false);
        }
      }
    });
  }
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
    showSummaryView('Loading...');
    summary = await generateSummary(newContent);
  } else {
    summary = "There's nothing to summarize";
  }
  showSummaryView(summary);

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

    const isCheckEnabled = aiPatternToggle ? aiPatternToggle.checked : true;
    if (isCheckEnabled) {
      const authenticityResult = analyzeAuthenticity(summary);
      updateAuthenticityBadge(authenticityResult, true);
    } else {
      updateAuthenticityBadge(null, false);
    }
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

    const formatVal = summaryFormatSelect.value;
    const apiFormat = formatVal === 'slideshow' ? 'markdown' : formatVal;

    const options = {
      sharedContext: 'this is a website',
      type: summaryTypeSelect.value,
      format: apiFormat,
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

async function showSummaryView(text) {
  const formatVal = summaryFormatSelect.value;
  if (formatVal === 'slideshow') {
    if (summaryElement) summaryElement.classList.add('hidden');
    if (slideshowContainer) slideshowContainer.classList.remove('hidden');
    currentSlides = chunkTextIntoSlides(text);
    currentSlideIndex = 0;
    renderCurrentSlide();
  } else {
    if (slideshowContainer) slideshowContainer.classList.add('hidden');
    if (summaryElement) {
      summaryElement.classList.remove('hidden');
      summaryElement.innerHTML = DOMPurify.sanitize(marked.parse(text));
    }
  }
}

async function updateWarning(warning) {
  warningElement.textContent = warning;
  if (warning) {
    warningElement.removeAttribute('hidden');
  } else {
    warningElement.setAttribute('hidden', '');
  }
}