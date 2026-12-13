"""Progress guard for this harness's deliberately alternating RPM fixture.

This is not a production freshness rule or a source-to-photon latency measure.
Sample off the fixture's one-second period to avoid a once-per-second alias.
"""
import hashlib
import json


class VisibleProgress:
    def __init__(self, path, max_same_seconds=5):
        self.path = path
        self.max_same_seconds = max_same_seconds
        self.last_hash = None
        self.last_change = None
        self.next_sample = 0
        self.count = 0

    def observe(self, now, pixels, source_index):
        if now < self.next_sample:
            return
        self.next_sample = now + 0.27
        digest = hashlib.sha256(pixels).hexdigest()
        if digest != self.last_hash:
            self.last_change = now
            self.last_hash = digest
        unchanged = now-self.last_change
        record = dict(sample=self.count, host_monotonic_seconds=now,
                      cluster_region_sha256=digest, source_index=source_index,
                      unchanged_seconds=unchanged)
        with self.path.open('x' if self.count == 0 else 'a') as stream:
            stream.write(json.dumps(record)+'\n')
        self.count += 1
        assert unchanged <= self.max_same_seconds, 'Frozen cluster image while the RPM fixture is alternating'
