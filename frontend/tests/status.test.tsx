// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import { Status, percent, xu } from '../src/components/Status'

afterEach(cleanup)
test('shows loading, actionable error, and local currency', () => {
  const retry = vi.fn()
  const view = render(<Status />)
  expect(screen.getByRole('status').textContent).toBe('Đang tải…')
  view.rerender(<Status error="Mất kết nối" retry={retry} />)
  expect(screen.getByRole('alert').textContent).toBe('Mất kết nối')
  fireEvent.click(screen.getByRole('button', { name: 'Thử lại' }))
  expect(retry).toHaveBeenCalledOnce()
  expect(xu(25)).toBe('25 xu')
  expect(percent(0.5)).toBe('50%')
})
