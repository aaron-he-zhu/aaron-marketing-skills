"""Network-free API transport and provenance contracts for the value screen."""
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
API=load('api','scripts/adapters/skill-value-api.py')
SCREEN=load('screen','scripts/skill-value-screen.py')

class ApiTests(unittest.TestCase):
    def test_fixed_https_no_tools_and_headers_only(self):
        for provider,host in [('openai','api.openai.com'),('anthropic','api.anthropic.com'),('gemini','generativelanguage.googleapis.com')]:
            key='fixture-not-a-credential';req=API.build_request(provider,'test-model','public synthetic packet',4096,key)
            self.assertTrue(req.full_url.startswith('https://'+host+'/'))
            body=json.loads(req.data)
            self.assertNotIn('tools',body);self.assertNotIn('previous_response_id',body)
            self.assertNotIn(key,req.full_url);self.assertNotIn(key,req.data.decode())
            self.assertIn(key,dict(req.header_items()).values() if provider=='gemini' else [v.removeprefix('Bearer ') for _,v in req.header_items()])
            if provider=='openai':self.assertIs(body['store'],False)
        with self.assertRaises(API.ApiError):API.build_request('gemini','../evil','prompt',4096,'fixture')
        with self.assertRaises(API.ApiError):API.build_request('openai','model','a'*250001,4096,'fixture')
        with self.assertRaises(API.ApiError):API.build_request('openai','model','prompt',9000,'fixture')
        self.assertIsNone(API.NoRedirect().redirect_request(None,None,302,None,None,'https://invalid.test'))

    def test_parse_provider_text_and_usage(self):
        sample='{"status":"READY","action_ids":[],"evidence_ids":[],"deliverable":"example"}'
        openai={'status':'completed','model':'locked-gpt','output':[{'type':'reasoning'},{'type':'message','role':'assistant','content':[{'type':'output_text','text':sample}]}],'usage':{'input_tokens':10,'output_tokens':4,'total_tokens':14}}
        anth={'model':'locked-claude','stop_reason':'end_turn','content':[{'type':'text','text':sample}],'usage':{'input_tokens':12,'output_tokens':8}}
        gem={'modelVersion':'locked-gemini','candidates':[{'finishReason':'STOP','content':{'parts':[{'thought':True,'text':'private reasoning'},{'text':sample}]}}],'usageMetadata':{'promptTokenCount':9,'candidatesTokenCount':6,'totalTokenCount':15}}
        for p,d in [('openai',openai),('anthropic',anth),('gemini',gem)]:
            r=API.extract(p,d);self.assertEqual(r['text'],sample);self.assertTrue(r['actual_model'].startswith('locked-'));self.assertIn('input',r['reported_tokens'])
        for p,d in [('openai',dict(openai,output=[{'type':'function_call'}])),('anthropic',dict(anth,content=[{'type':'tool_use'}])),('gemini',dict(gem,candidates=[{'finishReason':'STOP','content':{'parts':[{'functionCall':{}}]}}]))]:
            with self.assertRaises(API.ApiError):API.extract(p,d)

    def test_missing_credential_no_network(self):
        with patch.dict(os.environ,{},clear=True),patch.object(API.urllib.request,'build_opener') as opener:
            with self.assertRaises(API.ApiError):API.call('openai','model','synthetic',4096,60)
            opener.assert_not_called()

    def test_report_rejects_unmatched_actual_model_or_parameters(self):
        p=SCREEN.load_pilot();plan=SCREEN.make_plan(p,'model','subject-normal');expected=p['cases'][0]['expected']
        candidate={'status':expected['status'],'action_ids':expected['actions'],'evidence_ids':expected['evidence'],'deliverable':'synthetic mock only'}
        def result(row):
            r={k:v for k,v in row.items() if k!='prompt'}
            r.update({'provider':'openai','harness':'stateless-responses-v1','adapter_sha256':'0'*64,'request_config_sha256':'1'*64,'actual_model':'fixed-model','case_provenance':'synthetic','candidate':candidate,'candidate_sha256':SCREEN.digest(candidate)})
            return r
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'fixture.jsonl';a,b=map(result,plan[:2]);f.write_text(json.dumps(a)+'\n'+json.dumps(b)+'\n')
            self.assertEqual(SCREEN.report(p,plan,f)['observed'],2)
            for changed in [dict(b,actual_model='different'),dict(b,request_config_sha256='2'*64),dict(b,provider='gemini')]:
                f.write_text(json.dumps(a)+'\n'+json.dumps(changed)+'\n')
                with self.assertRaises(ValueError):SCREEN.report(p,plan,f)

if __name__=='__main__':unittest.main()
