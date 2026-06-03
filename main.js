/* ============================================================
   DEVDESK - ELECTRON MAIN PROCESS
   Modern refactored code with improved error handling
   ============================================================ */

const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const path = require('path');
const { execFile } = require('child_process');
const fs = require('fs');
const os = require('os');

// ==================== CONSTANTS ====================

const SNIPPET_FILE = path.join(__dirname, 'snippets.json');
const PYTHON_ORGANIZER = path.join(__dirname, 'python', 'organizer.py');
const WINDOW_WIDTH = 1200;
const WINDOW_HEIGHT = 800;

// ==================== STATE ====================

let mainWindow = null;
let selectedPath = '';

// ==================== UTILITIES ====================

/**
 * Ensure snippets file exists
 */
function initializeSnippetsFile() {
  if (!fs.existsSync(SNIPPET_FILE)) {
    try {
      fs.writeFileSync(SNIPPET_FILE, JSON.stringify([], null, 2));
      console.log('✅ Snippets file created');
    } catch (error) {
      console.error('❌ Failed to create snippets file:', error);
    }
  }
}

/**
 * Safe JSON read from file
 */
function readSnippetsFile() {
  try {
    const data = fs.readFileSync(SNIPPET_FILE, 'utf-8');
    return JSON.parse(data);
  } catch (error) {
    console.error('❌ Error reading snippets file:', error);
    return [];
  }
}

/**
 * Safe JSON write to file
 */
function writeSnippetsFile(data) {
  try {
    fs.writeFileSync(SNIPPET_FILE, JSON.stringify(data, null, 2));
    return true;
  } catch (error) {
    console.error('❌ Error writing snippets file:', error);
    return false;
  }
}

// ==================== WINDOW CREATION ====================

/**
 * Create and configure main application window
 */
function createWindow() {
  mainWindow = new BrowserWindow({
    width: WINDOW_WIDTH,
    height: WINDOW_HEIGHT,
    minWidth: 800,
    minHeight: 600,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      enableRemoteModule: false,
      sandbox: true,
    },
    icon: process.platform === 'win32' 
      ? path.join(__dirname, 'assets/icon.ico') 
      : undefined,
  });

  // Load the renderer
  const startUrl = path.join(__dirname, 'renderer', 'index.html');
  mainWindow.loadFile(startUrl);

  // Open DevTools in development (comment out for production)
  // mainWindow.webContents.openDevTools();

  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  console.log('✅ Window created');
}

// ==================== IPC HANDLERS ====================

/**
 * Handle folder selection dialog
 */
ipcMain.handle('select-folder', async () => {
  try {
    const result = await dialog.showOpenDialog(mainWindow, {
      properties: ['openDirectory'],
      title: 'Select Folder to Organize',
    });

    if (!result.canceled && result.filePaths.length > 0) {
      selectedPath = result.filePaths[0];
      return selectedPath;
    }

    return null;
  } catch (error) {
    console.error('❌ Error selecting folder:', error);
    throw error;
  }
});

/**
 * Handle file organization via Python script
 */
ipcMain.handle('organize-files', async () => {
  return new Promise((resolve, reject) => {
    if (!selectedPath) {
      return reject(new Error('No folder selected'));
    }

    // Use execFile instead of exec for better security
    execFile('python', [PYTHON_ORGANIZER, selectedPath], (error, stdout, stderr) => {
      if (error) {
        console.error('❌ Organization error:', stderr);
        return reject(stderr || error.message);
      }

      const output = stdout.trim();
      console.log('✅ Files organized:', output);
      resolve(output);
    });
  });
});

/**
 * Get system statistics
 */
ipcMain.handle('get-system-stats', () => {
  try {
    const totalMem = os.totalmem();
    const freeMem = os.freemem();
    const usedMem = totalMem - freeMem;
    const cpuCount = os.cpus().length;

    return {
      totalMem,
      freeMem,
      usedMem,
      cpuCount,
      platform: os.platform(),
      arch: os.arch(),
      uptime: os.uptime(),
    };
  } catch (error) {
    console.error('❌ Error getting system stats:', error);
    throw error;
  }
});

/**
 * Get all saved snippets
 */
ipcMain.handle('get-snippets', () => {
  const snippets = readSnippetsFile();
  return snippets;
});

/**
 * Save a new snippet
 */
ipcMain.handle('save-snippet', (event, snippet) => {
  try {
    // Validate snippet structure
    if (!snippet.title || !snippet.tag || !snippet.code) {
      throw new Error('Invalid snippet: missing required fields');
    }

    const snippets = readSnippetsFile();
    const newSnippet = {
      id: Date.now(),
      title: snippet.title,
      tag: snippet.tag,
      code: snippet.code,
      createdAt: new Date().toISOString(),
    };

    snippets.push(newSnippet);

    if (writeSnippetsFile(snippets)) {
      console.log('✅ Snippet saved:', newSnippet.title);
      return { success: true, message: 'Snippet saved successfully' };
    } else {
      throw new Error('Failed to write snippet file');
    }
  } catch (error) {
    console.error('❌ Error saving snippet:', error);
    throw error;
  }
});

// ==================== APP EVENTS ====================

/**
 * App ready event
 */
app.whenReady().then(() => {
  console.log('🚀 Electron app ready');
  initializeSnippetsFile();
  createWindow();

  app.on('activate', () => {
    // On macOS, re-create window when dock icon is clicked
    if (mainWindow === null) {
      createWindow();
    }
  });
});

/**
 * App quit event (all windows closed)
 */
app.on('window-all-closed', () => {
  // On macOS, apps typically stay active until explicitly quit
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

/**
 * Handle uncaught exceptions
 */
process.on('uncaughtException', (error) => {
  console.error('❌ Uncaught exception:', error);
});

console.log('📦 DevDesk - Main Process Initialized');