import time


class CanSend:
    def __init__(self, cooldown=5):
        self.cooldown = cooldown
        self.last_send_time = time.time() - cooldown

    def can_send(self):
        current_time = time.time()
        elapsed = current_time - self.last_send_time

        if elapsed >= self.cooldown:
            self.last_send_time = current_time
            return True
        return False
