document.addEventListener('DOMContentLoaded', () => {
  // --- Begin existing gantt.js code ---
  const processes = [];

  function addProcessRow(p) {
    const tbody = document.querySelector('#procTable tbody');
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${p.id}</td><td>${p.arrival}</td><td>${p.burst}</td><td>${p.priority !== undefined ? p.priority : ''}</td><td><button class="del">Delete</button></td>`;
    tbody.appendChild(tr);
    tr.querySelector('.del').onclick = () => {
      tbody.removeChild(tr);
      const idx = processes.findIndex(x => x.id === p.id && x.arrival === p.arrival && x.burst === p.burst);
      if (idx >= 0) processes.splice(idx,1);
    };
  }

  document.getElementById('addBtn').onclick = () => {
    const id = document.getElementById('pid').value || `P${processes.length+1}`;
    const arrival = parseInt(document.getElementById('arrival').value || '0', 10);
    const burst = parseInt(document.getElementById('burst').value || '1', 10);
    const priorityRaw = document.getElementById('priority').value;
    const p = { id, arrival, burst };
    if (priorityRaw !== '') p.priority = parseInt(priorityRaw, 10);
    processes.push(p);
    addProcessRow(p);
    document.getElementById('pid').value = '';
    document.getElementById('arrival').value = '0';
    document.getElementById('burst').value = '1';
    document.getElementById('priority').value = '';
  };

  document.getElementById('randomBtn').onclick = () => {
    const sample = [
      {id:'P1', arrival:0, burst:5, priority:2},
      {id:'P2', arrival:1, burst:3, priority:1},
      {id:'P3', arrival:2, burst:8, priority:3},
      {id:'P4', arrival:3, burst:6, priority:2}
    ];
    processes.length = 0;
    document.querySelector('#procTable tbody').innerHTML = '';
    sample.forEach(p => { processes.push(p); addProcessRow(p); });
  };

  document.getElementById('algo').onchange = (e) => {
    const algo = e.target.value;
    const qlabel = document.getElementById('quantumLabel');
    qlabel.style.display = algo === 'rr' ? 'inline-block' : 'none';
  };

  document.getElementById('runBtn').onclick = async () => {
    if (processes.length === 0) { alert('Add processes first'); return; }
    const algorithm = document.getElementById('algo').value;
    const quantum = parseInt(document.getElementById('quantum').value || '2', 10);
    const payload = { algorithm, quantum, processes };
    const res = await fetch('/simulate', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    renderGantt(data.slices);
    renderMetrics(data.metrics);
  };

  function renderMetrics(metrics) {
    const el = document.getElementById('metrics');
    el.innerText = `Avg Waiting: ${metrics.avg_waiting.toFixed(2)}\nAvg Turnaround: ${metrics.avg_turnaround.toFixed(2)}\nTotal Time: ${metrics.total_time}`;
  }

  function colorFromId(id) {
    let h = 0;
    for (let i=0;i<id.length;i++) h = (h*31 + id.charCodeAt(i)) % 360;
    return `hsl(${h},65%,45%)`;
  }

  function renderGantt(slices) {
    const container = document.getElementById('gantt');
    container.innerHTML = '';
    if (!slices || slices.length === 0) { container.innerText = 'No slices'; return; }
    const total = slices[slices.length-1].end || 1;
    const wrapper = document.createElement('div');
    wrapper.style.position = 'relative';
    wrapper.style.height = '80px';
    wrapper.style.width = '100%';
    wrapper.style.background = '#fff';
    container.appendChild(wrapper);

    slices.forEach(s => {
      const left = (s.start / total) * 100;
      const width = ((s.end - s.start) / total) * 100;
      const bar = document.createElement('div');
      bar.className = 'gantt-bar';
      bar.style.left = left + '%';
      bar.style.width = width + '%';
      bar.style.top = '10px';
      bar.style.background = colorFromId(s.pid);
      bar.textContent = `${s.pid} (${s.start}-${s.end})`;
      wrapper.appendChild(bar);
    });

    const timeline = document.createElement('div');
    timeline.style.marginTop = '90px';
    timeline.style.fontSize = '12px';
    timeline.innerText = `Timeline 0 — ${total}`;
    container.appendChild(timeline);
  }
  // --- End existing gantt.js code ---
});
