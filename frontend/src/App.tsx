import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Dashboard } from './pages/Dashboard'
import { Portfolio } from './pages/Portfolio'
import { Recommendations } from './pages/Recommendations'
import { RollAssistant } from './pages/RollAssistant'
import { Settings } from './pages/Settings'

export default function App() {
  return <BrowserRouter><Layout><Routes>
    <Route path='/' element={<Dashboard/>}/>
    <Route path='/portfolio' element={<Portfolio/>}/>
    <Route path='/recommendations' element={<Recommendations/>}/>
    <Route path='/roll' element={<RollAssistant/>}/>
    <Route path='/settings' element={<Settings/>}/>
  </Routes></Layout></BrowserRouter>
}
