import { useState } from 'react'
import { api } from '../api/client'

export function RollAssistant() {
  const [form, setForm] = useState({symbol:'TSLA',strike:200,expiry:'2026-01-01',sold_price:5,current_option_price:7,current_spot:210,days_to_expiry:5})
  const [result, setResult] = useState<any>(null)
  const run = async () => setResult((await api.post('/roll', form)).data)
  return <div className='space-y-4'>
    <div className='bg-white p-4 rounded shadow grid md:grid-cols-4 gap-2'>{Object.entries(form).map(([k,v])=><input key={k} className='border p-2' value={v as any} onChange={(e)=>setForm({...form,[k]:k==='symbol'||k==='expiry'?e.target.value:Number(e.target.value)})}/>)}</div>
    <button className='bg-blue-600 text-white px-3 py-2 rounded' onClick={run}>Evaluate Roll</button>
    {result && <div className='bg-white p-4 rounded shadow'><h3 className='font-semibold'>{result.action}</h3><p>{result.explanation}</p><table className='w-full text-sm'><thead><tr><th>Expiry</th><th>Strike</th><th>Premium</th><th>Net Credit</th></tr></thead><tbody>{result.alternatives?.map((a:any,i:number)=><tr key={i}><td>{a.expiry}</td><td>{a.strike}</td><td>{a.premium}</td><td>{a.net_credit}</td></tr>)}</tbody></table></div>}
  </div>
}
