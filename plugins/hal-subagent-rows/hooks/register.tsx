import type { AgentInfo, Register, Timer } from 'claude-code'

const STATUS_COLORS: Record<string, string> = { working: 'warning', waiting: 'text', completed: 'success', failed: 'error', killed: 'error' }
// Token count flat across this many samples marks a running subagent as waiting, usually on a tool call
const WAIT_SAMPLES = 6

function usageColor(pct: number) {
  return pct >= 90 ? 'error' : pct >= 70 ? 'warning' : 'success'
}

function isLive(agent: AgentInfo) {
  return agent.status === 'running' || agent.status === 'waiting'
}

function formatElapsed(ms: number) {
  const seconds = Math.max(0, Math.floor(ms / 1000))
  if (seconds < 60) {
    return `${seconds}s`
  }
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) {
    return `${minutes}m${String(seconds % 60).padStart(2, '0')}s`
  }
  return `${Math.floor(minutes / 60)}h${String(minutes % 60).padStart(2, '0')}m`
}

function agentState(agent: AgentInfo) {
  if (agent.status !== 'running') {
    return agent.status
  }
  const recent = agent.tokenSamples.slice(-WAIT_SAMPLES)
  return recent.length === WAIT_SAMPLES && new Set(recent).size === 1 ? 'waiting' : 'working'
}

export const register: Register = (on) => {
  // The engine re-asks a row only when its props change, which a waiting agent's barely do, so a timer keeps the elapsed time moving
  let ticker: Timer | undefined
  on('ui.render', { component: 'AgentRow' }, async ($, e, next) => {
    const agent = e.props
    if (ticker === undefined && isLive(agent)) {
      ticker = $.clock.every(1000, async () => {
        if ((await $.agent.list()).some((listed) => listed.hasRow && isLive(listed))) {
          $.ui.invalidate('ui.render')
        } else {
          ticker?.cancel()
          ticker = undefined
        }
      })
    }
    if (agent.model === undefined || agent.contextWindowSize === undefined) {
      return next(e)
    }

    const { Box, Text } = $.ui.resolve(e)
    const title = agent.name || agent.description || agent.label
    const status = agentState(agent)
    const model = agent.model.replace(/^claude-/, '')
    const ctxPct = Math.floor((agent.tokenCount / agent.contextWindowSize) * 100)
    const separator = <Text color="text"> · </Text>
    // label falls back to description until the engine stores a progress summary
    const progress = agent.label.split('\n').find((line) => line.trim())?.trim()

    return (
      <Box flexDirection="column">
        <Box flexDirection="row">
          {/* Only the title shrinks, so a narrow row keeps its context usage */}
          <Box flexShrink={1}>
            <Text wrap="truncate-end">{title}</Text>
          </Box>
          <Box flexShrink={0}>
            <Text>
              {` (${agent.type.toLowerCase()})`}
              {/* An ended agent has no end time, so its clock would keep counting */}
              {isLive(agent) ? separator : null}
              {isLive(agent) ? formatElapsed((await $.clock.now()) - agent.startTime) : null}
              {separator}
              <Text color={STATUS_COLORS[status] ?? 'text'}>{status}</Text>
              {separator}
              <Text color="suggestion">{agent.effort === undefined ? model : `${model} ${agent.effort}`}</Text>
              {separator}
              <Text color={usageColor(ctxPct)}>{`Context ${ctxPct}%`}</Text>
            </Text>
          </Box>
        </Box>
        {progress && progress !== agent.description && progress !== title ? (
          <Text color="blackBright" wrap="truncate-end">
            {progress}
          </Text>
        ) : null}
      </Box>
    )
  })
}
