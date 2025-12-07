import threading
import queue
import time
from verification_adapters import mock_verify_identity, provider_verify_identity
from dotenv import load_dotenv
import os

load_dotenv()
VERIFICATION_API_URL = os.getenv('VERIFICATION_API_URL')

TASK_QUEUE = queue.Queue()
_worker = None

class Worker(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.running = True

    def run(self):
        while self.running:
            try:
                task = TASK_QUEUE.get(timeout=1)
            except queue.Empty:
                continue
            try:
                self.handle(task)
            except Exception as e:
                print('Worker error', e)
            finally:
                TASK_QUEUE.task_done()

    def handle(self, task):
        if task.get('type') == 'verify':
            cand = task.get('candidate', {})
            try:
                if VERIFICATION_API_URL:
                    result = provider_verify_identity(cand.get('name'), cand.get('email'), cand.get('phone'))
                else:
                    result = mock_verify_identity(cand.get('name'), cand.get('email'), cand.get('phone'))
            except Exception as e:
                result = {'error': str(e)}
            # In a full app, save result to DB. Here we just print it.
            print('Verification result for candidate:', cand.get('name'), result)

def enqueue(task: dict):
    TASK_QUEUE.put(task)

def start_worker():
    global _worker
    if _worker is None:
        _worker = Worker()
        _worker.start()
