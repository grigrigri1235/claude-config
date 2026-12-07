import { expect, test } from 'claude-code/testing'

const BAND = (agentId?: string) =>
  ({
    plugin: 'viewed-agent-sensor',
    surface: 'terminal',
    component: 'AbovePrompt',
    props: {
      hasSurvey: false,
      isCollapsed: false,
      isWorking: false,
      maxRows: 5,
      bodyColumns: 80,
      scroll: { offset: 0, bodyRows: 5 },
      view: agentId === undefined ? {} : { agentId },
    },
  }) as const

const AGENT = {
  id: 'a1b2c3',
  description: 'Research things',
  type: 'general-purpose',
  status: 'running',
  name: 'researcher',
  kind: 'local_agent',
  taskStatus: 'running',
  label: '',
  startTime: 0,
  cwd: '/',
  model: 'claude-opus-5-5',
  contextWindowSize: 200000,
  tokenCount: 91811,
}

// Let the mod's queued write land: yield until the write count moves.
async function settle(writes: unknown[], from: number) {
  for (let i = 0; i < 1000 && writes.length === from; i++) await Promise.resolve()
}

test('a view switch writes the viewed agent, and back to main writes null', async ($, on) => {
  const writes: { path: string; text: string }[] = []
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  on('session.id', () => ({ value: 'sess-1' }))
  on('env.get', (_, e) => ({ value: e.name === 'HOME' ? '/home/u' : undefined }))
  on('clock.every', () => new Promise<void>(() => {})) // timer never fires in the test
  on('agent.list', () => ({ value: [AGENT] }))
  on('fs.write', (_, e) => {
    writes.push({ path: e.path, text: e.text })
    return { value: undefined }
  })

  await $.session.start({ cwd: '/', surface: 'terminal', isInteractive: true })
  expect(writes.at(-1)?.path).toBe('/home/u/.claude/statusline-state/viewed-agent-sess-1.json')
  expect(JSON.parse(writes.at(-1)!.text).agentId).toBe(null)

  let n = writes.length
  const onAgent = await $.ui.mount(BAND('a1b2c3'))
  await settle(writes, n)
  const seen = JSON.parse(writes.at(-1)!.text)
  expect(seen.agentId).toBe('a1b2c3')
  expect(seen.name).toBe('researcher')
  expect(seen.tokenCount).toBe(91811)
  await onAgent.unmount()

  n = writes.length
  const onMain = await $.ui.mount(BAND())
  await settle(writes, n)
  expect(JSON.parse(writes.at(-1)!.text).agentId).toBe(null)
  await onMain.unmount()
})
