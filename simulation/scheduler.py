from collections import deque

class FIFOQueue:
    def __init__(self, buffer_size):
        self.buffer_size = buffer_size
        self.queue = deque()

    def enqueue(self, item):
        if len(self.queue) < self.buffer_size:
            self.queue.append(item)
        else:
            # NON-pushout: DROP the incoming item when full
            pass

    def dequeue(self):
        if self.queue:
            return self.queue.popleft()
        return None

    def __len__(self):
        return len(self.queue)


class LIFOQueue:
    def __init__(self, buffer_size):
        self.buffer_size = buffer_size
        self.stack = []

    def enqueue(self, item):
        if len(self.stack) < self.buffer_size:
            self.stack.append(item)
        else:
            # NON-pushout: DROP the incoming item when full
            pass

    def dequeue(self):
        if self.stack:
            return self.stack.pop()
        return None

    def __len__(self):
        return len(self.stack)


class FIFOPushOutQueue:
    def __init__(self, buffer_size):
        self.buffer_size = buffer_size
        self.queue = deque()

    def enqueue(self, item):
        if len(self.queue) < self.buffer_size:
            self.queue.append(item)
        else:
            # PUSHOUT: evict the OLDEST to keep the newest
            self.queue.popleft()
            self.queue.append(item)

    def dequeue(self):
        if self.queue:
            return self.queue.popleft()
        return None

    def __len__(self):
        return len(self.queue)


class LIFOPushOutQueue:
    def __init__(self, buffer_size):
        self.buffer_size = buffer_size
        self.stack = []

    def enqueue(self, item):
        if len(self.stack) < self.buffer_size:
            self.stack.append(item)
        else:
            # PUSHOUT: evict the OLDEST (index 0) to keep the newest
            self.stack.pop(0)
            self.stack.append(item)

    def dequeue(self):
        if self.stack:
            return self.stack.pop()
        return None

    def __len__(self):
        return len(self.stack)
