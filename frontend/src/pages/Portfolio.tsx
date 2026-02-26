import { useEffect, useState } from 'react'
import { api } from '../api/client'
import { Holding } from '../types'

export function Portfolio() {
  const [rows, setRows] = useState<Holding[]>([])
  const [form, setForm] = useState({ symbol:'', shares:100, avg_cost:0, account_type:'taxable', tags:'' })
  const load = () => api.get('/holdings').then((r) => setRows(r.data))
  useEffect(load, [])
  const save = async () => { await api.post('/holdings', { ...form, tags: form.tags ? form.tags.split(',') : [] }); load(); }
  const demo = async () => { await api.post('/holdings/demo'); load(); alert('Demo loaded') }
  return <div className='space-y-4'>
    <div className='bg-white p-4 rounded shadow grid md:grid-cols-6 gap-2'>
      <input className='border p-2' placeholder='Symbol' onChange={(e)=>setForm({...form,symbol:e.target.value.toUpperCase()})}/>
      <input className='border p-2' type='number' placeholder='Shares' onChange={(e)=>setForm({...form,shares:Number(e.target.value)})}/>
      <input className='border p-2' type='number' placeholder='Avg Cost' onChange={(e)=>setForm({...form,avg_cost:Number(e.target.value)})}/>
      <select className='border p-2' onChange={(e)=>setForm({...form,account_type:e.target.value})}><option>taxable</option><option>retirement</option></select>
      <input className='border p-2' placeholder='tags comma-separated' onChange={(e)=>setForm({...form,tags:e.target.value})}/>
      <button className='bg-blue-600 text-white rounded px-3' onClick={save}>Add</button>
    </div>
    <button className='bg-emerald-600 text-white px-3 py-2 rounded' onClick={demo}>Load demo portfolio</button>
    <table className='w-full bg-white rounded shadow text-sm'><thead><tr><th>Symbol</th><th>Shares</th><th>Avg Cost</th><th>Type</th></tr></thead><tbody>{rows.map(r=><tr key={r.id}><td>{r.symbol}</td><td>{r.shares}</td><td>{r.avg_cost}</td><td>{r.account_type}</td></tr>)}</tbody></table>
  </div>
}
