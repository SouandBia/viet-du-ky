// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import { TreasureChest } from '../src/features/treasure/TreasureChest'
import type { ChestStatus } from '../src/features/treasure/types'

afterEach(cleanup)

const chest: ChestStatus = {
  id: 'one', shop_id: 'shop', name: 'Cửa hàng trong game', location_id: 'hai-ninh',
  starts_at: '2026-11-27T00:00:00Z', resets_at: '2026-11-28T00:00:00Z', server_time: '2026-11-27T00:00:00Z',
  remaining_claims: 20, claimed: false, visited: true, own_store: false, reward: null,
}

test('uses identical chest markup and controls for both stores', () => {
  const onOpen = vi.fn()
  const props = { seconds: 65, error: '', opening: false, onOpen, onVisit: vi.fn() }
  const view = render(<TreasureChest chest={chest} {...props} />)
  const first = view.container.innerHTML
  view.rerender(<TreasureChest chest={{ ...chest, verified_business: { name:'Cơ sở mẫu', address:'Mẫu', lat:17, lng:106 } }} {...props} />)
  expect(view.container.innerHTML).toBe(first)
  fireEvent.click(screen.getByRole('button', { name: 'Mở rương miễn phí' }))
  expect(onOpen).toHaveBeenCalledOnce()
  view.rerender(<TreasureChest chest={{ ...chest, claimed: true, reward: 0 }} {...props} />)
  expect(screen.getByRole('status').textContent).toContain('0 xu')
  expect(screen.queryByRole('button', { name: 'Mở rương miễn phí' })).toBeNull()
})

