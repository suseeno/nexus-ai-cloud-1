import React, { useState } from 'react';

const agents = [
  { id:'developer', icon:'⌘', name:'Website & App Developer', desc:'Membangun website, aplikasi, dan membantu memperbaiki kode.' },
  { id:'video', icon:'▶', name:'Video & Content Studio', desc:'Menyusun konsep iklan, storyboard, naskah, dan panduan editing.' },
  { id:'prompt', icon:'✧', name:'Prompt Engineer', desc:'Membuat prompt AI yang jelas, terarah, dan siap digunakan.' },
  { id:'business', icon:'▣', name:'Business Manager', desc:'Menyusun strategi usaha, operasional, dan pengembangan bisnis.' },
  { id:'marketing', icon:'◎', name:'Marketing Assistant', desc:'Membuat strategi pemasaran, konten, dan rencana penjualan.' },
  { id:'project', icon:'▤', name:'Project Manager', desc:'Membagi pekerjaan menjadi tugas, prioritas, dan timeline.' },
  { id:'research', icon:'⌕', name:'Research Assistant', desc:'Membantu riset, analisis, dan rangkuman informasi.' }
];

function App() {
  const [agent, setAgent] = useState(null);
  const [prompt, setPrompt] = useState('');
  const [sent, setSent] = useState(false);

  return (
    <div style={{minHeight:'100vh',background:'#090d18',color:'#f2f4ff',fontFamily:'Arial,sans-serif',padding:'24px',boxSizing:'border-box'}}>
      <header style={{maxWidth:1100,margin:'0 auto',display:'flex',alignItems:'center',justifyContent:'space-between',gap:12,borderBottom:'1px solid #283149',paddingBottom:18}}>
        <div><div style={{fontSize:22,fontWeight:800,letterSpacing:2}}>✦ NEXUS <span style={{color:'#a99aff'}}>AI</span></div><div style={{fontSize:10,color:'#93a0ba',letterSpacing:3,marginTop:5}}>CLOUD WORKSPACE</div></div>
        <span style={{fontSize:10,color:'#79ddb1',border:'1px solid #315d4b',borderRadius:20,padding:'8px 12px'}}>DASHBOARD ONLINE</span>
      </header>
      <main style={{maxWidth:1100,margin:'42px auto'}}>
        {!agent ? <>
          <section style={{padding:'34px 28px',border:'1px solid #303858',borderRadius:18,background:'linear-gradient(120deg,#171d38,#12192b)'}}>
            <div style={{fontSize:10,color:'#aa9aff',letterSpacing:2,fontWeight:700}}>YOUR PERSONAL AI WORKSPACE</div>
            <h1 style={{fontSize:'clamp(30px,6vw,52px)',lineHeight:1.1,margin:'18px 0 12px'}}>One workspace.<br/><span style={{color:'#a99aff'}}>Infinite possibilities.</span></h1>
            <p style={{maxWidth:620,color:'#aeb9ce',lineHeight:1.8,fontSize:14}}>Selamat datang di NEXUS AI Cloud. Pilih asisten untuk memulai ruang kerja kamu.</p>
          </section>
          <div style={{display:'flex',justifyContent:'space-between',alignItems:'end',margin:'34px 0 16px',gap:10}}><div><div style={{fontSize:10,color:'#a99aff',letterSpacing:2}}>AI WORKSPACE</div><h2 style={{fontSize:23,margin:'8px 0 0'}}>Pilih AI Assistant</h2></div><span style={{fontSize:10,color:'#9aa7c0'}}>7 AGENTS</span></div>
          <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,220px),1fr))',gap:14}}>
            {agents.map(a=><button key={a.id} onClick={()=>{setAgent(a);setSent(false);setPrompt('')}} style={{textAlign:'left',padding:20,minHeight:155,border:'1px solid #303b56',borderRadius:14,background:'#121a2a',color:'#f2f4ff',cursor:'pointer'}}>
              <div style={{fontSize:25,color:'#b5a6ff',marginBottom:14}}>{a.icon}</div><div style={{fontSize:15,fontWeight:700,marginBottom:8}}>{a.name}</div><div style={{fontSize:12,color:'#a7b3c9',lineHeight:1.6}}>{a.desc}</div><div style={{fontSize:10,color:'#a99aff',letterSpacing:1,marginTop:16}}>BUKA ASISTEN →</div>
            </button>)}
          </div>
        </> : <section style={{maxWidth:780,margin:'0 auto',border:'1px solid #303b56',borderRadius:16,background:'#121a2a',padding:24}}>
          <button onClick={()=>setAgent(null)} style={{background:'transparent',border:0,color:'#b5a6ff',padding:0,fontSize:13,cursor:'pointer'}}>← Kembali ke semua agent</button>
          <div style={{fontSize:30,color:'#b5a6ff',marginTop:28}}>{agent.icon}</div><h1 style={{fontSize:27,margin:'10px 0'}}>{agent.name}</h1><p style={{color:'#a7b3c9',lineHeight:1.7}}>{agent.desc}</p>
          <div style={{marginTop:28,padding:20,background:'#0b1220',border:'1px solid #303b56',borderRadius:12}}>
            <h2 style={{fontSize:18,marginTop:0}}>Apa yang ingin kamu kerjakan?</h2>
            <p style={{fontSize:12,color:'#9eabc2'}}>Tulis instruksi untuk asisten ini.</p>
            <textarea value={prompt} onChange={e=>{setPrompt(e.target.value);setSent(false)}} placeholder="Contoh: Buatkan website untuk bisnis saya..." rows={4} style={{width:'100%',boxSizing:'border-box',resize:'vertical',border:'1px solid #3a4764',borderRadius:9,padding:12,background:'#111b2c',color:'#fff',fontSize:14}}/>
            <button onClick={()=>setSent(true)} disabled={!prompt.trim()} style={{marginTop:12,padding:'11px 18px',border:0,borderRadius:8,background:'#7966e8',color:'#fff',fontWeight:700,cursor:'pointer',opacity:prompt.trim()?1:.5}}>Kirim instruksi</button>
            {sent && <p style={{color:'#f1ce8b',fontSize:12,lineHeight:1.7,marginTop:16}}>Tampilan agent sudah aktif. Mesin AI belum dihubungkan, jadi instruksi belum diproses. Tahap berikutnya adalah mengaktifkan backend dan koneksi AI.</p>}
          </div>
        </section>}
      </main>
      <footer style={{maxWidth:1100,margin:'48px auto 0',paddingTop:18,borderTop:'1px solid #283149',fontSize:10,color:'#71809a',letterSpacing:1}}>© 2026 NEXUS AI CLOUD · PERSONAL WORKSPACE</footer>
    </div>
  );
}

class AppErrorBoundary extends React.Component {
  constructor(props){super(props);this.state={failed:false};}
  static getDerivedStateFromError(){return {failed:true};}
  componentDidCatch(error){console.error('NEXUS render error:',error);}
  render(){
    if(this.state.failed)return <div style={{minHeight:'100vh',background:'#090d18',color:'#fff',padding:32,fontFamily:'Arial'}}><h1>NEXUS AI CLOUD</h1><p>Aplikasi mengalami kesalahan saat menampilkan dashboard. Muat ulang halaman atau hubungi dukungan.</p></div>;
    return this.props.children;
  }
}

export default function SafeApp(){return <AppErrorBoundary><App/></AppErrorBoundary>;}
