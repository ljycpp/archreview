from tests import fixtures
"""Local HTTP integration test; no external model calls or file deletion."""
import base64
import json
import os
import uuid
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[1]
        data=root/'data'/'http-tests'/uuid.uuid4().hex
        cls.process=subprocess.Popen([sys.executable, str(root / 'src' / 'app.py')],cwd=root,
            env=dict(os.environ,PORT='8098',ARCHREVIEW_DATA=str(data),ARCHREVIEW_CONFIG=str(data/'.env'),API_KEY=''),
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        for _ in range(50):
            if cls.process.poll() is not None:raise RuntimeError('测试端口8098被占用或进程启动失败')
            try:cls.call('/api/config');return
            except OSError:time.sleep(.1)
        cls.process.terminate();cls.process.wait(timeout=5)
        raise RuntimeError('服务启动超时')

    @classmethod
    def tearDownClass(cls):
        cls.process.terminate();cls.process.wait(timeout=5)

    @staticmethod
    def call(path,data=None,origin=None):
        headers={'Content-Type':'application/json'}
        if origin:headers['Origin']=origin
        req=urllib.request.Request('http://127.0.0.1:8098'+path,
            data=None if data is None else json.dumps(data).encode(),headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return r.status,r.read()
        except urllib.error.HTTPError as err:
            with err:return err.code,err.read()

    def test_offline_workflow(self):
        package=fixtures.package()
        archive=base64.b64encode(package.read_bytes()).decode()
        status,body=self.call('/api/projects',{'zip':archive,'filename':r'C:\fakepath\自习室预约.zip'})
        self.assertEqual(201,status);pid=json.loads(body)['version_id']
        status,body=self.call('/api/reviews',{'version_id':pid,'mode':'tools_only'})
        self.assertEqual(202,status);rid=json.loads(body)['review_id']
        for _ in range(50):
            _,body=self.call('/api/reviews/'+rid);report=json.loads(body)
            if report['status'] in ('PARTIAL','COMPLETED','FAILED'):break
            time.sleep(.2)
        self.assertEqual('PARTIAL',report['status']);self.assertEqual(6,len(report['coverage']))
        self.assertEqual('自习室预约.zip',report['project_filename'])
        self.assertTrue(report['scan']['structure']['nodes'])
        status,body=self.call('/api/projects',{'zip':archive,'filename':'自习室预约-修改版.zip'})
        self.assertEqual(201,status)
        status,body=self.call('/api/reviews',{'version_id':json.loads(body)['version_id'],'baseline_review_id':rid})
        self.assertEqual(202,status)
        check_id=json.loads(body)['review_id']
        _,body=self.call('/api/reviews/'+check_id)
        self.assertEqual('自习室预约-修改版.zip',json.loads(body)['project_filename'])
        self.assertEqual(200,self.call('/api/reviews/'+rid+'/compare',{'other_review_id':rid})[0])
        self.assertEqual(200,self.call('/api/reviews/'+rid+'/cancel',{})[0])
        self.assertEqual('CANCELLED',json.loads(self.call('/api/reviews/'+rid)[1])['status'])
        self.assertEqual(200,self.call('/api/reviews/'+rid+'/delete',{})[0])
        self.assertEqual(404,self.call('/api/reviews/'+rid)[0])
        self.assertNotIn(rid,[r['id'] for r in json.loads(self.call('/api/reviews')[1])])
        self.assertEqual(400,self.call('/api/reviews/'+pid+'/delete',{})[0])

    def test_input_and_secret_boundary(self):
        self.assertEqual(200,self.call('/')[0])
        status,html=self.call('/?review=abc')
        self.assertEqual(200,status);self.assertIn(b'<!doctype html>',html.lower())
        _,body=self.call('/api/config');self.assertNotIn(b'sk-',body)
        self.assertEqual(400,self.call('/api/projects',{'zip':'invalid!'})[0])
        self.assertEqual(400,self.call('/api/projects',{},'https://invalid.test')[0])

    def test_automatic_review_only_offers_resume_for_external_blockers(self):
        package=fixtures.package()
        status,body=self.call('/api/projects',{'zip':base64.b64encode(package.read_bytes()).decode()})
        self.assertEqual(201,status)
        version_id=json.loads(body)['version_id']
        self.assertEqual(400,self.call('/api/reviews',{'version_id':version_id,'scope_mode':'auto'})[0])
        self.assertEqual(400,self.call('/api/reviews',{'version_id':version_id,'scope_mode':'all','max_rounds':6})[0])
        status,body=self.call('/api/reviews',{'version_id':version_id,'scope_mode':'selected',
                                               'requested_attributes':['testability'],'max_rounds':3})
        self.assertEqual(202,status)
        url='/api/reviews/'+json.loads(body)['review_id']

        def waiting(attempt):
            for _ in range(60):
                _,body=self.call(url)
                report=json.loads(body)
                work=report['workflow']
                job=work['attributes']['testability']
                if report['status']=='WAITING_INPUT' and job['status']=='ERROR' and job['attempt']==attempt:
                    return report,job
                time.sleep(.1)
            self.fail('审查没有进入预计的人工处置状态')

        report,job=waiting(1)
        self.assertEqual('',report['project_filename'])
        self.assertNotIn('runner',report['workflow'])
        self.assertEqual(3,report['workflow']['max_rounds'])
        self.assertEqual({'target':'testability','code':'configuration'},report['workflow']['pause'])
        self.assertTrue(any(line['speaker']=='P' and line.get('recipient')=='Q' for line in report['workflow']['messages']))
        self.assertEqual('configuration',job['error']['code'])
        action={'target':'testability','action':'accept_incomplete','revision':report['workflow']['revision']}
        self.assertEqual(409,self.call(url+'/actions',action)[0])
        self.assertEqual(409,self.call(url+'/actions',dict(action,action='replan'))[0])
        action['action']='retry'
        self.assertEqual(202,self.call(url+'/actions',action)[0])
        self.assertEqual(409,self.call(url+'/actions',action)[0])
        report,job=waiting(2)
        self.assertEqual('PENDING',report['workflow']['advice']['status'])
        self.assertEqual(200,self.call('/review_controls.js')[0])

if __name__=='__main__':unittest.main()
