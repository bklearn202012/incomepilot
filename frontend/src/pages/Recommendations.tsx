import { useState } from 'react'
import { api } from '../api/client'
import { Recommendation } from '../types'

export function Recommendations() {
  const [symbol, setSymbol] = useState('TSLA')
  const [rows, setRows] = useState<Recommendation[]>([])
  const load = async () => setRows((await api.get(`/recommendations/${symbol}`)).data)
  const save = async (r: Recommendation) => {
    await api.post('/journal', { decision_type:'sell', symbol, contract:r.contract, rationale:r.explanation, estimated_premium:r.premium*100, delta:r.contract.delta })
    alert('Saved to journal')
  }
  return <div className='space-y-4'>
    <div className='flex gap-2'><input className='border p-2' value={symbol} onChange={(e)=>setSymbol(e.target.value.toUpperCase())}/><button className='bg-blue-600 text-white rounded px-3' onClick={load}>Get Recommendations</button></div>
    <div className='grid md:grid-cols-3 gap-4'>{rows.map((r,i)=><div key={i} className='bg-white p-3 rounded shadow'><h3 className='font-semibold'>{r.contract.strike} @ {r.contract.expiry}</h3><p>Score {r.score}</p><p>Annualized yield {r.annualized_yield_pct}%</p><p>Risk: {r.prob_itm_proxy}%</p><p className='text-sm'>{r.explanation}</p><button className='mt-2 bg-emerald-600 text-white px-2 py-1 rounded' onClick={()=>save(r)}>Save to journal</button></div>)}</div>
  </div>
}
