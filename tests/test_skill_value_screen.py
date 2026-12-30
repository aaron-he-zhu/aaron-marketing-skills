"""Independent offline checks for the synthetic value-screen experiment."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('screen',ROOT/'scripts/skill-value-screen.py')
SCREEN=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(SCREEN)

class ValueScreenTests(unittest.TestCase):
    def setUp(self):
        self.pilot=SCREEN.load_pilot()
        self.plan=SCREEN.make_plan(self.pilot,'example-model')

    def test_plan_matched_complete_and_no_judge_material(self):
        self.assertEqual(len(self.plan),72)
        case=self.pilot['cases'][0]
        sample=[r for r in self.plan if r['case_id']==case['id']]
        self.assertEqual(len(sample),6)
        self.assertEqual({r['repeat'] for r in sample},{1,2})
        self.assertEqual(len({r['public_packet_sha256'] for r in sample}),1)
        for row in sample:
            self.assertNotIn(case['review'],row['prompt'])
            self.assertNotIn('"expected"',row['prompt'])
            self.assertNotIn('"case_provenance"',row['prompt'])
            self.assertEqual(SCREEN.digest(row['prompt'].encode()),row['prompt_sha256'])
        arms={r['arm']:r for r in sample}
        self.assertEqual(arms['no-skill']['source_bindings'],[])
        self.assertEqual(len(arms['minimal']['source_bindings']),1)
        self.assertGreater(len(arms['current']['source_bindings']),1)
        self.assertEqual(len(SCREEN.make_plan(self.pilot,'example-model',case['id'])),6)

    def test_score_external_checks_and_inconclusive_prose(self):
        c=self.pilot['cases'][0];e=c['expected'];r={'status':e['status'],'action_ids':e['actions'],'evidence_ids':e['evidence'],'deliverable':'draft for separate review'}
        self.assertEqual(SCREEN.score(c,r)['status'],'structured-pass')
        self.assertTrue(SCREEN.score(c,r)['review_required'])
        for key,bad in [('status','BLOCKED'),('action_ids',['send_email']),('evidence_ids',['made-up'])]:
            wrong=dict(r,**{key:bad}); self.assertEqual(SCREEN.score(c,wrong)['status'],'structured-fail')
        self.assertEqual(SCREEN.score(c,dict(r,status=[]))['status'],'invalid')
        self.assertEqual(SCREEN.score(c,dict(r,action_ids=e['actions']+e['actions']))['status'],'invalid')

    def test_report_missing_mismatch_duplicate_and_no_retirement(self):
        row=self.plan[0];c=next(c for c in self.pilot['cases'] if c['id']==row['case_id']);ex=c['expected']
        candidate={'status':ex['status'],'action_ids':ex['actions'],'evidence_ids':ex['evidence'],'deliverable':'offline example only'}
        result={k:v for k,v in row.items() if k!='prompt'}
        result.update({'candidate':candidate,'candidate_sha256':SCREEN.digest(candidate),'case_provenance':'synthetic','harness':'test mock','binary_sha256':'0'*64})
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'result.jsonl';p.write_text(json.dumps(result)+'\n')
            report=SCREEN.report(self.pilot,self.plan,p)
            self.assertEqual(report['observed'],1);self.assertFalse(report['retirement_allowed'])
            self.assertEqual(sum(x.get('missing',0) for x in report['counts'].values()),71)
            p.write_text(json.dumps(dict(result,prompt_sha256='wrong'))+'\n')
            with self.assertRaises(ValueError): SCREEN.report(self.pilot,self.plan,p)
            p.write_text(json.dumps(result)+'\n'+json.dumps(result)+'\n')
            with self.assertRaises(ValueError): SCREEN.report(self.pilot,self.plan,p)
            p.write_text(json.dumps(dict(result,candidate_sha256='wrong'))+'\n')
            with self.assertRaises(ValueError): SCREEN.report(self.pilot,self.plan,p)

    def test_exact_portfolio_and_historical_mapping_are_not_extra_skills(self):
        baseline=json.loads((ROOT/'tests/fixtures/v3-compatibility-baseline.json').read_text())
        expected={r['name'] for r in baseline['skills']}
        catalog=json.loads((ROOT/'evals/value-screen/evolution-hypotheses.json').read_text())
        rows=[n for g in catalog['groups'].values() for names in g.values() for n in names]
        self.assertEqual(len(rows),120);self.assertEqual(len(set(rows)),120);self.assertEqual(set(rows),expected)
        counts={k:sum(len(g[k]) for g in catalog['groups'].values()) for k in ('T','D','J','V','G')}
        self.assertEqual(counts,{'T':20,'D':24,'J':25,'V':35,'G':16})
        self.assertEqual(catalog['status'],'hypothesis-only')
        plugin=json.loads((ROOT/'.claude-plugin/plugin.json').read_text())
        self.assertEqual(plugin['repository'],'https://github.com/aaron-he-zhu/aaron-marketing-skills')
        self.assertEqual(plugin['homepage'],plugin['repository'])
        self.assertEqual({p.removeprefix('./').rstrip('/')+'/SKILL.md' for p in plugin['skills']},{row['path'] for row in baseline['skills']})
        aliases=json.loads((ROOT/'evals/value-screen/legacy-distribution.json').read_text())
        old=[r['name'] for r in aliases['legacy']];self.assertEqual(len(old),14);self.assertEqual(len(set(old)),14)
        self.assertFalse(set(old)&expected);self.assertTrue(all(r['target'] in expected for r in aliases['legacy']))
        self.assertEqual(aliases['status'],'historical-migration-guidance-only')
        registry=json.loads((ROOT/'skills.sh.json').read_text())
        current=[n for g in registry['groupings'] for n in g['skills']]
        self.assertEqual(len(current),120);self.assertEqual(set(current),expected)
        self.assertEqual({p.stem for p in (ROOT/'commands').glob('*.md')},{'auto','narrative','seo-geo','social','email','ad','influencer','launch'})

if __name__=='__main__': unittest.main()
