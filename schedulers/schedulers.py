# schedulers/schedulers.py
from typing import List, Dict, Tuple
import heapq
import copy

Process = Dict[str, int]   # {'id':str, 'arrival':int, 'burst':int, 'priority':int (optional)}

def compute_metrics(processes: List[Process], slices: List[Dict]) -> Dict:
    if not processes:
        return {'avg_waiting': 0.0, 'avg_turnaround': 0.0, 'total_time': 0}
    finish = {}
    first_start = {}
    for s in slices:
        pid = s['pid']
        finish[pid] = s['end']
        if pid not in first_start:
            first_start[pid] = s['start']
    total_wait = 0
    total_turn = 0
    for p in processes:
        pid = p['id']
        arrival = p['arrival']
        burst = p['burst']
        tat = (finish.get(pid, 0)) - arrival
        wt = tat - burst
        total_turn += tat
        total_wait += wt
    n = len(processes)
    return {
        'avg_waiting': total_wait / n,
        'avg_turnaround': total_turn / n,
        'total_time': slices[-1]['end'] if slices else 0
    }

def fcfs(processes: List[Process]) -> Tuple[List[Dict], Dict]:
    procs = sorted(copy.deepcopy(processes), key=lambda p: p['arrival'])
    time = 0
    slices = []
    for p in procs:
        if time < p['arrival']:
            time = p['arrival']
        start = time
        end = time + p['burst']
        slices.append({'pid': p['id'], 'start': start, 'end': end})
        time = end
    return slices, compute_metrics(processes, slices)

def round_robin(processes: List[Process], quantum: int=2) -> Tuple[List[Dict], Dict]:
    procs = sorted(copy.deepcopy(processes), key=lambda p: p['arrival'])
    time = 0
    queue = []
    i = 0
    slices = []
    rem = {p['id']: p['burst'] for p in procs}
    while i < len(procs) or queue:
        while i < len(procs) and procs[i]['arrival'] <= time:
            queue.append(procs[i])
            i += 1
        if not queue:
            time = procs[i]['arrival']
            continue
        cur = queue.pop(0)
        pid = cur['id']
        run = min(quantum, rem[pid])
        start = time
        end = time + run
        slices.append({'pid': pid, 'start': start, 'end': end})
        rem[pid] -= run
        time = end
        while i < len(procs) and procs[i]['arrival'] <= time:
            queue.append(procs[i]); i += 1
        if rem[pid] > 0:
            queue.append(cur)
    return slices, compute_metrics(processes, slices)

def sjf(processes: List[Process]) -> Tuple[List[Dict], Dict]:
    procs = sorted(copy.deepcopy(processes), key=lambda p: p['arrival'])
    time = 0
    slices = []
    i = 0
    heap = []
    while i < len(procs) or heap:
        while i < len(procs) and procs[i]['arrival'] <= time:
            p = procs[i]
            heapq.heappush(heap, (p['burst'], p['arrival'], p))
            i += 1
        if not heap:
            time = procs[i]['arrival']
            continue
        burst, arr, p = heapq.heappop(heap)
        start = time
        end = time + burst
        slices.append({'pid': p['id'], 'start': start, 'end': end})
        time = end
    return slices, compute_metrics(processes, slices)

def srtf(processes: List[Process]) -> Tuple[List[Dict], Dict]:
    procs = sorted(copy.deepcopy(processes), key=lambda p: p['arrival'])
    time = 0
    slices = []
    i = 0
    heap = []
    rem = {}
    for p in procs:
        rem[p['id']] = p['burst']
    current = None
    while i < len(procs) or heap or current:
        if not current and not heap and i < len(procs) and procs[i]['arrival'] > time:
            time = procs[i]['arrival']
        while i < len(procs) and procs[i]['arrival'] <= time:
            p = procs[i]
            heapq.heappush(heap, (rem[p['id']], p['arrival'], p['id'], p))
            i += 1
        if not current and heap:
            r, arr, pid, p = heapq.heappop(heap)
            current = {'pid': pid, 'rem': r, 'proc': p}
        if current:
            next_arrival = procs[i]['arrival'] if i < len(procs) else float('inf')
            run = min(current['rem'], next_arrival - time)
            start = time
            end = time + run
            slices.append({'pid': current['pid'], 'start': start, 'end': end})
            current['rem'] -= run
            time = end
            while i < len(procs) and procs[i]['arrival'] <= time:
                p = procs[i]
                heapq.heappush(heap, (rem[p['id']], p['arrival'], p['id'], p))
                i += 1
            if current['rem'] == 0:
                current = None
            else:
                if heap and heap[0][0] < current['rem']:
                    heapq.heappush(heap, (current['rem'], 0, current['pid'], current['proc']))
                    current = None
        elif heap:
            continue
        else:
            if i < len(procs):
                time = procs[i]['arrival']
            else:
                break
    return slices, compute_metrics(processes, slices)

def priority_scheduling(processes: List[Process]) -> Tuple[List[Dict], Dict]:
    procs = sorted(copy.deepcopy(processes), key=lambda p: p['arrival'])
    time = 0
    slices = []
    i = 0
    heap = []
    while i < len(procs) or heap:
        while i < len(procs) and procs[i]['arrival'] <= time:
            p = procs[i]
            pri = -(p.get('priority', 0))
            heapq.heappush(heap, (pri, p['arrival'], p))
            i += 1
        if not heap:
            time = procs[i]['arrival']
            continue
        pri, arr, p = heapq.heappop(heap)
        start = time
        end = time + p['burst']
        slices.append({'pid': p['id'], 'start': start, 'end': end})
        time = end
    return slices, compute_metrics(processes, slices)
