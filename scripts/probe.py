import json
import sys
import time
from urllib.request import urlopen


expected_version = sys.argv[1]
requests_count = int(sys.argv[2])

success = 0
failed = 0
versions = set()

base_url = "http://robot-service:8000"

for number in range(1, requests_count + 1):
    try:
        started = time.monotonic()

        with urlopen(base_url + "/health", timeout=2) as response:
            health = json.load(response)

        with urlopen(base_url + "/", timeout=2) as response:
            info = json.load(response)

        if health["status"] != "ok":
            raise RuntimeError("Service is not healthy")

        version = info["version"]

        if expected_version != "*" and version != expected_version:
            raise RuntimeError("Unexpected application version")

        elapsed = (time.monotonic() - started) * 1000

        versions.add(version)
        success += 1

        print(
            f"Request {number}: HTTP 200 | "
            f"version={version} | "
            f"latency={elapsed:.2f} ms",
            flush=True,
        )

    except Exception as error:
        failed += 1

        print(
            f"Request {number}: FAILED | {error}",
            flush=True,
        )

    time.sleep(0.5)

print(f"Successful: {success}")
print(f"Failed: {failed}")
print(f"Versions: {sorted(versions)}")

sys.exit(1 if failed else 0)
