import json
import os
import tempfile
import unittest
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request, urlopen

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['HACKATHON_DB'] = os.path.join(self.tmp.name, 'test.db')
        os.environ['HACKATHON_QUIET'] = '1'
        import importlib, db, app
        importlib.reload(db); importlib.reload(app)
        db.init_db()
        self.app = app
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), app.Handler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(timeout=2); self.tmp.cleanup()

    def request(self, path, method='GET', data=None):
        body = None if data is None else json.dumps(data).encode()
        req = Request(self.base + path, data=body, method=method, headers={'Content-Type':'application/json'})
        with urlopen(req, timeout=5) as r:
            return json.loads(r.read().decode())

    def test_seeded_agenda_contains_all_required_sections(self):
        sections = self.request('/api/sections')
        self.assertEqual(7, len(sections))
        self.assertEqual('Skład zespołu', sections[0]['title'])
        self.assertTrue(any('Ekonomia procesu' == s['title'] for s in sections))
        self.assertGreaterEqual(sum(len(s['questions']) for s in sections), 20)

    def test_answer_update_changes_summary_progress(self):
        sections = self.request('/api/sections')
        qid = sections[0]['questions'][0]['id']
        updated = self.request(f'/api/answers/{qid}', 'PUT', {'answer':'4 osoby: PM, UX, Backend, Frontend', 'status':'answered'})
        self.assertEqual('answered', updated['status'])
        summary = self.request('/api/summary')
        self.assertEqual(1, summary['questions_answered'])
        self.assertGreater(summary['completion_percent'], 0)

    def test_can_create_cost_artifact_quality_insight_and_demo_step(self):
        artifact = self.request('/api/artifacts', 'POST', {'title':'Nagranie demo','type':'video','owner':'QA','url':'','notes':'final'})
        self.assertEqual('Nagranie demo', artifact['title'])
        cost = self.request('/api/costs', 'POST', {'label':'E2E','provider':'LLM','input_tokens':100,'output_tokens':50,'amount':1.5,'currency':'USD'})
        self.assertEqual('E2E', cost['label'])
        quality = self.request('/api/quality', 'POST', {'name':'Smoke','category':'e2e','status':'passed','evidence':'curl /api/health'})
        self.assertEqual('passed', quality['status'])
        insight = self.request('/api/insights', 'POST', {'kind':'learning','text':'Małe kroki działają lepiej','impact':'high'})
        self.assertEqual('learning', insight['kind'])
        step = self.request('/api/demo-script', 'POST', {'position':9,'title':'Q&A','speaker':'Team','script':'Pytania jury','duration_seconds':120})
        self.assertEqual('Q&A', step['title'])

if __name__ == '__main__':
    unittest.main()
