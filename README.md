# Offline Doc Editor (Smart Office POC)

Create, edit, save, and load documents in the browser. Once you start the server, it runs both frontend and backend.

## How to run

1. Open a terminal in the project folder (`offline-doc-editor`).

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate          # Linux/macOS
   # venv\Scripts\activate          # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

4. Start the server:
   ```bash
   python backend/main.py
   ```

5. Open **http://localhost:8000** in your browser.

---

- Use Python 3.10+.
- Run from the **project root** (the folder that contains `backend/` and `frontend/`).

---

## Design Note – Offline-First Document Editing System

### 1. System Design

Designed as a **local, offline-first web application**: one server on the LAN, multiple browser clients.

**Architecture**

```
Browser (Editor UI)
   |
   | HTTP (JSON)  [LAN / localhost]
   |
FastAPI Server (Local)
   |
   | Local I/O
   |
File System + SQLite
```

### Key Design Choices

- **Runs fully offline:** All frontend assets and APIs are served by a local FastAPI server.
- **Frontend:** Browser-based editor (Quill.js) with plain HTML, CSS, and JavaScript.
- **Backend:** FastAPI with SQLite for metadata and filesystem storage for document content.
- **Browser–server:** Simple REST APIs over HTTP; JSON payloads.

### Multi-User & Voice

- **Multiple users on LAN:** Multiple browsers connect to the same local server; v1 uses last-write-wins.
- **Voice input (design):** Speech-to-text runs in the browser; transcribed text is inserted into the editor.

### 2. Document Editing

Use a proven browser-based editor instead of building one from scratch.

**Editor: Quill.js**

- Works fully offline
- Lightweight, no build step
- Outputs structured data (Delta JSON)

**Editing & formatting**

- Bold, headings, tables, alignment via editor toolbar
- Sender address, receiver block, and subject come from templates, not custom editor logic

**Saving & loading**

- Editor state serialized as JSON
- Saved via backend to local disk
- Loaded by rehydrating the editor from stored JSON

**Why this approach:** Keeps the system simple, reliable, and structured, without the complexity of building and maintaining a custom editor.

### 3. Voice Input (Speech-to-Text)

Voice dictation is another input method, not a separate document feature.

**Where it runs**

- In the browser, using offline speech recognition (e.g. Web Speech API or a local model later)

**Audio flow**

- Browser captures microphone input
- Audio is processed locally for speech-to-text
- No audio is sent to the server

**Text insertion**

- Transcribed text is inserted at the current cursor position via the editor’s API
- Treated like typed input, so undo/redo and formatting continue to work

This keeps voice input offline, simple, and integrated with the existing editor flow.

### 4. Templates & Standardization

Templates are first-class documents.

**Template format**

- Stored as Quill Delta JSON, same format as documents

**Creating documents from templates**

- New document is created by copying the template JSON
- User edits content without breaking the base structure

**Editing templates**

- Templates can be edited using the same editor
- Stored separately from regular documents

**Standardization**

- Templates define required sections (sender, receiver, subject, body)
- Light validation ensures required sections exist before saving

Using the same format for templates and documents keeps the system simple, consistent, and easy to extend.

### 5. Key Trade-offs

**Not in v1**

- Real-time collaboration
- Authentication and permissions
- Document locking and approvals
- Voice recognition implementation
- Version diffing and history UI

**Technical shortcuts avoided**

- Storing documents as raw HTML
- Building a custom text editor
- Adding cloud dependencies
- Over-engineering schemas or sync logic early

**Expected future complexity**

- Concurrent edits and conflict resolution
- Multi-user coordination and locking
- Template versioning and migrations
- Export formats (PDF/DOCX) and workflows

v1 deliberately favors simplicity and correctness, while leaving room to grow without a rewrite.

---

## What I Would Improve Next

- Add export support (PDF / DOCX)
- Improve template UX (inline selection, clearer locked vs editable sections)
- Introduce basic validation for required fields
- Add document locking to avoid accidental overwrites on LAN
- Implement voice input as an optional editor feature
- Prepare for multi-user collaboration with versioning or conflict detection

These build on the existing design without changing the core architecture.
