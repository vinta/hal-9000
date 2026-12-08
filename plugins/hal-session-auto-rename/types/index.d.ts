export type AutoTitle = string

declare module 'claude-code' {
  interface PluginState {
    'hal-session-auto-rename': { autoTitle: AutoTitle }
  }
}
