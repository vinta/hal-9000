import { describe, expect, mock, test } from 'claude-code/testing'
import type { CommandRunInput, On } from 'claude-code'

import { slugify } from '../hooks/register'

const PLUGIN = 'hal-session-auto-rename'
const USAGE = { input_tokens: 0, output_tokens: 0, cache_creation_input_tokens: 0, cache_read_input_tokens: 0 }
const PRESENTATION = { isFullscreen: false, columns: 80 }
const TURN = { answer: 'Fixed the refresh race.', durationMs: 1, isAborted: false, turnId: 't1', reason: 'answer' } as const

// Stands in for everything beneath the plugin: the session, the model and the commands it runs
function worldOf(on: On, initialTitle = 'Debug OAuth token refresh', stored: Record<string, unknown> = {}) {
  const world = { sessionId: 's1', title: initialTitle, renames: [] as string[], prompts: [] as string[], models: [] as string[], stored, conversation: 'the oauth refresh races', entrypoint: undefined as string | undefined }
  on('store.get', ($, e) => ({ value: world.stored[e.key] }))
  on('store.set', ($, e) => {
    world.stored[e.key] = e.value
    return { value: undefined }
  })
  on('session.id', () => ({ value: world.sessionId }))
  on('env.get', () => ({ value: world.entrypoint }))
  on('session.messages', () => ({ value: [{ role: 'user', text: world.conversation, toolUses: [] }] }))
  on('model.complete', ($, e) => {
    world.prompts.push(e.prompt)
    world.models.push(e.model ?? '')
    return { value: { isAnswered: true, text: world.title, usage: USAGE } }
  })
  on('command.run', ($, e: CommandRunInput) => {
    if (e.origin.kind === 'plugin') {
      world.renames.push(e.args)
    }
    return { text: '' }
  })
  on('turn.complete', ($, e) => ({ text: e.answer }))
  on('classic.UserPromptSubmit', () => ({}))
  on('classic.SessionStart', () => ({}))
  on('session.end', ($, e) => ({ sessionId: e.sessionId }))
  return world
}

describe('renaming', () => {
  test('the first main turn renames the session to the slug of the generated title', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual(['debug-oauth-token-refresh'])
    expect(world.prompts[0]).toContain('the oauth refresh races\nFixed the refresh race.')
  })

  test('subagent and aborted turns rename nothing', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete({ ...TURN, agentId: 'a1' })
    await $.turn.complete({ ...TURN, isAborted: true, reason: 'aborted' })
    await clock.settle()

    expect(world.renames).toEqual([])
  })

  test('a desktop app session asks no model and renames nothing', async ($, on) => {
    const world = worldOf(on)
    world.entrypoint = 'claude-desktop'
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.models).toEqual([])
    expect(world.renames).toEqual([])
  })

  test('a slug equal to the current title renames nothing', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.classic.UserPromptSubmit({ prompt: 'hi', session_title: 'debug-oauth-token-refresh' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual([])
  })

  test('a reworded title that keeps most of the current words renames nothing', async ($, on) => {
    const world = worldOf(on, 'Implement zsh completion for blackwall')
    const clock = mock.clock(on)

    await $.classic.UserPromptSubmit({ prompt: 'hi', session_title: 'add-zsh-completion-for-blackwall' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual([])
  })

  test('a title that keeps the current words and adds a new topic renames', async ($, on) => {
    const world = worldOf(on, 'Analyze session renaming and fix grammar check')
    const clock = mock.clock(on)

    await $.classic.UserPromptSubmit({ prompt: 'hi', session_title: 'analyze-session-renaming-history' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual(['analyze-session-renaming-and-fix-grammar-check'])
  })

  test('the title is regenerated every N turns and applied only when it changed', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    for (let turn = 1; turn <= 5; turn += 1) {
      await $.turn.complete(TURN)
      await clock.settle()
    }
    expect(world.prompts, 'the first turn, then the fifth turn after it').toHaveLength(1)
    expect(world.renames).toEqual(['debug-oauth-token-refresh'])

    await $.turn.complete(TURN)
    await clock.settle()
    expect(world.prompts).toHaveLength(2)
    expect(world.renames, 'same title, no second rename').toEqual(['debug-oauth-token-refresh'])

    world.title = 'Plan birthday party menu'
    for (let turn = 1; turn <= 5; turn += 1) {
      await $.turn.complete(TURN)
      await clock.settle()
    }
    expect(world.renames).toEqual(['debug-oauth-token-refresh', 'plan-birthday-party-menu'])
  })

  test('refreshEveryNTurns 0 keeps the first title', { options: { refreshEveryNTurns: 0 } }, async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()
    world.title = 'Plan birthday party menu'
    for (let turn = 1; turn <= 10; turn += 1) {
      await $.turn.complete(TURN)
      await clock.settle()
    }

    expect(world.renames).toEqual(['debug-oauth-token-refresh'])
  })

  test('a sentence-length answer never becomes a title', async ($, on) => {
    const world = worldOf(on, "I can't help with that because this session doesn't contain enough information to generate a title")
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual([])
  })

  test('/clear starts the next session over with a title of its own', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()
    await $.session.end({ reason: 'clear', sessionId: 's1', resume: { id: 's1' } })
    world.sessionId = 's2'
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual(['debug-oauth-token-refresh', 'debug-oauth-token-refresh'])
  })

  test('/clear ignores the title the cleared session carries over', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()
    await $.session.end({ reason: 'clear', sessionId: 's1', resume: { id: 's1' } })
    world.sessionId = 's2'
    await $.classic.SessionStart({ source: 'clear', session_title: 'debug-oauth-token-refresh', session_id: 's2' })
    await $.classic.UserPromptSubmit({ prompt: 'hi', session_title: 'debug-oauth-token-refresh' })
    world.title = 'Debug OAuth token expiry'
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual(['debug-oauth-token-refresh', 'debug-oauth-token-expiry'])
    expect(world.prompts[1]).not.toContain('<current-title>\ndebug-oauth-token-refresh')
  })

  test('/resume starts the resumed session over with a title of its own', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()
    await $.session.end({ reason: 'resume', sessionId: 's1', resume: { id: 's1' } })
    world.sessionId = 's2'
    world.title = 'Plan birthday party menu'
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual(['debug-oauth-token-refresh', 'plan-birthday-party-menu'])
  })

  test("the store remembers the plugin's own title for the session", async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.stored).toEqual({ s1: 'debug-oauth-token-refresh' })
  })

  test("a resumed session still titled with the plugin's own title keeps being renamed", { options: { refreshEveryNTurns: 1 } }, async ($, on) => {
    const world = worldOf(on, 'Plan birthday party menu', { s1: 'debug-oauth-token-refresh' })
    const clock = mock.clock(on)

    await $.classic.SessionStart({ source: 'resume', session_title: 'debug-oauth-token-refresh', session_id: 's1' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual(['plan-birthday-party-menu'])
  })
})

describe('the model option', () => {
  test('claude/haiku asks haiku on the Claude account', { options: { model: 'claude/haiku' } }, async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.models).toEqual(['haiku'])
    expect(world.renames).toEqual(['debug-oauth-token-refresh'])
  })

  test('ollama/gemma4:31b-mlx asks gemma4:31b-mlx on the local Ollama', { options: { model: 'ollama/gemma4:31b-mlx' } }, async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)
    const requests: { url: string; model: string; timeoutMs?: number }[] = []
    on('http.fetch', ($, e) => {
      requests.push({ url: e.url, model: JSON.parse(String(e.init?.body)).model, timeoutMs: e.init?.timeoutMs })
      return { value: { status: 200, ok: true, headers: {}, text: JSON.stringify({ response: 'Plan birthday party menu' }) } }
    })

    await $.turn.complete(TURN)
    await clock.settle()

    expect(requests).toEqual([{ url: 'http://localhost:11434/api/generate', model: 'gemma4:31b-mlx', timeoutMs: 120_000 }])
    expect(world.models).toEqual([])
    expect(world.renames).toEqual(['plan-birthday-party-menu'])
  })

  test('a failed Ollama request is tried again on the next turn', { options: { model: 'ollama/gemma4:31b-mlx' } }, async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)
    let requestCount = 0
    on('http.fetch', () => {
      requestCount += 1
      // An unreadable body makes the request reject, as a timeout or a refused connection does
      const text = requestCount === 1 ? 'not json' : JSON.stringify({ response: 'Plan birthday party menu' })
      return { value: { status: 200, ok: true, headers: {}, text } }
    })

    await $.turn.complete(TURN)
    await clock.settle()
    expect(world.renames).toEqual([])

    await $.turn.complete(TURN)
    await clock.settle()
    expect(world.renames).toEqual(['plan-birthday-party-menu'])
  })
})

describe('the title prompt', () => {
  function section(prompt: string | undefined, tag: string) {
    return prompt?.match(new RegExp(`<${tag}>\\n([\\s\\S]*?)\\n</${tag}>`))?.[1]
  }

  test('a long session sends how it started and its most recent part', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)
    world.conversation = `the oauth refresh races ${'a'.repeat(1500)} middle step ${'b'.repeat(2000)} latest step`

    await $.turn.complete(TURN)
    await clock.settle()

    const start = section(world.prompts[0], 'session-start')
    const recent = section(world.prompts[0], 'session-recent')
    expect(start).toBe(world.conversation.slice(0, 1500))
    expect(recent).toHaveLength(2000)
    expect(recent?.endsWith('latest step\nFixed the refresh race.')).toBe(true)
    expect(world.prompts[0]).not.toContain('middle step')
  })

  test('a short session sends its text once, as the most recent part', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()

    expect(section(world.prompts[0], 'session-recent')).toBe('the oauth refresh races\nFixed the refresh race.')
    expect(section(world.prompts[0], 'session-start')).toBeUndefined()
  })

  test('the current title is sent on a refresh but not for the first title', { options: { refreshEveryNTurns: 1 } }, async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()
    await $.turn.complete(TURN)
    await clock.settle()

    expect(section(world.prompts[0], 'current-title')).toBeUndefined()
    expect(section(world.prompts[1], 'current-title')).toBe('debug-oauth-token-refresh')
  })
})

describe('user-named sessions', () => {
  test('a /rename the user typed stops every later rename', { options: { refreshEveryNTurns: 1 } }, async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()
    await $.command.run({ command: 'rename', args: 'my-name', origin: { kind: 'composer' }, presentation: PRESENTATION })
    world.title = 'Plan birthday party menu'
    for (let turn = 1; turn <= 3; turn += 1) {
      await $.turn.complete(TURN)
      await clock.settle()
    }

    expect(world.renames).toEqual(['debug-oauth-token-refresh'])
    expect(world.stored).toEqual({ s1: true })
  })

  test('a session named with --name is never renamed', async ($, on) => {
    const world = worldOf(on)
    const clock = mock.clock(on)

    await $.classic.SessionStart({ source: 'startup', session_title: 'my-name', session_id: 's1' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual([])
  })

  test('a resumed session the user named stays untouched', async ($, on) => {
    const world = worldOf(on, undefined, { s1: true })
    const clock = mock.clock(on)

    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual([])
  })

  test('a resumed session the user named where the plugin was not loaded is never renamed', async ($, on) => {
    const world = worldOf(on, undefined, { s1: 'debug-oauth-token-refresh' })
    const clock = mock.clock(on)

    await $.classic.SessionStart({ source: 'resume', session_title: 'my-name', session_id: 's1' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual([])
    expect(world.stored).toEqual({ s1: true })
  })

  test('a fork that carries a name the user gave is never renamed', async ($, on) => {
    const world = worldOf(on, undefined, { s1: true })
    const clock = mock.clock(on)

    world.sessionId = 's2'
    await $.classic.SessionStart({ source: 'fork', session_title: 'my-name', session_id: 's2' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual([])
    expect(world.stored).toEqual({ s1: true, s2: true })
  })

  for (const source of ['fork', 'resume'] as const) {
    test(`a ${source} with no store entry that carries the plugin's own title keeps being renamed`, async ($, on) => {
      const world = worldOf(on)
      const clock = mock.clock(on)

      await $.turn.complete(TURN)
      await clock.settle()
      await $.session.end({ reason: 'resume', sessionId: 's1', resume: { id: 's1' } })
      world.sessionId = 's2'
      world.title = 'Plan birthday party menu'
      await $.classic.SessionStart({ source, session_title: 'debug-oauth-token-refresh', session_id: 's2' })
      await $.turn.complete(TURN)
      await clock.settle()

      expect(world.renames).toEqual(['debug-oauth-token-refresh', 'plan-birthday-party-menu'])
    })
  }

  test('the title /branch makes up is not taken for a name the user gave', async ($, on) => {
    const world = worldOf(on, undefined, { s1: true })
    const clock = mock.clock(on)

    world.sessionId = 's2'
    await $.classic.SessionStart({ source: 'fork', session_title: 'Fix the login page (Branch)', session_id: 's2' })
    await $.turn.complete(TURN)
    await clock.settle()

    expect(world.renames).toEqual(['debug-oauth-token-refresh'])
  })
})

describe('the rename reminder', () => {
  const NAMED = 'The user named this session "debug-oauth-token-refresh". This may indicate the session\'s focus or intent.'

  test("the plugin's own rename reminder no longer says the user named the session", async ($, on) => {
    worldOf(on)

    const stored = await $.session.append({
      door: 'prompt',
      origin: { kind: 'plugin', name: PLUGIN },
      uuid: 'u1',
      message: { type: 'user', role: 'user', isMeta: true, content: [{ type: 'text', text: NAMED }] },
    })

    expect(stored.message?.content).toEqual([{ type: 'text', text: expect.stringContaining('auto-generated by hal-session-auto-rename') }])
  })

  test("the engine's reminder for a user /rename is left alone", async ($, on) => {
    worldOf(on)

    const stored = await $.session.append({
      door: 'note',
      origin: { kind: 'engine' },
      uuid: 'u2',
      message: { type: 'user', role: 'user', isMeta: true, content: [{ type: 'text', text: NAMED }] },
    })

    expect(stored.message?.content).toEqual([{ type: 'text', text: NAMED }])
  })
})

describe('slugify', () => {
  // Expected values come from the Python version this replaced, so existing session names stay stable
  test('cuts at 72 columns, at a word boundary unless the script has none', () => {
    expect(slugify('"Fix the flaky login test."')).toBe('fix-the-flaky-login-test')
    expect(slugify('Plan 東京 trip_itinerary — day 3')).toBe('plan-東京-trip-itinerary-day-3')
    expect(slugify('Investigate intermittent authentication failures in distributed microservice deployments')).toBe('investigate-intermittent-authentication-failures-in-distributed')
    expect(slugify('重構使用者登入流程並修正權杖刷新造成的競態條件問題以及補上完整的整合測試案例與文件說明還有效能')).toBe('重構使用者登入流程並修正權杖刷新造成的競態條件問題以及補上完整的整合測試')
    expect(slugify('Rename 重構使用者登入流程並修正權杖刷新造成的競態條件問題以及補上完整的整合測試案例')).toBe('rename-重構使用者登入流程並修正權杖刷新造成的競態條件問題以及補上完整的')
    expect(slugify('Supercalifragilisticexpialidocioussupercalifragilisticexpialidocioussupercalifragilistic')).toBe('supercalifragilisticexpialidocioussupercalifragilisticexpialidocioussupe')
  })
})
