import unittest

import path_trace


class PathTraceTests(unittest.TestCase):
    def setUp(self):
        self.trace = {'state':'verified','events':[
            {'id':'RUN1:1','file':'Engine.java','line':4,'kind':'call'},
            {'id':'RUN1:2','file':'Engine.java','line':5,'kind':'call'},
            {'id':'RUN1:3','file':'Engine.java','line':6,'kind':'return'},
        ]}
        self.evidence=[{'id':'FULL:Engine.java','file':'Engine.java'}]
        self.checks=[{'step':'work','refs':[['FULL:Engine.java',4]]},
                     {'step':'outcome','refs':[['FULL:Engine.java',6]]}]

    def test_requires_ordered_matching_source_roles(self):
        self.assertTrue(path_trace.proves_order(
            self.trace,['RUN1:1','RUN1:3'],self.checks,self.evidence,'performance'))
        for refs in (['RUN1:3','RUN1:1'],['RUN2:1','RUN1:3'],['RUN1:1','RUN1:2'],['RUN1:1','RUN1:1']):
            self.assertFalse(path_trace.proves_order(
                self.trace,refs,self.checks,self.evidence,'performance'))

    def test_unverified_trace_can_never_prove_order(self):
        self.assertFalse(path_trace.proves_order(
            {'state':'unverified'},['RUN1:1','RUN1:3'],self.checks,self.evidence,'performance'))

    def test_path_shorthand_preserves_run_and_order(self):
        checks=[{'refs':[['RUN1',2],['FULL:Engine.java',4]]},{'refs':[['RUN1',3]]}]
        self.assertEqual(['RUN1:2','RUN1:3'],path_trace.path_identifiers(None,checks,'RUN1'))
        self.assertEqual([],path_trace.path_identifiers(None,checks,'RUN2'))

    def test_replay_checks_use_of_the_same_executed_local_value(self):
        call={'file':'Lookup.java','method':'read','line':5,'kind':'call',
              'source':'String generated = calculate(query);'}
        build={'file':'Lookup.java','method':'read','line':9,'kind':'return',
               'source':'return publish(generated);'}
        reused={'file':'Lookup.java','method':'read','line':8,'kind':'return',
                'source':'return publish(stored);'}
        trace={'state':'verified','events':[call,reused],
               'first_step':{'state':'verified','events':[call,build]}}
        self.assertEqual((call,build,reused,'generated'),path_trace.replay_unused_result(trace))
        trace['events']=[call,dict(reused,source='return publish(generated);')]
        self.assertIsNone(path_trace.replay_unused_result(trace))
        trace['events']=[call,reused]
        trace['first_step']['state']='unverified'
        self.assertIsNone(path_trace.replay_unused_result(trace))
