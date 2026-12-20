import unittest,tempfile,threading,json,http.client
from pathlib import Path
from http.server import ThreadingHTTPServer
import app

class Quiet(app.Handler):
    def log_message(self,*args): pass

class HttpTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.original=app.DB
        app.DB=Path(self.temp.name)/'test.db'
        self.server=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
        app.DB=self.original;self.temp.cleanup()
    def req(self,method,path,data=None,cookie=None,headers=None):
        h={'Content-Type':'application/json',**(headers or {})}
        if cookie:h['Cookie']=cookie
        c=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=5)
        try:
            c.request(method,path,json.dumps(data) if data is not None else None,h)
            r=c.getresponse()
            return r.status,dict(r.getheaders()),r.read()
        finally:c.close()
    def test_workflow(self):
        status,h,_=self.req('GET','/')
        self.assertEqual(status,200)
        self.assertIn('Content-Security-Policy',h)
        cookie=h['Set-Cookie'].split(';')[0]
        self.assertIn('HttpOnly',h['Set-Cookie'])
        self.assertEqual(self.req('POST','/api/run',{},cookie)[0],200)
        history=json.loads(self.req('GET','/api/history',cookie=cookie)[2])
        self.assertEqual(len(history),1)
        path='/api/history/'+str(history[0]['id'])
        self.assertEqual(self.req('GET',path,cookie=cookie)[0],200)
        self.assertEqual(self.req('GET',path)[0],404)
        self.assertEqual(self.req('DELETE',path)[0],404)
        self.assertEqual(self.req('POST','/api/compare',{},cookie)[0],200)
        self.assertEqual(self.req('DELETE',path,cookie=cookie)[0],200)
        self.assertEqual(self.req('GET',path,cookie=cookie)[0],404)
    def test_security(self):
        self.assertEqual(self.req('GET','/',headers={'Host':'example.invalid'})[0],403)
        self.assertEqual(self.req('POST','/api/run',{},headers={'Origin':'https://example.invalid'})[0],403)
        self.assertEqual(self.req('POST','/api/run',{},headers={'Content-Type':'text/plain'})[0],415)
        self.assertEqual(self.req('POST','/api/run',{'x':'x'*33000})[0],413)
        self.assertEqual(self.req('POST','/api/run',{'workers':0})[0],400)
        self.assertEqual(self.req('GET','/../app.py')[0],404)
        self.assertEqual(self.req('GET','/app.js')[0],200)
        self.assertEqual(self.req('GET','/style.css')[0],200)
