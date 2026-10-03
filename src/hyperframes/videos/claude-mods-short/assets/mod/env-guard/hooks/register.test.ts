import { test, expect } from 'claude-code/testing'

test('denies edits to .env files', async ($, on) => {
  let reached = 0
  on('tool.call', { tool: 'Edit' }, () => {
    reached++
    return { result: {} as never }
  })

  const out = await $.tool.call({
    tool: 'Edit',
    file_path: '/work/app/.env',
    old_string: 'A=1',
    new_string: 'A=2',
  })

  expect(out.deny).toBe('/work/app/.env is protected')
  expect(reached).toBe(0)
})

test('lets other edits through', async ($, on) => {
  let reached = 0
  on('tool.call', { tool: 'Edit' }, () => {
    reached++
    return { result: {} as never }
  })

  const out = await $.tool.call({
    tool: 'Edit',
    file_path: '/work/app/src/index.ts',
    old_string: 'a',
    new_string: 'b',
  })

  expect(out.deny).toBeUndefined()
  expect(reached).toBe(1)
})
