from collections.abc import Callable
from pathlib import Path
from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer


class CallbackHandler(FileSystemEventHandler):
    def __init__(self, callback: Callable[[str, str], None]) -> None:
        self.callback = callback

    def on_created(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self.callback("created", event.src_path)

    def on_modified(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self.callback("modified", event.src_path)


def watch_directory(path: Path, callback: Callable[[str, str], None]) -> Observer:
    path.mkdir(parents=True, exist_ok=True)
    observer = Observer()
    observer.schedule(CallbackHandler(callback), str(path), recursive=True)
    observer.start()
    return observer
