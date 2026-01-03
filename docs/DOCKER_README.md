# Docker Instructions for Book Speaker

## Prerequisites
- Docker Desktop installed and running.

## Option 1: Using Docker Compose (Recommended)

This method automatically sets up volume mapping so your PDFs in the `data/` folder are visible inside the container.

1.  **Build and Start:**
    ```powershell
    docker-compose up --build -d
    ```

2.  **Attach to the App (Connect to UI):**
    Because this is a Terminal UI app, you need to "attach" to the running container to interact with it.
    ```powershell
    docker attach book_speaker
    ```

    *To detach (leave running): Press `Ctrl+P`, then `Ctrl+Q`.*
    *To stop: Press `Ctrl+C` inside the app or run `docker-compose down`.*

## Option 2: Using Standard Docker Commands

1.  **Build Image:**
    ```powershell
    docker build -t book-speaker .
    ```

2.  **Run Container:**
    We need `-it` for interactive mode and `-v` to map your local `data` folder.
    ```powershell
    docker run -it -v "${PWD}/data:/app/data" -v "${PWD}/state.json:/app/state.json" book-speaker
    ```

## ⚠️ Important Note for Windows Users

**No Audio Output:** Docker containers on Windows (WSL2) cannot easily access your computer's speakers. 
- You will see the interface.
- It will "play" and logs will show success.
- **But you strictly won't hear sound** unless you configure a PulseAudio server on Windows and forward the socket (Advanced topic).

**Recommended Alternative:**
Use the Python script directly or build an `.exe` file for native Windows audio support.
