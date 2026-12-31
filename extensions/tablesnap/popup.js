class WebScraperPopup {
  constructor() {
    this.selectedElements = [];
    this.currentMode = 'select';
    this.scrapedData = [];
    this.isSelecting = false;
    this.editingElementId = null;
    this.isDetachedWindow = false;
    this.targetTabId = null;
    this.chartInstance = null;

    this.initializeElements();
    this.attachEventListeners();
    this.checkIfDetachedWindow();
    this.loadStoredData();
  }

  initializeElements() {
    this.selectModeBtn = document.getElementById('select-mode');
    this.cssModeBtn = document.getElementById('css-mode');
    this.cssInputSection = document.getElementById('css-input-section');
    this.columnNameInput = document.getElementById('column-name');
    this.selectorTypeSelect = document.getElementById('selector-type');
    this.cssSelectorInput = document.getElementById('css-selector');
    this.testSelectorBtn = document.getElementById('test-selector');
    this.addSelectorBtn = document.getElementById('add-selector');
    this.elementCount = document.getElementById('element-count');
    this.elementsList = document.getElementById('elements-list');
    this.clearSelectionsBtn = document.getElementById('clear-selections');
    this.scrapeDataBtn = document.getElementById('scrape-data');
    this.refreshPreviewBtn = document.getElementById('refresh-preview');
    this.previewData = document.getElementById('preview-data');
    this.dataCount = document.getElementById('data-count');
    this.exportCsvBtn = document.getElementById('export-csv');
    this.exportJsonBtn = document.getElementById('export-json');
    this.exportXlsxBtn = document.getElementById('export-xlsx');
    this.filenameInput = document.getElementById('filename');
    this.progressSection = document.getElementById('progress-section');
    this.progressFill = document.getElementById('progress-fill');
    this.progressText = document.getElementById('progress-text');
    this.statusBar = document.getElementById('status-bar');
    this.statusText = document.getElementById('status-text');

    // Tab elements
    this.tabScrapeBtn = document.getElementById('tab-scrape');
    this.tabVisualizeBtn = document.getElementById('tab-visualize');
    this.viewScrape = document.getElementById('view-scrape');
    this.viewVisualize = document.getElementById('view-visualize');

    // Chart elements
    this.chartTypeSelect = document.getElementById('chart-type');
    this.chartLabelColSelect = document.getElementById('chart-label-col');
    this.chartValueColSelect = document.getElementById('chart-value-col');
    this.generateChartBtn = document.getElementById('generate-chart-btn');
    this.exportPngBtn = document.getElementById('export-png-btn');
    this.chartCanvas = document.getElementById('chartCanvas');
  }

  attachEventListeners() {
    this.selectModeBtn.addEventListener('click', () => this.switchMode('select'));
    this.cssModeBtn.addEventListener('click', () => this.switchMode('css'));
    this.testSelectorBtn.addEventListener('click', () => this.testCssSelector());
    this.addSelectorBtn.addEventListener('click', () => this.addManualSelector());
    this.clearSelectionsBtn.addEventListener('click', () => this.clearAllSelections());
    this.scrapeDataBtn.addEventListener('click', (e) => { e.preventDefault(); this.scrapeData(); });
    this.refreshPreviewBtn.addEventListener('click', (e) => { e.preventDefault(); this.scrapeData(); });
    this.exportCsvBtn.addEventListener('click', () => this.exportData('csv'));
    this.exportJsonBtn.addEventListener('click', () => this.exportData('json'));
    this.exportXlsxBtn.addEventListener('click', () => this.exportData('xlsx'));

    // Tabs
    this.tabScrapeBtn.addEventListener('click', () => this.switchTab('scrape'));
    this.tabVisualizeBtn.addEventListener('click', () => this.switchTab('visualize'));

    // Chart controls
    if (this.generateChartBtn) {
      this.generateChartBtn.addEventListener('click', () => this.renderChart());
    }
    if (this.exportPngBtn) {
      this.exportPngBtn.addEventListener('click', () => this.exportChartAsPNG());
    }

    chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
      this.handleMessage(message, sender, sendResponse);
    });
  }

  switchTab(tabName) {
    if (tabName === 'scrape') {
      this.tabScrapeBtn.classList.add('active');
      this.tabVisualizeBtn.classList.remove('active');
      this.viewScrape.classList.remove('hidden');
      this.viewVisualize.classList.add('hidden');
    } else {
      this.tabVisualizeBtn.classList.add('active');
      this.tabScrapeBtn.classList.remove('active');
      this.viewVisualize.classList.remove('hidden');
      this.viewScrape.classList.add('hidden');
      this.populateChartColumnSelectors();
    }
  }

  populateChartColumnSelectors() {
    if (!this.selectedElements || this.selectedElements.length === 0) {
      this.chartLabelColSelect.innerHTML = '<option value="">No columns available</option>';
      this.chartValueColSelect.innerHTML = '<option value="">No columns available</option>';
      return;
    }

    const columns = this.selectedElements.map(el => el.columnName);
    const optionsHTML = columns.map(col => `<option value="${col}">${col}</option>`).join('');
    
    this.chartLabelColSelect.innerHTML = optionsHTML;
    this.chartValueColSelect.innerHTML = optionsHTML;

    // Auto-detect best column types if data exists
    if (this.scrapedData && this.scrapedData.length > 0) {
      const bestGuess = this.autoDetectColumnTypes(this.scrapedData, columns);
      if (bestGuess.labelCol) this.chartLabelColSelect.value = bestGuess.labelCol;
      if (bestGuess.valueCol) this.chartValueColSelect.value = bestGuess.valueCol;
      if (bestGuess.chartType) this.chartTypeSelect.value = bestGuess.chartType;
    } else if (columns.length >= 2) {
      this.chartValueColSelect.selectedIndex = 1;
    }
  }

  autoDetectColumnTypes(data, columns) {
    let labelCol = columns[0];
    let valueCol = columns.length > 1 ? columns[1] : columns[0];
    let numericColCount = 0;
    let categoricalColCount = 0;

    const colTypes = {};
    columns.forEach(col => {
      let numericCount = 0;
      let totalNonEmpty = 0;
      data.forEach(row => {
        const val = row[col];
        if (val !== undefined && val !== null && String(val).trim() !== '') {
          const cleaned = String(val).replace(/[$€£,%]/g, '').trim();
          if (!isNaN(cleaned) && !isNaN(parseFloat(cleaned))) {
            numericCount++;
          }
          totalNonEmpty++;
        }
      });

      const isNumeric = totalNonEmpty > 0 && (numericCount / totalNonEmpty) >= 0.7;
      colTypes[col] = isNumeric ? 'numerical' : 'categorical';
      if (isNumeric) numericColCount++;
      else categoricalColCount++;
    });

    // Pick first categorical as label, first numerical as value
    const firstCat = columns.find(c => colTypes[c] === 'categorical');
    const firstNum = columns.find(c => colTypes[c] === 'numerical');

    if (firstCat) labelCol = firstCat;
    if (firstNum) valueCol = firstNum;

    let chartType = 'bar';
    if (data.length <= 6 && categoricalColCount > 0 && numericColCount > 0) {
      chartType = 'pie';
    } else if (data.length > 10) {
      chartType = 'line';
    }

    return { labelCol, valueCol, chartType };
  }

  renderChart() {
    if (!this.scrapedData || this.scrapedData.length === 0) {
      this.updateStatus('No scraped data available to visualize. Scrape data first.', 'error');
      return;
    }

    const labelCol = this.chartLabelColSelect.value;
    const valueCol = this.chartValueColSelect.value;
    const chartType = this.chartTypeSelect.value;

    if (!labelCol || !valueCol) {
      this.updateStatus('Please select both label and value columns.', 'error');
      return;
    }

    const labels = [];
    const values = [];

    this.scrapedData.forEach(row => {
      const label = row[labelCol] !== undefined ? String(row[labelCol]) : '';
      const rawVal = row[valueCol];
      const cleanedVal = rawVal !== undefined ? parseFloat(String(rawVal).replace(/[$€£,%]/g, '').trim()) : 0;
      labels.push(label);
      values.push(isNaN(cleanedVal) ? 0 : cleanedVal);
    });

    if (this.chartInstance) {
      this.chartInstance.destroy();
    }

    const backgroundColors = [
      'rgba(33, 150, 243, 0.7)',
      'rgba(76, 175, 80, 0.7)',
      'rgba(255, 152, 0, 0.7)',
      'rgba(156, 39, 176, 0.7)',
      'rgba(233, 30, 99, 0.7)',
      'rgba(0, 188, 212, 0.7)',
      'rgba(255, 235, 59, 0.7)'
    ];

    const ctx = this.chartCanvas.getContext('2d');
    try {
      this.chartInstance = new Chart(ctx, {
        type: chartType,
        data: {
          labels: labels,
          datasets: [{
            label: valueCol,
            data: values,
            backgroundColor: chartType === 'pie' ? backgroundColors : 'rgba(33, 150, 243, 0.6)',
            borderColor: 'rgba(33, 150, 243, 1)',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: chartType === 'pie'
            }
          }
        }
      });

      this.exportPngBtn.disabled = false;
      this.updateStatus('Chart generated successfully!', 'success');
    } catch (e) {
      this.updateStatus(`Failed to generate chart: ${e.message}`, 'error');
    }
  }

  exportChartAsPNG() {
    if (!this.chartInstance) {
      this.updateStatus('No chart generated yet.', 'error');
      return;
    }
    try {
      const url = this.chartCanvas.toDataURL('image/png');
      const filename = (this.filenameInput.value.trim() || 'chart-export') + '.png';
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      this.updateStatus('Chart exported as PNG successfully!', 'success');
    } catch (e) {
      this.updateStatus(`PNG export failed: ${e.message}`, 'error');
    }
  }

  checkIfDetachedWindow() {
    this.isDetachedWindow = window.location.search.includes('detached=true');
  }

  async loadStoredData() {
    try {
      const result = await chrome.storage.local.get(['selectedElements', 'scrapedData']);
      if (result.selectedElements && Array.isArray(result.selectedElements)) {
        this.selectedElements = result.selectedElements;
      }
      if (result.scrapedData && Array.isArray(result.scrapedData)) {
        this.scrapedData = result.scrapedData;
      }
    } catch (error) {
      console.error('Error loading stored data:', error);
    }
  }

  updateStatus(message, type = 'info') {
    this.statusText.textContent = message;
    this.statusBar.className = `status-bar ${type}`;
  }

  handleMessage(message, sender, sendResponse) {
    if (message.action === 'elementSelected') {
      const columnName = `Column_${this.selectedElements.length + 1}`;
      this.selectedElements.push({
        selector: message.cssSelector,
        type: 'css',
        columnName: columnName,
        count: 1,
        id: Date.now().toString()
      });
      this.updateStatus('Element selected.', 'success');
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  new WebScraperPopup();
});
