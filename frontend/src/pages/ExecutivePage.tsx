import { useCallback, useEffect, useState } from 'react';
import { apiFetch } from '../lib/api';
import { BriefcaseBusiness, CheckCircle2, CircleAlert, Plus, RefreshCw, ListTodo } from 'lucide-react';

type Project = {
  id: string; name: string; purpose: string; status: string;
  success_metric: string; next_action: string; risk: string;
  blockers: string[]; backlog: string[]; created_at: string; updated_at: string;
};
type Task = {
  id: string; project_id: string | null; project_name?: string; title: string;
  description: string; status: string; due_date: string;
};

const panel = { background: 'var(--color-bg-secondary)', border: '1px solid var(--color-border)' };
const text = { color: 'var(--color-text)' };
const muted = { color: 'var(--color-text-secondary)' };

export function ExecutivePage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [projectName, setProjectName] = useState('');
  const [taskTitle, setTaskTitle] = useState('');
  const [taskProject, setTaskProject] = useState('');
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const [p, t, s] = await Promise.all([
        apiFetch('/v1/executive/projects'), apiFetch('/v1/executive/tasks'), apiFetch('/v1/executive/summary'),
      ]);
      if (!p.ok || !t.ok || !s.ok) throw new Error('Executive API unavailable. Check that the server is updated and running.');
      const [pd, td, sd] = await Promise.all([p.json(), t.json(), s.json()]);
      setProjects(pd.projects || []); setTasks(td.tasks || []); setSummary(sd);
    } catch (e: any) { setError(e?.message || 'Could not load executive data.'); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);

  const addProject = async () => {
    if (!projectName.trim()) return;
    setBusy(true);
    try {
      const res = await apiFetch('/v1/executive/projects', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: projectName.trim(), status: 'planned' }) });
      if (!res.ok) throw new Error((await res.text()) || 'Project creation failed');
      setProjectName(''); await refresh();
    } catch (e: any) { setError(e?.message || 'Project creation failed'); }
    finally { setBusy(false); }
  };

  const addTask = async () => {
    if (!taskTitle.trim()) return;
    setBusy(true);
    try {
      const res = await apiFetch('/v1/executive/tasks', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: taskTitle.trim(), project_id: taskProject || null }) });
      if (!res.ok) throw new Error((await res.text()) || 'Task creation failed');
      setTaskTitle(''); await refresh();
    } catch (e: any) { setError(e?.message || 'Task creation failed'); }
    finally { setBusy(false); }
  };

  const completeTask = async (task: Task) => {
    try {
      const res = await apiFetch('/v1/executive/tasks/' + encodeURIComponent(task.id), { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status: 'done' }) });
      if (!res.ok) throw new Error('Task update failed');
      await refresh();
    } catch (e: any) { setError(e?.message || 'Task update failed'); }
  };

  const statusColor = (status: string) => status === 'active' || status === 'in_progress' ? 'var(--color-accent)' : status === 'blocked' || status === 'overdue' ? '#e57373' : muted.color;

  return (
    <div className="flex-1 overflow-y-auto px-4 py-8 md:px-6">
      <div className="max-w-6xl mx-auto space-y-6">
        <header className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="flex items-center gap-2"><BriefcaseBusiness size={20} style={{ color: 'var(--color-accent)' }}/><h1 className="text-xl font-semibold" style={text}>Executive Center</h1></div>
            <p className="text-sm mt-1" style={muted}>Projects, next actions, deadlines and decisions — local-first Jarvis control.</p>
          </div>
          <button onClick={() => void refresh()} className="inline-flex items-center gap-2 rounded-lg px-3 py-2 text-sm" style={panel}><RefreshCw size={14}/> Refresh</button>
        </header>

        {error && <div className="rounded-xl p-3 text-sm" role="alert" style={{ background: 'rgba(220,70,70,.1)', color: '#e57373', border: '1px solid rgba(220,70,70,.25)' }}>{error}</div>}

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          {[['Projects', summary?.total_projects ?? projects.length], ['Open tasks', summary?.open_tasks ?? tasks.filter(t=>t.status!=='done').length], ['Overdue', summary?.overdue_tasks ?? 0], ['Pending decisions', summary?.pending_decisions ?? 0]].map(([label,value]) =>
            <div key={String(label)} className="rounded-xl p-4" style={panel}><div className="text-xs" style={muted}>{label}</div><div className="text-2xl font-semibold mt-1" style={text}>{loading ? '—' : value}</div></div>
          )}
        </div>

        <div className="grid lg:grid-cols-2 gap-4">
          <section className="rounded-xl p-4 space-y-3" style={panel}>
            <h2 className="font-semibold flex items-center gap-2" style={text}><BriefcaseBusiness size={16}/> Projects</h2>
            <form className="flex gap-2" onSubmit={e=>{e.preventDefault();void addProject();}}>
              <input value={projectName} onChange={e=>setProjectName(e.target.value)} placeholder="New project name" className="min-w-0 flex-1 rounded-lg px-3 py-2 text-sm outline-none" style={panel}/>
              <button disabled={busy||!projectName.trim()} className="rounded-lg px-3 py-2 text-sm disabled:opacity-50" style={{background:'var(--color-accent)',color:'white'}}><Plus size={16}/></button>
            </form>
            {projects.length===0 && <p className="text-sm" style={muted}>{loading?'Loading projects…':'No projects yet. Add your first project.'}</p>}
            <div className="space-y-2">{projects.map(p=><article key={p.id} className="rounded-lg p-3" style={{border:'1px solid var(--color-border)'}}>
              <div className="flex items-start justify-between gap-2"><h3 className="font-medium text-sm" style={text}>{p.name}</h3><span className="text-xs" style={{color:statusColor(p.status)}}>{p.status}</span></div>
              {p.purpose && <p className="text-xs mt-1" style={muted}>{p.purpose}</p>}
              {p.next_action && <p className="text-xs mt-2"><strong style={text}>Next:</strong> <span style={muted}>{p.next_action}</span></p>}
              {p.blockers?.length>0 && <p className="text-xs mt-1" style={{color:'#e57373'}}>Blocked: {p.blockers.join(', ')}</p>}
            </article>)}</div>
          </section>

          <section className="rounded-xl p-4 space-y-3" style={panel}>
            <h2 className="font-semibold flex items-center gap-2" style={text}><ListTodo size={16}/> Tasks</h2>
            <form className="space-y-2" onSubmit={e=>{e.preventDefault();void addTask();}}>
              <input value={taskTitle} onChange={e=>setTaskTitle(e.target.value)} placeholder="Next action to track" className="w-full rounded-lg px-3 py-2 text-sm outline-none" style={panel}/>
              <div className="flex gap-2">
                <select value={taskProject} onChange={e=>setTaskProject(e.target.value)} className="min-w-0 flex-1 rounded-lg px-3 py-2 text-sm" style={panel}><option value="">No project</option>{projects.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select>
                <button disabled={busy||!taskTitle.trim()} className="rounded-lg px-3 py-2 text-sm disabled:opacity-50" style={{background:'var(--color-accent)',color:'white'}}><Plus size={16}/></button>
              </div>
            </form>
            {tasks.length===0 && <p className="text-sm" style={muted}>{loading?'Loading tasks…':'No tasks yet. Add a concrete next action.'}</p>}
            <div className="space-y-2">{tasks.map(t=><article key={t.id} className="rounded-lg p-3 flex items-start gap-3" style={{border:'1px solid var(--color-border)'}}>
              <button disabled={t.status==='done'} title="Mark complete" onClick={()=>void completeTask(t)} className="mt-0.5 disabled:opacity-50"><CheckCircle2 size={17} style={{color:t.status==='done'?'#16a34a':muted.color}}/></button>
              <div className="min-w-0 flex-1"><p className="text-sm" style={{...text,textDecoration:t.status==='done'?'line-through':'none'}}>{t.title}</p><p className="text-xs mt-1" style={muted}>{t.project_name || projects.find(p=>p.id===t.project_id)?.name || 'Unassigned'} · {t.status}{t.due_date ? ' · due '+t.due_date : ''}</p></div>
            </article>)}</div>
          </section>
        </div>

        <div className="text-xs flex items-start gap-2" style={muted}><CircleAlert size={14} className="mt-0.5 shrink-0"/> This is a local project/task tracker. It does not yet run agents, notifications, automatic briefings or cross-project AI workflows.</div>
      </div>
    </div>
  );
}
