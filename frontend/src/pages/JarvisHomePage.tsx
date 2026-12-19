import { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router';
import { Activity, ArrowRight, BriefcaseBusiness, CheckCircle2, CircleAlert, Cpu, ListTodo, RefreshCw, Sparkles } from 'lucide-react';
import { apiFetch } from '../lib/api';

type Task = { id: string; title: string; due_date: string; project_name?: string; status: string };
type Project = { id: string; name: string; status: string; next_action: string };
type Review = { overdue: Task[]; due_today: Task[]; blocked_projects: Project[]; suggested_focus: Task[]; pending_decisions: Array<{id:string;title:string}> };
type Summary = { total_projects: number; open_tasks: number; overdue_tasks: number; pending_decisions: number; project_status: Record<string,number> };

const panel = { background: 'var(--color-bg-secondary)', border: '1px solid var(--color-border)' };
const muted = { color: 'var(--color-text-secondary)' };
const title = { color: 'var(--color-text)' };

export function JarvisHomePage() {
  const navigate = useNavigate();
  const [review, setReview] = useState<Review | null>(null);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const refresh = useCallback(async () => {
    setLoading(true); setError('');
    try {
      const [r, s, p] = await Promise.all([
        apiFetch('/v1/executive/review'), apiFetch('/v1/executive/summary'), apiFetch('/v1/executive/projects'),
      ]);
      if (!r.ok || !s.ok || !p.ok) throw new Error('Jarvis executive API unavailable. Update and start the OpenJarvis server.');
      const [rd, sd, pd] = await Promise.all([r.json(), s.json(), p.json()]);
      setReview(rd); setSummary(sd); setProjects(pd.projects || []);
    } catch (e: any) { setError(e?.message || 'Unable to load Jarvis overview.'); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);

  const completeTask = async (task: Task) => {
    try {
      const response = await apiFetch('/v1/executive/tasks/' + encodeURIComponent(task.id), {
        method: 'PATCH', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ status: 'done' }),
      });
      if (!response.ok) throw new Error('Could not complete task.');
      await refresh();
    } catch (e: any) { setError(e?.message || 'Task update failed.'); }
  };

  const metric = (label: string, value: number | undefined, icon: React.ReactNode, accent?: string) => (
    <div className="rounded-xl p-4" style={panel}>
      <div className="flex items-center justify-between mb-3"><span className="text-xs" style={muted}>{label}</span><span style={{color:accent || 'var(--color-accent)'}}>{icon}</span></div>
      <div className="text-2xl font-semibold tabular-nums" style={title}>{value ?? '—'}</div>
    </div>
  );

  return <div className="flex-1 overflow-y-auto px-4 py-6 md:px-6">
    <div className="max-w-6xl mx-auto space-y-6">
      <header className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2"><Sparkles size={21} style={{color:'var(--color-accent)'}}/><h1 className="text-2xl font-semibold" style={title}>Jarvis</h1></div>
          <p className="text-sm mt-1" style={muted}>Seu centro de comando pessoal • dados executivos locais</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => void refresh()} className="rounded-lg px-3 py-2 text-sm inline-flex items-center gap-2" style={panel}><RefreshCw size={14}/> Atualizar</button>
          <button onClick={() => navigate('/')} className="rounded-lg px-3 py-2 text-sm inline-flex items-center gap-2" style={{background:'var(--color-accent)',color:'white'}}><Cpu size={14}/> Conversar com IA</button>
        </div>
      </header>

      {error && <div role="alert" className="rounded-xl p-3 text-sm" style={{color:'#e57373',background:'rgba(220,70,70,.1)',border:'1px solid rgba(220,70,70,.25)'}}>{error}</div>}
      {loading && <p className="text-sm" style={muted}>Carregando dados do Jarvis…</p>}

      <section className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        {metric('Projetos',summary?.total_projects,<BriefcaseBusiness size={17}/>)}
        {metric('Tarefas abertas',summary?.open_tasks,<ListTodo size={17}/>)}
        {metric('Atrasadas',summary?.overdue_tasks,<CircleAlert size={17}/>,summary?.overdue_tasks ? '#e57373' : undefined)}
        {metric('Decisões pendentes',summary?.pending_decisions,<Activity size={17}/>)}
      </section>

      <section className="grid lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 rounded-xl p-4 space-y-4" style={panel}>
          <div className="flex items-center justify-between"><h2 className="font-semibold" style={title}>Foco recomendado para hoje</h2><span className="text-xs" style={muted}>Baseado nas tarefas registradas</span></div>
          {(review?.suggested_focus || []).length ? review!.suggested_focus.slice(0,3).map(task => <div key={task.id} className="flex items-center gap-3 rounded-lg p-3" style={{background:'var(--color-bg)'}}>
            <button aria-label={'Concluir '+task.title} onClick={() => void completeTask(task)} className="shrink-0" style={{color:'var(--color-accent)'}}><CheckCircle2 size={19}/></button>
            <div className="min-w-0 flex-1"><div className="text-sm font-medium truncate" style={title}>{task.title}</div><div className="text-xs mt-1" style={muted}>{task.project_name || 'Tarefa geral'}{task.due_date ? ' • prazo '+task.due_date : ''}</div></div>
          </div>) : <p className="text-sm" style={muted}>Nenhuma tarefa aberta registrada. Adicione tarefas no Executive Center para o Jarvis recomendar prioridades.</p>}
          <button onClick={() => navigate('/executive')} className="text-sm inline-flex items-center gap-2" style={{color:'var(--color-accent)'}}>Gerenciar projetos e tarefas <ArrowRight size={14}/></button>
        </div>
        <div className="rounded-xl p-4 space-y-3" style={panel}>
          <h2 className="font-semibold" style={title}>Alertas</h2>
          <div className="text-sm flex justify-between gap-2"><span style={muted}>Tarefas vencidas</span><strong style={{color:review?.overdue?.length ? '#e57373' : 'var(--color-text)'}}>{review?.overdue?.length ?? '—'}</strong></div>
          <div className="text-sm flex justify-between gap-2"><span style={muted}>Projetos bloqueados</span><strong style={{color:title.color}}>{review?.blocked_projects?.length ?? '—'}</strong></div>
          <div className="text-sm flex justify-between gap-2"><span style={muted}>Decisões para avaliar</span><strong style={{color:title.color}}>{review?.pending_decisions?.length ?? '—'}</strong></div>
          <button onClick={() => navigate('/executive')} className="mt-2 text-sm inline-flex items-center gap-2" style={{color:'var(--color-accent)'}}>Abrir revisão executiva <ArrowRight size={14}/></button>
        </div>
      </section>

      <section className="rounded-xl p-4 space-y-3" style={panel}>
        <div className="flex items-center justify-between"><h2 className="font-semibold" style={title}>Portfólio de projetos</h2><button onClick={() => navigate('/executive')} className="text-xs" style={{color:'var(--color-accent)'}}>Ver todos</button></div>
        {projects.length ? <div className="grid md:grid-cols-2 gap-3">{projects.slice(0,6).map(project => <div key={project.id} className="rounded-lg p-3" style={{background:'var(--color-bg)'}}><div className="flex justify-between gap-2"><span className="text-sm font-medium" style={title}>{project.name}</span><span className="text-xs capitalize" style={muted}>{project.status}</span></div>{project.next_action && <p className="text-xs mt-2" style={muted}>Próxima ação: {project.next_action}</p>}</div>)}</div> : <p className="text-sm" style={muted}>Nenhum projeto cadastrado ainda.</p>}
      </section>
      <p className="text-xs" style={muted}>O painel mostra dados persistidos no servidor. As recomendações são regras determinísticas, não decisões autônomas da IA.</p>
    </div>
  </div>;
}
