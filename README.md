<p align="center">
  <img src="assets/logo.svg" alt="MailSpoof Logo" width="420">
</p>

# MailSpoof

Authorized email security testing and awareness training tool with a **Flask Web UI** (`web_ui.py`) and a **Python CLI** (`mailspoof`).

> **Legal Notice:** Use this tool only on systems, domains, and mailboxes you own or have explicit written authorization to test.

---

## Features

- **Web UI (`web_ui.py`)**: Browser-based interface on `http://127.0.0.1:5000` with template selection, HTML/source preview, MX record lookup, and SMTP profile support.
- **CLI (`mailspoof`)**: Command-line interface for running tests, managing SMTP profiles, previewing templates, and generating audit reports.
- **Built-in SMTP Test Server**: Multi-threaded local SMTP server with optional upstream relay forwarding.
- **SMTP Profiles**: Save and reuse named SMTP configurations (`~/.mailspoof/config.json`).
- **Docker Support**: Ready-to-use `Dockerfile` and `docker-compose.yml`.

---

## Requirements

- **Python 3.8+** (`dnspython>=2.1.0`, `flask>=3.0`)
- **Git**

---

## Installation

### Linux (Debian / Ubuntu / Fedora / Arch)

1. **Install Python & Git** (if not already installed):
   ```bash
   # Debian / Ubuntu
   sudo apt update && sudo apt install -y python3 python3-venv python3-pip git

   # Fedora / RHEL
   sudo dnf install -y python3 python3-pip git

   # Arch Linux
   sudo pacman -S --needed python python-pip git
   ```

2. **Clone the repository and create a virtual environment:**
   ```bash
   git clone https://github.com/TeraByteCoder/MailSpoof.git
   cd MailSpoof
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Run the Web UI or CLI:**
   ```bash
   # Start the Web UI (http://127.0.0.1:5000)
   python web_ui.py

   # Or use the CLI
   python mailspoof --help
   python mailspoof list
   ```

*(Optional)* You can also run `bash install.sh` to install the `mailspoof` CLI system-wide on supported Linux distributions.

---

### Windows (PowerShell / Command Prompt)

1. **Install prerequisites:**
   - Install **Python 3.8+** from [python.org](https://www.python.org/downloads/) — make sure to check **"Add python.exe to PATH"** during installation.
   - Install **Git for Windows** from [git-scm.com](https://git-scm.com/download/win).

2. **Clone the repository and create a virtual environment (PowerShell):**
   ```powershell
   git clone https://github.com/TeraByteCoder/MailSpoof.git
   cd MailSpoof
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   > If PowerShell blocks script activation, run once:
   > ```powershell
   > Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   > ```
   > Or use Command Prompt (`cmd.exe`):
   > ```cmd
   > .venv\Scripts\activate.bat
   > ```

3. **Install dependencies:**
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Run the Web UI or CLI:**
   ```powershell
   # Start the Web UI (http://127.0.0.1:5000)
   python web_ui.py

   # Or use the CLI
   python mailspoof --help
   python mailspoof list
   ```

   > **Note on Windows:** Direct port 25 outbound connections may be blocked by Windows Firewall or your ISP. For reliable testing on Windows, configure an authenticated SMTP relay profile (`python mailspoof profile add ...`) or use WSL2.

---

## Usage

### Web UI

Start the local web server:

```bash
python web_ui.py
```

Open `http://127.0.0.1:5000` in your browser. From there you can:
- Select a built-in template or write a custom message
- Preview the rendered HTML and raw source before sending
- Resolve the target domain's MX record automatically or manually
- Choose a saved SMTP profile or enter custom SMTP credentials

### CLI Quick Reference

```bash
# List available templates
python mailspoof list

# Preview a template by ID
python mailspoof preview 1

# Add an SMTP relay profile
python mailspoof profile add myrelay --host smtp.example.com --port 587 --user user@example.com --pass APP_PASSWORD --use-tls

# List saved SMTP profiles
python mailspoof profile list

# Start the built-in SMTP server (port 2525)
python mailspoof server

# View audit logs or generate a report
python mailspoof logs
python mailspoof report --format json
```

---

## License

Licensed under the **Apache License 2.0**. See [LICENSE](LICENSE) for details.
