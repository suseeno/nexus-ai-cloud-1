import { useState } from 'react';
import {
  Activity, ArrowUpRight, Bot, BriefcaseBusiness, Check, ChevronDown,
  Code2, Compass, Film, FolderKanban, Globe2, Menu, MessageSquare,
  Plus, Search, Send, Settings2, Sparkles, WandSparkles, X
} from 'lucide-react';

const agents = [
  { id: 'developer', name: 'Website & App Developer', desc: 'Bangun website, aplikasi, dan bantu debugging kode.', icon: Code2, color: 'violet', prompt: 'Bantu saya merancang dan membangun website atau aplikasi. Mulai dengan kebutuhan, arsitektur, lalu implementasi bertahap.' },
  { id: 'video', name: 'Video & Content Studio', desc: 'Konsep iklan, storyboard, editing plan, dan konten video.', icon: Film, color: 'pink', prompt: 'Bertindaklah sebagai creative director. Buat konsep video profesional lengkap dengan storyboard, shot list, voice-over, dan arahan editing.' },
  { id: 'prompt', name: 'Prompt Engineer', desc: 'Buat prompt AI yang jelas, kuat, dan terstruktur.', icon: WandSparkles, color: 'amber', prompt: 'Bertindaklah sebagai prompt engineer. Optimalkan kebutuhan saya menjadi prompt yang rinci, terukur, dan siap digunakan.' },
  { id: 'business', name: 'Business Manager', desc: 'Strategi usaha, operasional, dan pengembangan bisnis.', icon: BriefcaseBusiness, color: 'green', prompt: 'Bertindaklah sebagai konsultan bisnis. Bantu saya menganalisis usaha, menyusun strategi, dan membuat rencana tindakan.' },
  { id: 'marketing', name: 'Marketing Assistant', desc: 'Strategi pemasaran, sosial media, iklan, dan penjualan.', icon: Compass, color: 'blue', prompt: 'Bertindaklah sebagai ahli marketing digital. Buat strategi pemasaran yang praktis, target audiens, konten, dan KPI.' },
  { id: 'project', name: 'Project Manager', desc: 'Susun tugas, timeline, prioritas, dan progres proyek.', icon: FolderKanban, color: 'cyan', prompt: 'Bertindaklah sebagai project manager. Pecah proyek saya menjadi tahapan, tugas, prioritas, timeline, dan risiko.' },
  { id: 'research', name: 'Research Assistant', desc: 'Riset, analisis informasi, dan rangkuman terstruktur.', icon: Search, color: 'orange', prompt: 'Bertindaklah sebagai research assistant. Bantu saya melakukan riset secara sistematis dan pisahkan fakta, asumsi, dan rekomendasi.' },
];

const starters = ['Buatkan website untuk bisnis saya', 'Buat strategi marketing 30 hari', 'Susun rencana proyek dari nol', 'Buat konsep video iklan 60 detik'];

export default function App() {
  const [active, setActive] = useState('home');
  const [selected, setSelected] = useState(null);
  const [message, setMessage] = useState('');
  const [history, setHistory] = useState([]);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [notice, setNotice] = useState('Dashboard demo siap. Hubungkan API AI pada tahap berikutnya untuk mengaktifkan percakapan.');

  function startAgent(agent) {
    setSelected(agent);
    setActive('workspace');
    setHistory([]);
    setMessage('');
    setSidebarOpen(false);
  }

  function sendMessage(value = message) {
    const clean = value.trim();
    if (!clean) return;
    setHistory(items => [...items, { role: 'user', text: clean }]);
    setMessage('');
    setNotice('Mode demo: pesan tersimpan di tampilan ini. Mesin AI belum dihubungkan.');
    setHistory(items => [...items, { role: 'user', text: clean }, { role: 'assistant', text: 'Saya siap membantu. Saat ini dashboard masih dalam tahap demo antarmuka. Pada tahap berikutnya kita akan menghubungkan OpenAI API agar saya dapat menjawab dan mengerjakan permintaanmu secara langsung.' }]);
  }

  const currentAgent = selected;
  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''}`}>
        <div className="brand"><div className="brand-mark"><Sparkles size={19}/></div><div><b>NEXUS<span> AI</span></b><small>CLOUD WORKSPACE</small></div><button className="mobile-close" onClick={() => setSidebarOpen(false)}><X size={18}/></button></div>
        <button className={`nav-item ${active === 'home' ? 'active' : ''}`} onClick={() => {setActive('home');setSelected(null);setSidebarOpen(false)}}><Activity size={18}/> Overview</button>
        <div className="nav-label">AI WORKSPACE</div>
        {agents.map(agent => <button key={agent.id} className={`nav-item ${selected?.id === agent.id ? 'active' : ''}`} onClick={() => startAgent(agent)}><agent.icon size={18}/>{agent.name}</button>)}
        <div className="sidebar-bottom"><div className="status-card"><span className="status-dot"/><div><b>Workspace status</b><small>Demo environment</small></div></div><button className="nav-item" onClick={() => setNotice('Pengaturan akan diaktifkan setelah autentikasi dan backend disiapkan.')}><Settings2 size={18}/> Settings</button><div className="profile"><div className="avatar">N</div><div><b>Personal Workspace</b><small>Private AI account · setup pending</small></div><ChevronDown size={15}/></div></div>
      </aside>
      {sidebarOpen && <div className="scrim" onClick={() => setSidebarOpen(false)}/>}
      <main className="main">
        <header className="topbar"><button className="mobile-menu" onClick={() => setSidebarOpen(true)}><Menu size={20}/></button><div className="breadcrumb">Workspace <span>/</span> <b>{currentAgent?.name || 'Overview'}</b></div><div className="top-actions"><span className="demo-pill"><i/> DEMO MODE</span><button className="icon-button" aria-label="Notifications"><Activity size={17}/></button><div className="top-avatar">N</div></div></header>
        <div className="content">
          {active === 'home' ? <>
            <section className="hero"><div className="hero-copy"><div className="eyebrow"><Sparkles size={14}/> YOUR PERSONAL AI OPERATING SYSTEM</div><h1>One workspace.<br/><span>Infinite possibilities.</span></h1><p>Tempat kerja AI pribadimu untuk membangun bisnis, mengembangkan ide, mengelola proyek, dan menciptakan sesuatu yang luar biasa.</p><button className="primary-button" onClick={() => startAgent(agents[0])}>Mulai bekerja <ArrowUpRight size={17}/></button></div><div className="orb-wrap"><div className="orb"><div className="orb-core"><Sparkles size={36}/></div><span className="orbit orbit-one"/><span className="orbit orbit-two"/><span className="orbit-dot dot-one"/><span className="orbit-dot dot-two"/><span className="orbit-dot dot-three"/></div><div className="orb-caption"><span/> NEXUS INTELLIGENCE CORE</div></div></section>
            <section className="section-head"><div><div className="eyebrow">INTELLIGENT AGENTS</div><h2>Pilih AI Assistant</h2><p>Setiap agen dirancang untuk membantu pekerjaan tertentu.</p></div><span className="agent-count">07 AGENTS</span></section>
            <div className="agent-grid">{agents.map(agent => <button className="agent-card" key={agent.id} onClick={() => startAgent(agent)}><div className={`agent-icon ${agent.color}`}><agent.icon size={21}/></div><div className="agent-arrow"><ArrowUpRight size={17}/></div><h3>{agent.name}</h3><p>{agent.desc}</p><span className="open-label">OPEN ASSISTANT <ArrowUpRight size={13}/></span></button>)}</div>
            <section className="bottom-grid"><div className="panel"><div className="panel-title"><div><span className="eyebrow">QUICK START</span><h3>Mulai dari sebuah ide</h3></div><Sparkles size={18}/></div><div className="starter-list">{starters.map((s,i)=><button key={s} onClick={()=>{startAgent(agents[i]);setMessage(s)}}><span>0{i+1}</span>{s}<ArrowUpRight size={15}/></button>)}</div></div><div className="panel status-panel"><span className="eyebrow">SYSTEM OVERVIEW</span><h3>Workspace kamu</h3><div className="metric"><span>AI Agents</span><b>07</b></div><div className="metric"><span>AI Engine</span><b className="muted">Not connected</b></div><div className="metric"><span>Authentication</span><b className="muted">Setup pending</b></div><div className="progress-line"><span/></div><small>Fondasi dashboard telah dibuat. Integrasi layanan akan dilakukan berikutnya.</small></div></section>
          </> : <section className="workspace-view"><button className="back-link" onClick={()=>{setActive('home');setSelected(null)}}>← Kembali ke overview</button><div className="workspace-heading"><div className={`agent-icon large ${currentAgent?.color}`}>{currentAgent && <currentAgent.icon size={25}/>}</div><div><div className="eyebrow">NEXUS AI AGENT</div><h1>{currentAgent?.name}</h1><p>{currentAgent?.desc}</p></div></div><div className="chat-panel"><div className="chat-intro"><div className="chat-spark"><Sparkles size={23}/></div><h2>Apa yang ingin kamu kerjakan?</h2><p>Ceritakan tujuanmu. NEXUS akan membantumu menyusun langkah berikutnya.</p></div>{history.length > 0 && <div className="chat-history">{history.map((item,i)=><div className={`chat-bubble ${item.role}`} key={i}><b>{item.role === 'user' ? 'Kamu' : 'NEXUS AI'}</b><p>{item.text}</p></div>)}</div>}<div className="suggestions">{starters.map(s=><button key={s} onClick={()=>setMessage(s)}>{s}</button>)}</div><form className="composer" onSubmit={e=>{e.preventDefault();sendMessage()}}><textarea value={message} onChange={e=>setMessage(e.target.value)} placeholder="Tulis apa yang ingin kamu kerjakan..." rows="2"/><button type="submit" disabled={!message.trim()}><Send size={17}/></button></form><div className="composer-foot"><span><Check size={13}/> Private workspace concept</span><span>AI connection pending</span></div></div><div className="notice"><Bot size={17}/>{notice}</div></section>}
          <footer>© 2026 NEXUS AI CLOUD <span>BUILT FOR YOUR NEXT BIG IDEA</span></footer>
        </div>
      </main>
    </div>
  );
}