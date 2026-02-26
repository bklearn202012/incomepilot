import { Link } from 'react-router-dom'

const links = ['Dashboard', 'Portfolio', 'Recommendations', 'Roll', 'Settings']

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className='min-h-screen'>
      <nav className='bg-slate-900 text-white p-4 flex gap-4 text-sm'>
        {links.map((l) => (
          <Link key={l} to={l === 'Dashboard' ? '/' : `/${l.toLowerCase()}`}>{l}</Link>
        ))}
      </nav>
      <main className='p-4 max-w-6xl mx-auto'>{children}</main>
    </div>
  )
}
