import { expect, test } from 'claude-code/testing'
import type { Engine } from 'claude-code/testing'
import type { AgentInfo, On } from 'claude-code'

const PLUGIN = 'hal-subagent-rows'
const START = 1754000000000
// 1m42s after the fixture agent started
const NOW = START + 102_000

function makeAgent(overrides: Partial<AgentInfo> = {}): AgentInfo {
  return {
    id: 'agent-1',
    name: 'hal-skills-commit',
    description: '/hal-skills:commit all pending changes',
    type: 'general-purpose',
    status: 'running',
    kind: 'local_agent',
    taskStatus: 'running',
    label: '/hal-skills:commit all pending changes',
    startTime: START,
    cwd: '/usr/local/hal-9000',
    model: 'claude-sonnet-5',
    effort: 'high',
    contextWindowSize: 200000,
    tokenCount: 24000,
    tokenSamples: [],
    hasRow: true,
    ...overrides,
  }
}

function setup(on: On, now = NOW) {
  const periods: number[] = []
  on('clock.now', () => ({ value: now }))
  // A refused period ends the interval, so the ticker never loops in a test
  on('clock.every', (_, e) => {
    periods.push(e.ms)
    return { deny: 'test' }
  })
  on('ui.render', ($, e) => {
    const { Text } = $.ui.resolve(e)
    return <Text>engine</Text>
  })
  return periods
}

function mount($: Engine, agent: AgentInfo, surface: 'terminal' | 'desktop' = 'terminal') {
  return $.ui.mount({ plugin: PLUGIN, surface, component: 'AgentRow', requestId: agent.id, props: { ...agent, rowIds: [agent.id], isHidden: false } })
}

async function rowTexts($: Engine, agent: AgentInfo) {
  const ui = await mount($, agent)
  const found = await ui.findAll({ type: 'Text' })
  const [title, details] = found
  const progress = found.find((element) => element.props.color === 'blackBright')
  await ui.unmount()
  return { row: `${title?.text}${details?.text}`, progress: progress?.text }
}

const ROWS: [name: string, agent: Partial<AgentInfo>, row: string][] = [
  ['renders a full row', {}, 'hal-skills-commit (general-purpose) · 1m42s · working · sonnet-5 high · Context 12%'],
  ['omits an inherited effort', { effort: undefined }, 'hal-skills-commit (general-purpose) · 1m42s · working · sonnet-5 · Context 12%'],
  ['renders a numeric effort budget verbatim', { effort: 50000 }, 'hal-skills-commit (general-purpose) · 1m42s · working · sonnet-5 50000 · Context 12%'],
  ['marks a running agent with flat token samples as waiting', { tokenSamples: [5, 5, 5, 5, 5, 5] }, 'hal-skills-commit (general-purpose) · 1m42s · waiting · sonnet-5 high · Context 12%'],
  ['keeps a running agent working until 6 samples are flat', { tokenSamples: [100, 100, 100, 100, 100] }, 'hal-skills-commit (general-purpose) · 1m42s · working · sonnet-5 high · Context 12%'],
  ['keeps a running agent working while its samples move', { tokenSamples: [100, 100, 100, 100, 100, 200] }, 'hal-skills-commit (general-purpose) · 1m42s · working · sonnet-5 high · Context 12%'],
  ['shows an ended status as is, with no elapsed time', { status: 'killed' }, 'hal-skills-commit (general-purpose) · killed · sonnet-5 high · Context 12%'],
  [
    'leads with the description when the agent has no name',
    { name: undefined, effort: undefined, type: 'Explore', model: 'claude-opus-5[1m]', contextWindowSize: 1000000, tokenCount: 28261, description: 'List repo files', label: 'List repo files' },
    'List repo files (explore) · 1m42s · working · opus-5[1m] · Context 2%',
  ],
  ['falls back to the label when the description is empty', { name: undefined, description: '', label: 'commit' }, 'commit (general-purpose) · 1m42s · working · sonnet-5 high · Context 12%'],
]

for (const [name, agent, row] of ROWS) {
  test(name, async ($, on) => {
    setup(on)
    expect(await rowTexts($, makeAgent(agent))).toEqual({ row, progress: undefined })
  })
}

for (const [ms, elapsed] of [[42_000, '42s'], [185_000, '3m05s'], [3_780_000, '1h03m']] as const) {
  test(`formats the elapsed time as ${elapsed}`, async ($, on) => {
    setup(on, START + ms)
    expect((await rowTexts($, makeAgent())).row).toContain(` · ${elapsed} · working · `)
  })
}

test('colors the status, the model, and the context by usage', async ($, on) => {
  setup(on)
  for (const [tokenCount, context, color] of [[24000, 'Context 12%', 'success'], [140000, 'Context 70%', 'warning'], [180000, 'Context 90%', 'error']] as const) {
    const ui = await mount($, makeAgent({ tokenCount }))
    expect(await ui.find({ type: 'Text', text: /^working$/ })).toMatchObject({ props: { color: 'warning' } })
    expect(await ui.find({ type: 'Text', text: /^sonnet-5 high$/ })).toMatchObject({ props: { color: 'suggestion' } })
    expect(await ui.find({ type: 'Text', text: new RegExp(`^${context}$`) })).toMatchObject({ props: { color } })
    await ui.unmount()
  }
})

test('shows only the first non-empty line of the progress summary', async ($, on) => {
  setup(on)
  expect((await rowTexts($, makeAgent({ label: '\nReading register.tsx\nthen the tests' }))).progress).toBe('Reading register.tsx')
})

test('cuts only the title and the progress summary at the row edge', async ($, on) => {
  setup(on)
  const ui = await mount($, makeAgent({ label: 'Reading register.tsx' }))
  for (const text of [/^hal-skills-commit$/, /^Reading register\.tsx$/]) {
    expect(await ui.find({ type: 'Text', text })).toMatchObject({ props: { wrap: 'truncate-end' } })
  }
  expect((await ui.findAll({ type: 'Box', text: /Context 12%$/ })).at(-1)).toMatchObject({ props: { flexShrink: 0 } })
})

for (const surface of ['terminal', 'desktop'] as const) {
  test(`leaves the row to the engine before the model resolves on ${surface}`, async ($, on) => {
    setup(on)
    const resolved = await mount($, makeAgent(), surface)
    expect(await resolved.find({ type: 'Text', text: 'engine' })).toBeUndefined()
    const unresolved = await mount($, makeAgent({ id: 'agent-2', model: undefined, contextWindowSize: undefined }), surface)
    expect(await unresolved.find({ type: 'Text', text: 'engine' })).toBeDefined()
  })

  test(`starts the elapsed-time ticker for a live row only on ${surface}`, async ($, on) => {
    const periods = setup(on)

    await mount($, makeAgent({ status: 'killed' }), surface)
    expect(periods).toEqual([])
    await mount($, makeAgent({ id: 'agent-2' }), surface)
    expect(periods).toEqual([1000])
  })
}
