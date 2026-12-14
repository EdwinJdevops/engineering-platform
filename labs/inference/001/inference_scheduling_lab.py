"""Decode-only scheduling model. No GPU or model execution."""
from dataclasses import dataclass
from statistics import mean
import unittest

@dataclass(frozen=True)
class Request:
    arrival: int
    tokens: int

def simulate(requests, capacity, continuous):
    if capacity < 1 or any(r.arrival < 0 or r.tokens < 1 for r in requests):
        raise ValueError("invalid workload or capacity")
    pending = sorted(enumerate(requests), key=lambda p: (p[1].arrival,p[0]))
    active = {}; first = {}; finish = {}; t = 0; emitted = 0
    while pending or active:
        if not active and pending and pending[0][1].arrival > t:
            t = pending[0][1].arrival
        if continuous or not active:
            while pending and pending[0][1].arrival <= t and len(active) < capacity:
                i,r = pending.pop(0); active[i] = r.tokens
        for i in list(active):
            first.setdefault(i,t+1); active[i] -= 1; emitted += 1
            if active[i] == 0:
                finish[i] = t+1; del active[i]
        t += 1
    return {"ticks":t,"tokens":emitted,"throughput":emitted/t if t else 0,
            "mean_ttft":mean(first[i]-r.arrival for i,r in enumerate(requests)) if requests else 0,
            "mean_latency":mean(finish[i]-r.arrival for i,r in enumerate(requests)) if requests else 0,
            "finish":finish}

class Tests(unittest.TestCase):
    def test_conservation(self):
        for mode in (False,True):
            self.assertEqual(simulate([Request(0,8),Request(0,1),Request(1,2)],2,mode)["tokens"],11)
    def test_slot_reuse(self):
        r=[Request(0,8),Request(0,1),Request(1,2)]
        self.assertEqual(simulate(r,2,False)["finish"][2],10)
        self.assertEqual(simulate(r,2,True)["finish"][2],3)
    def test_single_slot(self):
        r=[Request(0,3),Request(1,2)]
        self.assertEqual(simulate(r,1,False),simulate(r,1,True))
    def test_equal_lengths(self):
        r=[Request(0,3)]*4
        self.assertEqual(simulate(r,2,False),simulate(r,2,True))
    def test_idle(self):
        self.assertEqual(simulate([Request(5,1)],2,True)["mean_ttft"],1)
    def test_invalid(self):
        with self.assertRaises(ValueError): simulate([Request(0,0)],2,True)

if __name__=="__main__":
    for label,workload in [("mixed",[Request(0,8),Request(0,1),Request(1,2)]),("uniform",[Request(0,3)]*4)]:
        for mode in (False,True):
            print(label,"continuous" if mode else "fixed",simulate(workload,2,mode))
