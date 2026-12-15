import base64
import http.client
import tempfile
import threading
import unittest
from pathlib import Path
from core.telemetry import cpu_percent, cpu_ticks, memory, temperature, power
from core.server import Server

class Metrics(unittest.TestCase):
    def test_cpu(self):
        self.assertEqual(cpu_percent((100,70),(200,150)),20.0)
        self.assertIsNone(cpu_percent((100,70),(100,70)))
        self.assertIsNone(cpu_percent(None,(200,150)))
    def test_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/"stat").write_text("cpu  10 0 5 80 5 0 0 0 0 0\n")
            self.assertEqual(cpu_ticks(p),(100,85))
            (p/"meminfo").write_text("MemTotal: 1000 kB\nMemAvailable: 600 kB\nSwapTotal: 0 kB\nSwapFree: 0 kB\n")
            ram,swap=memory(p)
            self.assertEqual(ram["percent"],40.0)
            self.assertIsNone(swap["percent"])
            self.assertIsNone(temperature(p))
            self.assertIsNone(power(p)["ac_online"])
    def test_sensor(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); h=p/"class/hwmon/hwmon0"; h.mkdir(parents=True)
            (h/"name").write_text("coretemp")
            (h/"temp1_input").write_text("42000")
            self.assertEqual(temperature(p),42.0)

class API(unittest.TestCase):
    def setUp(self):
        self.password="TestOnlyNotARealSecret123456"
        self.server=Server(("127.0.0.1",0),self.password,lambda:{"cpu_percent":None})
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
    def request(self,path,auth=False,method="GET",host=None):
        headers={}
        if auth:headers["Authorization"]="Basic "+base64.b64encode(("core:"+self.password).encode()).decode()
        if host:headers["Host"]=host
        c=http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=3)
        try:
            c.request(method,path,headers=headers)
            r=c.getresponse();return r.status,r.read(),r.getheaders()
        finally:c.close()
    def test_health(self):
        self.assertEqual(self.request("/api/v1/health")[0],200)
    def test_auth(self):
        self.assertEqual(self.request("/api/v1/host")[0],401)
        self.assertEqual(self.request("/")[0],401)
        self.assertEqual(self.request("/api/v1/host",True)[0],200)
    def test_read_only(self):
        self.assertEqual(self.request("/api/v1/host",True,"POST")[0],405)
        self.assertEqual(self.request("/.git/config",True)[0],404)
        self.assertEqual(self.request("/",True,host="example.invalid")[0],400)
    def test_assets(self):
        for path in ("/","/app.css","/app.js","/icon.svg"):
            status,body,headers=self.request(path,True)
            self.assertEqual(status,200);self.assertTrue(body)
            self.assertIn(("Cache-Control","no-store"),headers)
    def test_no_lan(self):
        with self.assertRaises(ValueError):
            Server(("0.0.0.0",0),self.password)
