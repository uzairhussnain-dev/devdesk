# DevDesk

A modern desktop application for file organization, code snippet management, and system monitoring.

## Features

- **📁 File Organizer** - Automatically organize files by type (Images, Videos, Documents, Code, etc.)
- **💾 Snippet Manager** - Save, organize, and search your code snippets
- **📊 System Dashboard** - Monitor CPU, memory, and platform information in real-time

## Installation

### Requirements
- Node.js v14+
- Python 3.6+

### Setup
```bash
npm install
npm start
```

## Usage

### Start Application
```bash
npm start
```

### Development Mode
```bash
npm run dev
```

### Run Tests
```bash
npm test
```

## How to Use

### File Organizer
1. Click "Browse" to select a folder
2. Click "Organize Files" to automatically sort files by type
3. Files will be organized into categories (Images, Videos, Documents, etc.)

### Snippet Manager
1. Enter snippet title and language
2. Paste your code
3. Click "Save Snippet"
4. Use search to find snippets by title, language, or code

### System Dashboard
- View real-time CPU cores, platform, memory usage
- Dashboard updates automatically every second

## Project Structure
```
DevDesk/
├── main.js              # Electron main process
├── preload.js           # IPC bridge
├── package.json         # Dependencies
├── renderer/            # UI files
│   ├── index.html
│   ├── style.css
│   └── app.js
└── python/              # Python utilities
    ├── organizer.py
    ├── cleaner.py
    └── automation.py
```

## License

MIT
