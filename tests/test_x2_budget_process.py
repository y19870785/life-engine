"""跨进程预算：两个进程共享同一 authorization，总请求数不得超过上限。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

WORKER = '''
import json, sys, time
sys.path[:0] = [sys.argv[1] + '/tools', sys.argv[1] + '/runtime']
import x2_model
config = x2_model.ModelConfig(json.loads(sys.argv[2]))
ledger = x2_model.Ledger(sys.argv[3], config)
done = 0
while True:
    try:
        ledger.reserve(1)
    except x2_model.ModelError as exc:
        if exc.code == 'MODEL_LEDGER_BUSY':
            time.sleep(0.05)
            continue
        break
    done += 1
print(done)
'''


def config_values(limit):
    return {
        'authorization_id': 'budget-process-test',
        'endpoint': 'https://api.example.com/v1/chat/completions',
        'model': 'test-model',
        'credential_ref': 'env:X2_MODEL_API_KEY',
        'max_requests_total': limit,
        'max_input_tokens_total': 100000,
        'max_output_tokens_total': 100000,
        'max_output_tokens_per_request': 1,
        'max_body_bytes': 16384,
        'timeout_seconds': 10,
        'temperature': 0.0,
    }


class ProcessBudgetTests(unittest.TestCase):
    def test_two_processes_share_one_limit(self):
        with tempfile.TemporaryDirectory(prefix='x2-budget-proc-') as directory:
            ledger = str(Path(directory) / 'ledger.json')
            payload = json.dumps(config_values(5))
            env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
            processes = [
                subprocess.Popen([sys.executable, '-I', '-B', '-X', 'utf8', '-c', WORKER,
                                  str(ROOT), payload, ledger],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True, encoding='utf-8', env=env)
                for _ in range(2)
            ]
            counts = []
            for process in processes:
                out, err = process.communicate(timeout=180)
                self.assertEqual(process.returncode, 0, err[-600:])
                counts.append(int(out.strip()))
            self.assertEqual(sum(counts), 5, '两个进程合计不能超过共享上限')
            data = json.loads(Path(ledger).read_text(encoding='utf-8'))
            self.assertEqual(data['requests'], 5)


if __name__ == '__main__':
    unittest.main()
