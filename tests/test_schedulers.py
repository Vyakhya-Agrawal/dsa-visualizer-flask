# tests/test_schedulers.py
from schedulers.schedulers import fcfs, round_robin, sjf, srtf, priority_scheduling

def test_fcfs_basic():
    procs = [{'id':'P1','arrival':0,'burst':3}, {'id':'P2','arrival':2,'burst':2}]
    slices, metrics = fcfs(procs)
    assert slices[0]['pid'] == 'P1'
    assert metrics['total_time'] == 5

def test_rr_basic():
    procs = [{'id':'P1','arrival':0,'burst':5}, {'id':'P2','arrival':1,'burst':3}]
    slices, metrics = round_robin(procs, quantum=2)
    assert metrics['total_time'] >= 8

def test_sjf_basic():
    procs = [{'id':'P1','arrival':0,'burst':5}, {'id':'P2','arrival':1,'burst':2}]
    slices, metrics = sjf(procs)
    assert any(s['pid']=='P2' for s in slices)

def test_priority_basic():
    procs = [{'id':'P1','arrival':0,'burst':3, 'priority':1}, {'id':'P2','arrival':0,'burst':3,'priority':5}]
    slices, metrics = priority_scheduling(procs)
    assert slices[0]['pid'] == 'P2'
