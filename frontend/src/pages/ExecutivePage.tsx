import { useCallback, useEffect, useState } from 'react';
import { apiFetch } from '../lib/api';
import { BriefcaseBusiness, CheckCircle2, CircleAlert, Plus, RefreshCw, ListTodo } from 'lucide-react';

type Project = {
  id: string; name: string; purpose: string; status: string;
  success_metric: string; next_action: string; risk: string;
  blockers: string[]; backlog: string[]; created_at: string; updated_at: string;
};
type Decision = { id: string; project_id: string | null; title: string; rationale: string; status: string; created_at: string; updated_at: string };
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
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [decisionTitle, setDecisionTitle] = useState('');
  const [decisionProject, setDecisionProject] = useState('');
  const [decisionRationale, setDecisionRationale] = useState('');
  const [summary, setSummary] = useState<any>(null);
  const [review, setReview] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [projectName, setProjectName] = useState('');
  const [taskTitle, setTaskTitle] = useState('');
  const [taskProject, setTaskProject] = useState('');
  const [taskDueDate, setTaskDueDate] = useState('');
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const [p, t, s, d, rv] = await Promise.all([
        apiFetch('/v1/executive/projects'), apiFetch('/v1/executive/tasks'), apiFetch('/v1/executive/summary'), apiFetch('/v1/executive/decisions'), apiFetch('/v1/executive/review'),
      ]);
      if (!p.ok || !t.ok || !s.ok || !d.ok || !rv.ok) throw new Error('Executive API unavailable. Check that the server is updated and running.');
      const [pd, td, sd, dd, rd] = await Promise.all([p.json(), t.json(), s.json(), d.json(), rv.json()]);
      setProjects(pd.projects || []); setTasks(td.tasks || []); setSummary(sd); setDecisions(dd.decisions || []); setReview(rd);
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
      const res = await apiFetch('/v1/executive/tasks', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: taskTitle.trim(), project_id: taskProject || null, due_date: taskDueDate }) });
      if (!res.ok) throw new Error((await res.text()) || 'Task creation failed');
      setTaskTitle(''); setTaskDueDate(''); await refresh();
    } catch (e: any) { setError(e?.message || 'Task creation failed'); }
    finally { setBusy(false); }
  };

  const updateProjectStatus = async (project: Project, status: string) => {
    try { const res = await apiFetch('/v1/executive/projects/' + encodeURIComponent(project.id), { method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status }) });
      if (!res.ok) throw new Error('Project update failed'); await refresh();
    } catch (e: any) { setError(e?.message || 'Project update failed'); }
  };

  const addDecision = async () => {
    if (!decisionTitle.trim()) return; setBusy(true);
    try { const res = await apiFetch('/v1/executive/decisions', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: decisionTitle.trim(), project_id: decisionProject || null, rationale: decisionRationale.trim(), status: 'proposed' }) });
      if (!res.ok) throw new Error('Decision creation failed'); setDecisionTitle(''); setDecisionRationale(''); await refresh();
    } catch (e: any) { setError(e?.message || 'Decision creation failed'); } finally { setBusy(false); }
  };

  const updateDecisionStatus = async (decision: Decision, status: string) => {
    try {
      const res = await apiFetch('/v1/executive/decisions/' + encodeURIComponent(decision.id), {
        method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status }),
      });
      if (!res.ok) throw new Error('Decision update failed');
      await refresh();
    } catch (e: any) { setError(e?.message || 'Decision update failed'); }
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


        <section className="rounded-xl p-4 space-y-3" style={panel}>
          <h2 className="font-semibold flex items-center gap-2" style={text}><CircleAlert size={16}/> Daily review · {review?.date || 'today'}</h2>
          <p className="text-sm" style={muted}>A data-based review, not an AI-generated or autonomous plan.</p>
          <div className="grid md:grid-cols-3 gap-3">
            <div><h3 className="text-xs font-semibold mb-2" style={{color:'#e57373'}}>Overdue ({review?.overdue?.length || 0})</h3>{(review?.overdue || []).map((t:any)=><p key={t.id} className="text-sm mb-1" style={text}>{t.title}<span className="text-xs block" style={muted}>{t.project_name || 'Unassigned'} · {t.due_date}</span></p>)}{!review?.overdue?.length && <p className="text-xs" style={muted}>No overdue tasks.</p>}</div>
            <div><h3 className="text-xs font-semibold mb-2" style={text}>Today's deadlines ({review?.due_today?.length || 0})</h3>{(review?.due_today || []).map((t:any)=><p key={t.id} className="text-sm mb-1" style={text}>{t.title}<span className="text-xs block" style={muted}>{t.project_name || 'Unassigned'}</span></p>)}{!review?.due_today?.length && <p className="text-xs" style={muted}>No tasks due today.</p>}</div>
            <div><h3 className="text-xs font-semibold mb-2" style={text}>Suggested focus</h3>{(review?.suggested_focus || []).map((t:any)=><p key={t.id} className="text-sm mb-1" style={text}>{t.title}<span className="text-xs block" style={muted}>{t.project_name || 'Unassigned'} · {t.due_date || 'No deadline'}</span></p>)}{!review?.suggested_focus?.length && <p className="text-xs" style={muted}>Create a concrete next action.</p>}</div>
          </div>
          {(review?.blocked_projects || []).length>0 && <div><h3 className="text-xs font-semibold mb-2" style={{color:'#e57373'}}>Blocked projects</h3>{review.blocked_projects.map((p:any)=><p key={p.id} className="text-sm" style={text}>{p.name}: {p.blockers.join(', ') || p.risk || 'Blocker not described'}</p>)}</div>}
        </section>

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
              <div className="flex items-start justify-between gap-2"><h3 className="font-medium text-sm" style={text}>{p.name}</h3><select aria-label={p.name + ' status'} value={p.status} onChange={e=>void updateProjectStatus(p,e.target.value)} className="text-xs rounded-md px-2 py-1" style={{...panel,color:statusColor(p.status)}}>{['idea','planned','active','blocked','shipped','paused'].map(s=><option key={s} value={s}>{s}</option>)}</select></div>
              {p.purpose && <p className="text-xs mt-1" style={muted}>{p.purpose}</p>}
              {p.next_action && <p className="text-xs mt-2"><strong style={text}>Next:</strong> <span style={muted}>{p.next_action}</span></p>}
              {p.blockers?.length>0 && <p className="text-xs mt-1" style={{color:'#e57373'}}>Blocked: {p.blockers.join(', ')}</p>}
            </article>)}</div>
          </section>

          <section className="rounded-xl p-4 space-y-3" style={panel}>
            <h2 className="font-semibold flex items-center gap-2" style={text}><ListTodo size={16}/> Tasks</h2>
            <form className="space-y-2" onSubmit={e=>{e.preventDefault();void addTask();}}>
              <input value={taskTitle} onChange={e=>setTaskTitle(e.target.value)} placeholder="Next action to track" className="w-full rounded-lg px-3 py-2 text-sm outline-none" style={panel}/>
              <div className="flex flex-wrap gap-2">
                <select value={taskProject} onChange={e=>setTaskProject(e.target.value)} className="min-w-0 flex-1 rounded-lg px-3 py-2 text-sm" style={panel}><option value="">No project</option>{projects.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select>
                <input type="date" aria-label="Task due date" value={taskDueDate} onChange={e=>setTaskDueDate(e.target.value)} className="rounded-lg px-3 py-2 text-sm" style={panel}/>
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


        <section className="rounded-xl p-4 space-y-3" style={panel}>
          <h2 className="font-semibold flex items-center gap-2" style={text}><CircleAlert size={16}/> Decision log</h2>
          <form className="grid md:grid-cols-2 gap-2" onSubmit={e=>{e.preventDefault();void addDecision();}}>
            <input value={decisionTitle} onChange={e=>setDecisionTitle(e.target.value)} placeholder="Decision or question" className="rounded-lg px-3 py-2 text-sm outline-none" style={panel}/>
            <select value={decisionProject} onChange={e=>setDecisionProject(e.target.value)} className="rounded-lg px-3 py-2 text-sm" style={panel}><option value="">No project</option>{projects.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</select>
            <input value={decisionRationale} onChange={e=>setDecisionRationale(e.target.value)} placeholder="Rationale / context (optional)" className="rounded-lg px-3 py-2 text-sm outline-none md:col-span-1" style={panel}/>
            <button disabled={busy||!decisionTitle.trim()} className="rounded-lg px-3 py-2 text-sm disabled:opacity-50" style={{background:'var(--color-accent)',color:'white'}}>Add decision</button>
          </form>
          {decisions.length===0 && <p className="text-sm" style={muted}>{loading?'Loading decisions…':'No decisions recorded yet.'}</p>}
          <div className="space-y-2">{decisions.map(d=><article key={d.id} className="rounded-lg p-3" style={{border:'1px solid var(--color-border)'}}><div className="flex justify-between gap-2"><p className="text-sm font-medium" style={text}>{d.title}</p><select aria-label={d.title + ' decision status'} value={d.status} onChange={e=>void updateDecisionStatus(d,e.target.value)} className="text-xs rounded-md px-2 py-1" style={{...panel,color:statusColor(d.status)}}>{['proposed','accepted','rejected','revisit'].map(s=><option key={s} value={s}>{s}</option>)}</select></div>{d.rationale && <p className="text-xs mt-1" style={muted}>{d.rationale}</p>}<p className="text-xs mt-1" style={muted}>{projects.find(p=>p.id===d.project_id)?.name || 'Unassigned'}</p></article>)}</div>
        </section>

        <div className="text-xs flex items-start gap-2" style={muted}><CircleAlert size={14} className="mt-0.5 shrink-0"/> This is a local project/task tracker. It does not yet run agents, notifications, automatic briefings or cross-project AI workflows.</div>
      </div>
    </div>
  );
}
