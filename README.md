# GripForceCLI

**GripForceCLI** is a minimal command‑line utility that:

- Loads a JSON file describing one or more *grip‑strength profiles*.
- Watches the file for changes and reloads the profiles in real‑time (live‑reload).
- Lets you bind arbitrary controller/key names to profile actions via a simple mapping.

It’s designed to be a lightweight building block you can drop into any external project that needs on‑the‑fly grip‑strength tweaking.

## Features

- **Modular JSON profiles** – define any number of named profiles with `min`, `max`, and optional `step` values.
- **Live‑reload** – the program monitors the JSON file using `watchdog`; updates are applied instantly without restarting.
- **Configurable key mappings** – map any key (e.g., `a`, `b`, `up`, `down`) to a profile name via a command‑line argument or a small INI file.
- **Zero‑dependency run mode** – the core works with only the Python standard library; `watchdog` is optional for live‑reload.

## Quick Start

```bash
# Clone the repo (or just copy the two files)
git clone https://github.com/yourname/GripForceCLI.git
cd GripForceCLI

# Install optional live‑reload dependency (watchdog)
python -m pip install watchdog

# Create a sample profiles.json
cat > profiles.json <<'EOF'
{
  "soft": {"min": 10, "max": 30, "step": 5},
  "hard": {"min": 70, "max": 100, "step": 10}
}
EOF

# Run the CLI, mapping keys to profiles
python gripforce_cli.py --config profiles.json --map a=soft b=hard
```

Now press `a` or `b` in the terminal to switch the active grip profile. Edit *profiles.json* while the program is running – the changes will be applied automatically.

## Usage

```text
usage: gripforce_cli.py [-h] --config FILE [--map KEY=PROFILE ...] [--no-watch]

options:
  -h, --help            show this help message and exit
  --config FILE         Path to the JSON file containing grip profiles (required)
  --map KEY=PROFILE     Bind a keyboard key to a profile name; can be repeated
  --no-watch            Disable live‑reload (useful if watchdog is not installed)
```

## Extending the Project

- Integrate with a robotics SDK to send the active profile to hardware.
- Add a web UI that displays the current profile and lets users edit them.
- Bundle the key‑mapping logic into a reusable Python module for other tools.

---

*Enjoy rapid, modular control of your grip strengths!*