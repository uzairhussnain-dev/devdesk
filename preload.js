/* ============================================================
   DEVDESK - ELECTRON PRELOAD SCRIPT
   Securely expose IPC methods to renderer process
   ============================================================ */

const { contextBridge, ipcRenderer } = require('electron');

/**
 * Safely expose IPC methods to the renderer process
 * This follows Electron security best practices with context isolation
 */
contextBridge.exposeInMainWorld('api', {
  /**
   * Select a folder for file organization
   * @returns {Promise<string|null>} The selected folder path or null
   */
  selectFolder: () => ipcRenderer.invoke('select-folder'),

  /**
   * Organize files in the selected folder
   * @returns {Promise<string>} The organization result message
   */
  organizeFiles: () => ipcRenderer.invoke('organize-files'),

  /**
   * Get all saved code snippets
   * @returns {Promise<Array>} Array of saved snippets
   */
  getSnippets: () => ipcRenderer.invoke('get-snippets'),

  /**
   * Save a new code snippet
   * @param {Object} snippet - The snippet to save
   * @param {string} snippet.title - Snippet title
   * @param {string} snippet.tag - Language/tag
   * @param {string} snippet.code - Code content
   * @returns {Promise<Object>} Success response
   */
  saveSnippet: (snippet) => ipcRenderer.invoke('save-snippet', snippet),

  /**
   * Get current system statistics
   * @returns {Promise<Object>} System stats including memory, CPU, etc.
   */
  getSystemStats: () => ipcRenderer.invoke('get-system-stats'),
});

console.log('✅ Preload script loaded - IPC methods exposed');