import { render, screen } from '@testing-library/react'
import { BrowserRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import { Recommendations } from '../pages/Recommendations'

describe('Recommendations', () => {
  it('shows fetch button', () => {
    render(<BrowserRouter><Recommendations /></BrowserRouter>)
    expect(screen.getByText('Get Recommendations')).toBeTruthy()
  })
})
