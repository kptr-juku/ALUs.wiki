"""Sample allocated/apparent workspace sizes and free disk every 15 seconds."""
import datetime
import json
import os
from pathlib import Path
import shutil
import signal
import threading

run = Path(__file__).resolve().parent
stop = threading.Event()
signal.signal(signal.SIGTERM, lambda *_: stop.set())
signal.signal(signal.SIGINT, lambda *_: stop.set())


def usage(path):
    apparent = allocated = 0
    for root, _, names in os.walk(path):
        for name in names:
            try:
                s = (Path(root) / name).stat()
                apparent += s.st_size
                allocated += s.st_blocks * 512
            except FileNotFoundError:
                pass
    return dict(apparent_bytes=apparent, allocated_bytes=allocated)


with (run / 'logs/disk-samples.jsonl').open('w', buffering=1) as out:
    while True:
        out.write(json.dumps(dict(
            utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            free_bytes=shutil.disk_usage(run).free,
            scratch=usage(run / 'scratch'), output=usage(run / 'output'))) + '\n')
        if stop.is_set():
            break
        stop.wait(15)
