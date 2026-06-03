/* ============================================================
   DEVDESK - MAIN APPLICATION MODULE
   Modern ES6+ refactored code with improved structure
   ============================================================ */

// ==================== CONSTANTS ====================

const SECTION_SELECTORS = {
  ORGANIZER: 'organizer',
  SNIPPETS: 'snippets',
  DASHBOARD: 'dashboard',
};

// ==================== STATE MANAGEMENT ====================

class AppState {
  constructor() {
    this.folderPath = '';
    this.snippets = [];
    this.currentSection = SECTION_SELECTORS.ORGANIZER;
  }

  setFolderPath(path) {
    this.folderPath = path;
  }

  setSnippets(snippets) {
    this.snippets = snippets;
  }

  addSnippet(snippet) {
    this.snippets.push(snippet);
  }

  setCurrentSection(section) {
    this.currentSection = section;
  }
}

const appState = new AppState();

// ==================== DOM UTILITIES ====================

class DOMManager {
  static $(selector) {
    return document.querySelector(selector);
  }

  static $$(selector) {
    return document.querySelectorAll(selector);
  }

  static setContent(elementId, content) {
    const element = this.$(elementId);
    if (element) element.textContent = content;
  }

  static setHTML(elementId, html) {
    const element = this.$(elementId);
    if (element) element.innerHTML = html;
  }

  static showAlert(containerId, message, type = 'info') {
    const alertHTML = `<div class="alert alert-${type}">${message}</div>`;
    this.setHTML(containerId, alertHTML);
  }

  static clearAlert(containerId) {
    this.setHTML(containerId, '');
  }

  static showSection(sectionId) {
    // Hide all sections
    DOMManager.$$('.section').forEach(section => {
      section.classList.remove('section-active');
    });

    // Show active section
    const section = this.$(`#${sectionId}`);
    if (section) section.classList.add('section-active');

    // Update active nav item
    DOMManager.$$('.nav-item').forEach(item => {
      item.classList.remove('active');
    });
    const navItem = this.$(`[data-section="${sectionId}"]`);
    if (navItem) navItem.classList.add('active');

    // Update header title
    const titleMap = {
      organizer: '📁 File Organizer',
      snippets: '💾 Code Snippets',
      dashboard: '📊 Dashboard',
    };
    this.$('#section-title').textContent = titleMap[sectionId] || 'DevDesk';
  }
}

// ==================== FILE ORGANIZER ====================

class FileOrganizer {
  constructor() {
    this.selectBtn = DOMManager.$('#selectBtn');
    this.organizeBtn = DOMManager.$('#organizeBtn');
    this.pathDisplay = DOMManager.$('#path');
    this.outputBox = DOMManager.$('#output');
    this.alertContainer = DOMManager.$('#organizeAlert');

    this.init();
  }

  init() {
    this.selectBtn.addEventListener('click', () => this.selectFolder());
    this.organizeBtn.addEventListener('click', () => this.organizeFiles());
  }

  async selectFolder() {
    try {
      const path = await window.api.selectFolder();
      if (path) {
        appState.setFolderPath(path);
        this.pathDisplay.value = path;
        DOMManager.clearAlert(this.alertContainer.id);
      }
    } catch (error) {
      this.showError(`Failed to select folder: ${error.message}`);
    }
  }

  async organizeFiles() {
    if (!appState.folderPath) {
      this.showError('Please select a folder first');
      return;
    }

    this.organizeBtn.disabled = true;
    this.outputBox.textContent = '⏳ Organizing files...';

    try {
      const result = await window.api.organizeFiles();
      this.showSuccess(result);
      this.outputBox.textContent = result;
    } catch (error) {
      this.showError(`Error organizing files: ${error}`);
    } finally {
      this.organizeBtn.disabled = false;
    }
  }

  showSuccess(message) {
    DOMManager.showAlert(this.alertContainer.id, `✅ ${message}`, 'success');
  }

  showError(message) {
    DOMManager.showAlert(this.alertContainer.id, `❌ ${message}`, 'danger');
    this.outputBox.textContent = message;
  }
}

// ==================== SNIPPET MANAGER ====================

class SnippetManager {
  constructor() {
    this.titleInput = DOMManager.$('#title');
    this.tagInput = DOMManager.$('#tag');
    this.codeInput = DOMManager.$('#code');
    this.saveBtn = DOMManager.$('#saveBtn');
    this.searchInput = DOMManager.$('#search');
    this.listContainer = DOMManager.$('#list');
    this.noSnippetsMsg = DOMManager.$('#no-snippets');

    this.init();
  }

  init() {
    this.saveBtn.addEventListener('click', () => this.saveSnippet());
    this.searchInput.addEventListener('input', (e) =>
      this.filterSnippets(e.target.value)
    );
    this.loadSnippets();
  }

  async loadSnippets() {
    try {
      const snippets = await window.api.getSnippets();
      appState.setSnippets(snippets);
      this.render(snippets);
    } catch (error) {
      console.error('Failed to load snippets:', error);
    }
  }

  render(snippets) {
    this.listContainer.innerHTML = '';

    if (snippets.length === 0) {
      this.noSnippetsMsg.style.display = 'block';
      return;
    }

    this.noSnippetsMsg.style.display = 'none';

    snippets.forEach((snippet, index) => {
      const card = this.createSnippetCard(snippet, index);
      this.listContainer.appendChild(card);
    });
  }

  createSnippetCard(snippet, index) {
    const div = document.createElement('div');
    div.className = 'snippet-card';

    div.innerHTML = `
      <div class="snippet-card-header">
        <div>
          <div class="snippet-title">${this.escapeHTML(snippet.title)}</div>
        </div>
        <span class="snippet-tag">${this.escapeHTML(snippet.tag)}</span>
      </div>
      <pre class="snippet-code">${this.escapeHTML(snippet.code)}</pre>
    `;

    return div;
  }

  async saveSnippet() {
    const title = this.titleInput.value.trim();
    const tag = this.tagInput.value.trim();
    const code = this.codeInput.value.trim();

    if (!title || !tag || !code) {
      this.showError('Please fill in all fields');
      return;
    }

    try {
      const snippet = { title, tag, code, createdAt: new Date().toISOString() };
      await window.api.saveSnippet(snippet);

      appState.addSnippet(snippet);
      this.render(appState.snippets);

      // Clear form
      this.titleInput.value = '';
      this.tagInput.value = '';
      this.codeInput.value = '';

      this.showSuccess('Snippet saved successfully! ✨');
    } catch (error) {
      this.showError(`Failed to save snippet: ${error}`);
    }
  }

  filterSnippets(query) {
    const filtered = appState.snippets.filter(
      (snippet) =>
        snippet.title.toLowerCase().includes(query.toLowerCase()) ||
        snippet.tag.toLowerCase().includes(query.toLowerCase()) ||
        snippet.code.toLowerCase().includes(query.toLowerCase())
    );

    this.render(filtered);
  }

  showSuccess(message) {
    console.log(message);
  }

  showError(message) {
    alert(message);
  }

  escapeHTML(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }
}

// ==================== SYSTEM DASHBOARD ====================

class SystemDashboard {
  constructor() {
    this.cpuEl = DOMManager.$('#cpu');
    this.platformEl = DOMManager.$('#platform');
    this.usedEl = DOMManager.$('#used');
    this.freeEl = DOMManager.$('#free');

    this.refreshInterval = null;
    this.init();
  }

  init() {
    this.loadStats();
    // Refresh every second
    this.refreshInterval = setInterval(() => this.loadStats(), 1000);
  }

  async loadStats() {
    try {
      const stats = await window.api.getSystemStats();
      this.updateUI(stats);
    } catch (error) {
      console.error('Failed to load system stats:', error);
    }
  }

  updateUI(stats) {
    this.cpuEl.textContent = stats.cpuCount;
    this.platformEl.textContent = this.formatPlatform(stats.platform);
    this.usedEl.textContent = this.formatBytes(stats.usedMem);
    this.freeEl.textContent = this.formatBytes(stats.freeMem);
  }

  formatBytes(bytes) {
    const mb = bytes / (1024 * 1024);
    return `${mb.toFixed(2)} MB`;
  }

  formatPlatform(platform) {
    const platformMap = {
      win32: 'Windows',
      darwin: 'macOS',
      linux: 'Linux',
    };
    return platformMap[platform] || platform;
  }

  destroy() {
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval);
    }
  }
}

// ==================== NAVIGATION ====================

class Navigation {
  constructor() {
    this.navItems = DOMManager.$$('.nav-item');
    this.init();
  }

  init() {
    this.navItems.forEach((item) => {
      item.addEventListener('click', () => {
        const section = item.getAttribute('data-section');
        this.switchSection(section);
      });
    });
  }

  switchSection(section) {
    appState.setCurrentSection(section);
    DOMManager.showSection(section);
  }
}

// ==================== APP INITIALIZATION ====================

class Application {
  constructor() {
    this.fileOrganizer = null;
    this.snippetManager = null;
    this.systemDashboard = null;
    this.navigation = null;
  }

  init() {
    console.log('🚀 Initializing DevDesk...');

    // Initialize components
    this.navigation = new Navigation();
    this.fileOrganizer = new FileOrganizer();
    this.snippetManager = new SnippetManager();
    this.systemDashboard = new SystemDashboard();

    // Show initial section
    DOMManager.showSection(SECTION_SELECTORS.ORGANIZER);

    console.log('✅ DevDesk ready!');
  }

  destroy() {
    if (this.systemDashboard) {
      this.systemDashboard.destroy();
    }
  }
}

// ==================== START APPLICATION ====================

const app = new Application();
document.addEventListener('DOMContentLoaded', () => app.init());

// Cleanup on page unload
window.addEventListener('beforeunload', () => app.destroy());