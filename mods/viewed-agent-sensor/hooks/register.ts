// viewed-agent-sensor: tells the status line which transcript is on screen.
//
// Claude Code always pipes the MAIN session to the statusLine command, and a
// view switch (tasks list -> an agent's transcript) reaches no command hook.
// The AbovePrompt render site carries `e.props.view.agentId` and is re-run on
// every switch, so this mod reads it there, draws nothing, and writes
//   <config dir>/statusline-state/viewed-agent-<session id>.json
// which ~/.claude/statusline.py reads on its refreshInterval.
//
// A 2 s timer re-checks: it keeps a viewed agent's live tokenCount fresh (the
// fallback when no subagents/ jsonl is found, e.g. teammates) and follows a
// session id that changes after start.
import type { EngineInterface, Register } from 'claude-code'

const SAFE_ID = /^[A-Za-z0-9_-]{1,128}$/
const TICK_MS = 2000

// Module state (a reload starts it over; session.start then rewrites the file).
let viewed: string | undefined // agent in view; undefined = main conversation
let lastWrite: string | undefined // last path + content written (skip identical writes)
let queue: Promise<void> = Promise.resolve() // writes land in switch order
let warned = false

function warn($: EngineInterface, err: unknown) {
  const text = `viewed-agent-sensor: could not write state: ${err instanceof Error ? err.message : String(err)}`
  $.ui.log(text, { to: 'debug' })
  if (!warned) {
    warned = true
    $.ui.toast(text)
  }
}

// Same lookup as statusline.py: CLAUDE_CONFIG_DIR, else ~/.claude.
async function statePath($: EngineInterface, sessionId: string) {
  const config = await $.env.get('CLAUDE_CONFIG_DIR')
  const home = (await $.env.get('USERPROFILE')) ?? (await $.env.get('HOME'))
  const root = config || (home ? `${home.replace(/[\\/]+$/, '')}/.claude` : undefined)
  if (!root) throw new Error('no CLAUDE_CONFIG_DIR, USERPROFILE or HOME')
  return `${root}/statusline-state/viewed-agent-${sessionId}.json`
}

async function writeState($: EngineInterface) {
  const sessionId = await $.session.id()
  if (!SAFE_ID.test(sessionId)) return
  let state: Record<string, unknown> = { agentId: null }
  if (viewed !== undefined) {
    const id = viewed
    const agent = (await $.agent.list()).find(a => a.id === id)
    state = {
      agentId: id,
      name: agent?.name ?? null,
      description: agent?.description ?? null,
      type: agent?.type ?? null,
      kind: agent?.kind ?? null,
      model: agent?.model ?? null,
      contextWindowSize: agent?.contextWindowSize ?? null,
      tokenCount: agent?.tokenCount ?? null,
    }
  }
  const json = JSON.stringify(state)
  const path = await statePath($, sessionId)
  // Keyed on the path too: the session id can change after start (resume), and
  // the real session's file must still get its first write.
  const key = `${path}\n${json}`
  if (key === lastWrite) return
  await $.fs.write(path, json)
  lastWrite = key
}

function publish($: EngineInterface) {
  queue = queue
    .then(() => writeState($))
    .catch(err => {
      lastWrite = undefined
      warn($, err)
    })
  return queue
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const started = await next(e)
    viewed = undefined // a resumed/reloaded session starts on the main view
    lastWrite = undefined
    await publish($)
    // Every tick: refreshes a viewed agent's tokenCount, and heals a stale file
    // when the session id settles after start. Writes only on change.
    $.clock.every(TICK_MS, () => void publish($))
    return started
  })

  // Re-run on every view switch; other renders find nothing to do.
  on('ui.render', { component: 'AbovePrompt' }, ($, e, next) => {
    const id = e.props.view?.agentId
    const now = typeof id === 'string' && SAFE_ID.test(id) ? id : undefined
    if (now !== viewed) {
      viewed = now
      void publish($)
    }
    return next(e)
  }).catch(($, e, next) => next(e))
}
