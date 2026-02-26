import { useEffect, useState } from 'react'
import { api } from '../api/client'

export function Settings() {
  const [cfg, setCfg] = useState<any>(null)
  useEffect(() => { api.get('/settings').then((r) => setCfg(r.data)) }, [])
  if (!cfg) return null
  return <div className='bg-white p-4 rounded shadow space-y-2'>
    {Object.entries(cfg).map(([k,v]) => typeof v !== 'object' ? <div key={k} className='grid grid-cols-2 gap-2'><label>{k}</label><input className='border p-2' value={v as any} onChange={(e)=>setCfg({...cfg,[k]:Number(e.target.value)})}/></div> : null)}
    <button className='bg-blue-600 text-white px-3 py-2 rounded' onClick={async()=>{await api.put('/settings', cfg); alert('Saved')}}>Save Settings</button>
  </div>
}
