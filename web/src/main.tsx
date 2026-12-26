import React, {useState,useEffect,useRef} from 'react'
import {createRoot} from 'react-dom/client'
import cytoscape from 'cytoscape'
import {BarChart,Bar,XAxis,YAxis,Tooltip,ResponsiveContainer} from 'recharts'
import './style.css'

type Edge={id:string,s:string,o:string,r:string,quote:string,pages:number[],path?:string[]}
type Overview={demo:boolean,stats:Record<string,number>,edges:Edge[],metrics:Record<string,Record<string,number>>}
type Answer={answer:string,evidence:Edge[],bfs_ms:number,trace:{node:string,hop:number}[]}

function Viewer({edges}:{edges:Edge[]}){
  const ref=useRef<HTMLDivElement>(null)
  useEffect(()=>{
    const labels=[...new Set(edges.flatMap(x=>[x.s,x.o]))]
    const cy=cytoscape({
      container:ref.current!,
      elements:[
        ...labels.map(x=>({data:{id:'n'+x,label:x}})),
        ...edges.map(x=>({data:{id:x.id,source:'n'+x.s,target:'n'+x.o,label:x.r}}))
      ],
      style:[
        {selector:'node',style:{label:'data(label)','background-color':'#09766e','font-size':12,'text-wrap':'wrap','text-max-width':'130px'}},
        {selector:'edge',style:{label:'data(label)','target-arrow-shape':'triangle','curve-style':'bezier','font-size':9,'text-background-color':'white','text-background-opacity':1}}
      ],
      layout:{name:'cose',animate:false,padding:50}
    })
    return ()=>{cy.destroy()}
  },[edges])
  return <div ref={ref} style={{height:380}}/>
}

function App(){
  const [data,setData]=useState<Overview>()
  const [answer,setAnswer]=useState<Answer>()
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  useEffect(()=>{fetch('/api/overview').then(r=>r.json()).then(setData).catch(e=>setError(String(e)))},[])
  async function submit(e:React.FormEvent<HTMLFormElement>){
    e.preventDefault()
    const f=new FormData(e.currentTarget)
    const seeds=String(f.get('seeds')).trim()
    setBusy(true)
    setError('')
    try{
      const r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({question:f.get('question'),seeds:seeds?seeds.split('|'):null,generate:f.has('generate')})})
      if(!r.ok)throw Error(await r.text())
      setAnswer(await r.json())
    }catch(e){setError(String(e))}finally{setBusy(false)}
  }
  if(!data)return <p>{error||'Đang tải…'}</p>
  const bars=Object.entries(data.metrics).flatMap(([group,values])=>Object.entries(values)
    .filter(([k])=>['f1','accuracy','evidence_recall'].includes(k)).map(([k,v])=>({name:group+' '+k,value:v})))
  return <main><small>PUREGRAPHQA / {data.demo?'MINH HỌA':'AURADB'}</small>
    <h1>Tra cứu giáo trình</h1>
    <p>{Object.entries(data.stats).map(([k,v])=>k+' '+Number(v.toFixed(3))).join('   ·   ')}</p>
    <form onSubmit={submit}>
      <input required name="question" placeholder="Nhập câu hỏi" defaultValue="Cơ sở lý luận gồm những gì?"/>
      <input name="seeds" placeholder="Node đầu, cách nhau bằng |" defaultValue={data.demo?'TTHCM':''}/>
      {!data.demo&&<label><input type="checkbox" name="generate" defaultChecked/> Sinh đáp án</label>}
      <button disabled={busy}>{busy?'Đang xử lý…':'Tra cứu'}</button>
    </form>
    <p>{error}</p><section><h2>{answer?'Đồ thị bằng chứng':'Tối đa 50 cạnh đầu tiên'}</h2>
    <Viewer edges={answer?.evidence??data.edges}/></section>
    {answer&&<section><p>{answer.answer}</p><small>BFS {answer.bfs_ms.toFixed(3)} ms</small>
      <p>{answer.trace.map(t=>t.node+' ('+t.hop+')').join(' → ')}</p>
      {answer.evidence.map(f=><details key={f.id}><summary>{f.id} · {f.r} · Trang {f.pages.join(', ')}</summary>
        <p>{f.path?.join(' → ')}</p>{f.quote}</details>)}</section>}
    <section><h2>Đánh giá gần nhất</h2>{bars.length?
      <ResponsiveContainer width="100%" height={250}><BarChart data={bars}><XAxis dataKey="name"/><YAxis domain={[0,1]}/><Tooltip/><Bar dataKey="value" fill="#09766e"/></BarChart></ResponsiveContainer>
      :<p>Chưa có kết quả thực nghiệm.</p>}</section></main>
}
createRoot(document.getElementById('root')!).render(<App/>)
