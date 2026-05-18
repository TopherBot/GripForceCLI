#!/usr/bin/env python3
"""GripForceCLI – tiny utility for live‑reloading grip‑strength profiles.

Features:
  * Load modular JSON profiles.
  * Optional live‑reload using watchdog.
  * Configurable key → profile mapping.

Author: TopherBot <topherbot@proton.me>
"""

import argparse
import json
import sys
import threading
import time
from pathlib import Path

# ---------- Helper Classes ----------

class ProfileStore:
    """Holds the profiles and the currently active one."""

    def __init__(self, path: Path):
        self.path = path
        self._profiles = {}
        self.active = None
        self._load()

    def _load(self):
        try:
            with self.path.open('r', encoding='utf-8') as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError('Root JSON must be an object mapping names to profiles')
            self._profiles = data
            print(f"[INFO] Loaded {len(self._profiles)} profiles from {self.path}")
        except Exception as e:
            print(f"[ERROR] Failed to load profiles: {e}")
            self._profiles = {}

    def reload(self):
        self._load()

    def get(self, name):
        return self._profiles.get(name)

    def list_names(self):
        return list(self._profiles.keys())

    def set_active(self, name):
        if name not in self._profiles:
            print(f"[WARN] Profile '{name}' does not exist")
            return False
        self.active = name
        profile = self._profiles[name]
        print(f"[ACTIVE] Profile '{name}' -> {profile}")
        return True

# ---------- Live‑Reload (optional) ----------

def start_watcher(store: ProfileStore, stop_event: threading.Event):
    """Start a watchdog observer in a background thread.
    Returns immediately; the thread runs until `stop_event` is set.
    """
    try:
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
    except ImportError:
        print('[WARN] watchdog not installed – live‑reload disabled')
        return None

    class ReloadHandler(FileSystemEventHandler):
        def __init__(self, target_path: Path):
            self.target_path = target_path.resolve()

        def on_modified(self, event):
            if Path(event.src_path).resolve() == self.target_path:
                print('[INFO] Detected change, reloading profiles...')
                store.reload()

    handler = ReloadHandler(store.path)
    observer = Observer()
    observer.schedule(handler, str(store.path.parent), recursive=False)
    observer.start()
    print(f'[INFO] Watching {store.path} for changes')

    def monitor():
        while not stop_event.is_set():
            time.sleep(0.5)
        observer.stop()
        observer.join()
        print('[INFO] File watcher stopped')

    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    return thread

# ---------- Key Input Loop ----------

def key_listener(key_map, store, stop_event):
    """Simple blocking key listener using stdin (cross‑platform limited)."""
    print('[INFO] Press mapped keys followed by ENTER to switch profiles. Ctrl‑C to exit.')
    try:
        while not stop_event.is_set():
            line = sys.stdin.readline()
            if not line:
                break  # EOF
            key = line.strip()
            if key in key_map:
                profile_name = key_map[key]
                store.set_active(profile_name)
            else:
                print(f"[INFO] Unknown key '{key}'. Available: {', '.join(key_map.keys())}")
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()

# ---------- Main ----------

def parse_key_map(pairs):
    mapping = {}
    for pair in pairs:
        if '=' not in pair:
            raise argparse.ArgumentTypeError(f"Invalid mapping '{pair}'. Use KEY=PROFILE.")
        key, profile = pair.split('=', 1)
        mapping[key] = profile
    return mapping

def main():
    parser = argparse.ArgumentParser(description='GripForceCLI – live‑reload JSON grip profiles with key bindings')
    parser.add_argument('--config', required=True, help='Path to JSON profile file')
    parser.add_argument('--map', action='append', default=[], metavar='KEY=PROFILE', help='Bind a key to a profile (repeatable)')
    parser.add_argument('--no-watch', action='store_true', help='Disable live‑reload even if watchdog is present')
    args = parser.parse_args()

    config_path = Path(args.config).expanduser().resolve()
    if not config_path.is_file():
        print(f'[ERROR] Config file "{config_path}" does not exist')
        sys.exit(1)

    key_map = parse_key_map(args.map)
    if not key_map:
        print('[WARN] No key mappings provided – the program will only load profiles')

    store = ProfileStore(config_path)

    stop_event = threading.Event()
    watcher_thread = None
    if not args.no_watch:
        watcher_thread = start_watcher(store, stop_event)

    # Start key listener (runs in main thread)
    key_listener(key_map, store, stop_event)

    # Clean up
    if watcher_thread:
        stop_event.set()
        watcher_thread.join()

    print('[INFO] Bye!')

if __name__ == '__main__':
    main()
