import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { Layout } from '../components/Layout'
import { describe, expect, it } from 'vitest'

describe('Layout', () => {
  it('renders navigation links', () => {
    render(<BrowserRouter><Layout><div>content</div></Layout></BrowserRouter>)
    expect(screen.getByText('Dashboard')).toBeTruthy()
    expect(screen.getByText('Portfolio')).toBeTruthy()
  })
})
