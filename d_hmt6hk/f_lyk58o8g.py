import time

class CircuitBreaker:
    def __init__(self, failure_threshold, recovery_timeout):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None

    def is_open(self):
        if self.failure_count < self.failure_threshold:
            return False
        if self.last_failure_time is None:
            return False
        return time.time() - self.last_failure_time < self.recovery_timeout

    def record_success(self):
        self.failure_count = 0
        self.last_failure_time = None

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = time.time()