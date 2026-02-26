import { useEffect, useState } from 'react'
import { Bar, BarChart, Pie, PieChart, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../api/client'

export function Dashboard() {
  const [monthly, setMonthly] = useState<any[]>([])
  const [delta, setDelta] = useState<any[]>([])
  useEffect(() => {
    api.get('/analytics/monthly-premium').then((r) => setMonthly(r.data))
    api.get('/analytics/delta-histogram').then((r) => setDelta(r.data))
  }, [])
  return <div className='grid md:grid-cols-2 gap-4'>
    <div className='bg-white p-4 rounded shadow'><h2 className='font-semibold'>Monthly Premium</h2><BarChart width={450} height={250} data={monthly}><XAxis dataKey='month'/><YAxis/><Tooltip/><Bar dataKey='premium' fill='#0ea5e9'/></BarChart></div>
    <div className='bg-white p-4 rounded shadow'><h2 className='font-semibold'>Delta Distribution</h2><PieChart width={450} height={250}><Pie data={delta} dataKey='count' nameKey='bin' cx='50%' cy='50%' outerRadius={80} fill='#14b8a6'/><Tooltip/></PieChart></div>
  </div>
}
