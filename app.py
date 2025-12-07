# app.py
from flask import Flask, render_template, request, jsonify
from schedulers.schedulers import fcfs, round_robin, sjf, srtf, priority_scheduling

app = Flask(__name__, static_folder='static', template_folder='templates')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/simulate', methods=['POST'])
def simulate():
    data = request.get_json() or {}
    processes = data.get('processes', [])
    algorithm = data.get('algorithm', 'fcfs')
    quantum = int(data.get('quantum', 2))
    # normalize fields
    for p in processes:
        p['arrival'] = int(p.get('arrival', 0))
        p['burst'] = int(p.get('burst', 0))
        if 'priority' in p and p['priority'] != '':
            p['priority'] = int(p['priority'])
    if algorithm == 'fcfs':
        slices, metrics = fcfs(processes)
    elif algorithm == 'rr':
        slices, metrics = round_robin(processes, quantum)
    elif algorithm == 'sjf':
        slices, metrics = sjf(processes)
    elif algorithm == 'srtf':
        slices, metrics = srtf(processes)
    elif algorithm == 'priority':
        slices, metrics = priority_scheduling(processes)
    else:
        slices, metrics = fcfs(processes)
    return jsonify({'slices': slices, 'metrics': metrics})

if __name__ == '__main__':
    app.run(debug=True)
