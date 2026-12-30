async function loadData() {
      const dateVal = document.getElementById('simDate').value;
      const res = await fetch(`/api/applications?date=${dateVal}`);
      const data = await res.json();
      renderApps(data.applications);
      renderLogs(data.logs);
    }

    async function runReminders() {
      const dateVal = document.getElementById('simDate').value;
      const res = await fetch('/api/run-reminders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ date: dateVal })
      });
      const data = await res.json();
      alert(`${data.sent} e-mail(s) généré(s) et journalisé(s).`);
      renderLogs(data.logs);
    }

    async function generateReport()
    {
        try {
            const res = await fetch('/api/generate-report', {
                method: 'POST'
            });
            const data = await res.json();

            if (!res.ok || !data.success) {
                alert(data.message || "Sorry, but we couldn't find any reminder at the moment");
                return;
            }

            alert(data.message); // "The report file has been created/updated"
        }
        catch (error) {
            console.error(`Failed to generate the report file : ${error.message}`);
            alert(`Failed to generate the report file : ${error.message}`);
        }
    }

    function downloadReport() {
        window.location.href = '/api/download-report';
    }

    function renderApps(apps) {
      const tbody = document.getElementById('appsTable');
      tbody.innerHTML = apps.map(app => {
        const badge = app.milestone
          ? `<span class="badge badge-alert">Rappel : ${app.milestone}</span>`
          : `<span class="badge badge-ok">Hors palier</span>`;
        const consumers = app.consumers.length
          ? app.consumers.map(c => `${c.appName} (${c.productOwner.name})`).join('<br>')
          : '<span class="meta">Aucune dépendance</span>';
        return `
          <tr>
            <td><strong>${app.name}</strong></td>
            <td>${app.productOwner.name}<br><span class="meta">${app.productOwner.email}</span></td>
            <td>${app.endOfLife}</td>
            <td>${app.daysLeft} j</td>
            <td>${badge}</td>
            <td>${consumers}</td>
          </tr>
        `;
      }).join('');
    }

    function renderLogs(logs) {
      const container = document.getElementById('logsContainer');
      if (!logs.length) {
        container.innerHTML = '<p class="meta">Aucun e-mail déclenché pour le moment.</p>';
        return;
      }
      container.innerHTML = logs.map(log => `
        <div class="log-item">
          <div class="meta"><strong>${log.timestamp}</strong> • [${log.mode}] • À : <strong>${log.to}</strong></div>
          <div style="margin-top:4px;"><strong>Sujet :</strong> ${log.subject}</div>
          <pre>${log.body}</pre>
        </div>
      `).join('');
    }

    function renderLogs(logs) {
  const container = document.getElementById('logsContainer');
  if (!logs.length) {
    container.innerHTML = '<p class="meta">Aucun e-mail déclenché pour le moment.</p>';
    return;
  }
  container.innerHTML = logs.map(log => {
    const color = log.color || '#2563eb';
    const borderStyle = color === '#FFFFFF' ? 'border-left: 6px solid #cbd5e1;' : `border-left: 6px solid ${color};`;
    return `
      <div class="log-item" style="${borderStyle}">
        <div class="meta">
          <strong>${log.timestamp}</strong> • [${log.mode}] • <strong>${log.milestone || ''}</strong> • À : <strong>${log.to}</strong>
        </div>
        <div style="margin-top:4px;"><strong>Sujet :</strong> ${log.subject}</div>
        <pre>${log.body}</pre>
      </div>
    `;
  }).join('');
}


    loadData();