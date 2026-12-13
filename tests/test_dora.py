import unittest
from ops.dora import calculate
class Dora(unittest.TestCase):
    def test_empty(self):
        x=calculate({'start':'2026-01-01T00:00:00Z','end':'2026-01-08T00:00:00Z','deployments':[],'incidents':[]})
        self.assertEqual(x['deployments_per_week'],0)
        self.assertIsNone(x['change_failure_rate'])
    def test_formula(self):
        x=calculate({'start':'2026-01-01T00:00:00Z','end':'2026-01-08T00:00:00Z','deployments':[{'env':'prod','commit_at':'2026-01-02T00:00:00Z','deployed_at':'2026-01-02T02:00:00Z','failed':True}],'incidents':[{'simulated':False,'started_at':'2026-01-02T02:00:00Z','recovered_at':'2026-01-02T03:00:00Z'}]})
        self.assertEqual((x['deployments_per_week'],x['median_lead_hours'],x['change_failure_rate'],x['median_recovery_hours']),(1,2,1,1))
