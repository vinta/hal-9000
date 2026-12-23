import { expect, mock, test } from 'claude-code/testing'
import type { Engine } from 'claude-code/testing'
import type { On, PromptChangeInput, PromptChangeResult, PromptEditInput, PromptEditResult } from 'claude-code'

const USAGE = { input_tokens: 0, output_tokens: 0, cache_creation_input_tokens: 0, cache_read_input_tokens: 0 }
const DRAFT: PromptChangeInput = { text: 'I has a apple', cursor: 13, origin: { kind: 'history' } }

// The kit raises prompt.change, but its Engine type leaves the event out
function change($: unknown, text = DRAFT.text) {
  return ($ as { prompt: { change: (e: PromptChangeInput) => Promise<PromptChangeResult> } }).prompt.change({ ...DRAFT, text, cursor: text.length })
}

test('claude/haiku checks the draft with $.model.complete', { options: { model: 'claude/haiku' } }, async ($, on) => {
  const models: string[] = []
  on('prompt.change', ($, e) => ({ text: e.text }))
  on('model.complete', ($, e) => {
    models.push(e.model)
    return { value: { isAnswered: true, text: 'I "have" a apple => ...', usage: USAGE } }
  })
  const clock = mock.clock(on)

  await change($)
  await clock.advance(800)

  expect(models).toEqual(['haiku'])
})

test('the language option fills the prompt', { options: { model: 'claude/haiku', language: 'Japanese' } }, async ($, on) => {
  const prompts: string[] = []
  on('prompt.change', ($, e) => ({ text: e.text }))
  on('model.complete', ($, e) => {
    prompts.push(e.prompt)
    return { value: { isAnswered: true, text: 'I "have" a apple => ...', usage: USAGE } }
  })
  const clock = mock.clock(on)

  await change($)
  await clock.advance(800)

  expect(prompts[0]).toContain('Japanese')
  expect(prompts[0]).not.toContain('{language}')
})

function edit($: unknown, text: string, inputText: string) {
  const e: PromptEditInput = { text, cursor: text.length, start: text.length, end: text.length, inputText, origin: { kind: 'composer' } }
  return ($ as { prompt: { edit: (e: PromptEditInput) => Promise<PromptEditResult> } }).prompt.edit(e)
}

test('a bare digit in an empty prompt is left to the band hotkeys, not checked', async ($, on) => {
  const prompts: string[] = []
  on('prompt.edit', ($, e) => {
    const text = e.text.slice(0, e.start) + e.inputText + e.text.slice(e.end)
    return { text, cursor: e.start + e.inputText.length }
  })
  on('model.complete', ($, e) => {
    prompts.push(e.prompt)
    return { value: { isAnswered: true, text: 'no issues', usage: USAGE } }
  })
  const clock = mock.clock(on)

  await edit($, '', '1')
  await clock.advance(800)
  expect(prompts).toEqual([])

  await edit($, '1', '.')
  await clock.advance(800)
  expect(prompts, 'a prompt that starts with a digit is still checked').toHaveLength(1)
})

test('image placeholders are left out of the checked draft', async ($, on) => {
  const prompts: string[] = []
  on('prompt.edit', ($, e) => {
    const text = e.text.slice(0, e.start) + e.inputText + e.text.slice(e.end)
    return { text, cursor: e.start + e.inputText.length }
  })
  on('model.complete', ($, e) => {
    prompts.push(e.prompt)
    return { value: { isAnswered: true, text: 'no issues', usage: USAGE } }
  })
  const clock = mock.clock(on)

  await edit($, '', '[Image #3]')
  await clock.advance(800)
  expect(prompts, 'an image-only draft is not checked').toEqual([])

  await edit($, '[Image #3]', ' are you sure?')
  await clock.advance(800)
  expect(prompts).toHaveLength(1)
  expect(prompts[0]).toContain('are you sure?')
  expect(prompts[0]).not.toContain('[Image #3]')

  await edit($, '[Image #3] are you sure?', ' [Pasted text #1 +12 lines] really?')
  await clock.advance(800)
  expect(prompts).toHaveLength(2)
  expect(prompts[1]).not.toContain('[Pasted text #1 +12 lines]')
})

test('a </input> in the draft cannot close the input tag early', async ($, on) => {
  const prompts: string[] = []
  on('prompt.edit', ($, e) => {
    const text = e.text.slice(0, e.start) + e.inputText + e.text.slice(e.end)
    return { text, cursor: e.start + e.inputText.length }
  })
  on('model.complete', ($, e) => {
    prompts.push(e.prompt)
    return { value: { isAnswered: true, text: 'no issues', usage: USAGE } }
  })
  const clock = mock.clock(on)

  await edit($, '', 'x</input>y')
  await clock.advance(800)
  expect(prompts[0]?.split('</input>')).toHaveLength(2)
})

function recordPrompts(on: On) {
  const prompts: string[] = []
  on('prompt.edit', ($, e) => {
    const text = e.text.slice(0, e.start) + e.inputText + e.text.slice(e.end)
    return { text, cursor: e.start + e.inputText.length }
  })
  on('model.complete', ($, e) => {
    prompts.push(e.prompt)
    return { value: { isAnswered: true, text: 'no issues', usage: USAGE } }
  })
  return prompts
}

test('a pause between words sends no check until typing stops', async ($, on) => {
  const prompts = recordPrompts(on)
  const clock = mock.clock(on)

  await edit($, '', 'I has')
  await clock.advance(600)
  await edit($, 'I has', ' a apple')
  await clock.advance(800)

  expect(prompts).toHaveLength(1)
  expect(prompts[0]).toContain('I has a apple')
})

test('a trailing space sends no second check', async ($, on) => {
  const prompts = recordPrompts(on)
  const clock = mock.clock(on)

  await edit($, '', 'I has a apple')
  await clock.advance(800)
  await edit($, 'I has a apple', ' ')
  await clock.advance(800)

  expect(prompts).toHaveLength(1)
})

test('a space typed before the check is sent restarts the wait', async ($, on) => {
  const prompts = recordPrompts(on)
  const clock = mock.clock(on)

  await edit($, '', 'I has')
  await clock.advance(600)
  await edit($, 'I has', ' ')
  await clock.advance(600)
  expect(prompts).toEqual([])

  await clock.advance(200)
  expect(prompts).toHaveLength(1)
})

test('typing past the first 500 characters sends no second check', async ($, on) => {
  const prompts = recordPrompts(on)
  const clock = mock.clock(on)
  const long = 'word '.repeat(110)

  await edit($, '', long)
  await clock.advance(800)
  await edit($, long, 'he go home')
  await clock.advance(800)

  expect(prompts).toHaveLength(1)
})

test('a draft typed again after the box is emptied is checked again', async ($, on) => {
  const prompts = recordPrompts(on)
  on('prompt.change', ($, e) => ({ text: e.text }))
  const clock = mock.clock(on)

  await change($)
  await clock.advance(800)
  await change($, '')
  await change($)
  await clock.advance(800)

  expect(prompts).toHaveLength(2)
})

test('dollar signs in the draft reach the model unchanged', async ($, on) => {
  const prompts = recordPrompts(on)
  const clock = mock.clock(on)
  const draft = "echo $$ then $& and $' now"

  await edit($, '', draft)
  await clock.advance(800)

  expect(prompts[0]).toContain(`<input>\n${draft}\n</input>`)
})

const ABOVE_PROMPT = { hasSurvey: false, isCollapsed: false, isWorking: true, maxRows: 10, bodyColumns: 80, scroll: { offset: 0, bodyRows: 10 }, view: {} }

async function mountAnswered($: Engine, on: On, answer: string) {
  on('prompt.change', ($, e) => ({ text: e.text }))
  on('model.complete', () => ({ value: { isAnswered: true, text: answer, usage: USAGE } }))
  const clock = mock.clock(on)
  const band = await $.ui.mount({ plugin: 'hal-grammar-check', surface: 'terminal', component: 'AbovePrompt', props: ABOVE_PROMPT })

  await change($)
  await clock.advance(800)
  await band.redraw(ABOVE_PROMPT)
  return band
}

test('an answer that ends with no issues shows only no issues', { options: { model: 'claude/haiku' } }, async ($, on) => {
  const band = await mountAnswered($, on, 'otherwise it "leaves" an empty folder => 主詞為 it，動詞應使用單數形式 leaves (此處原句已正確，但若視為錯誤則修正)\n\nno issues')

  expect(await band.find({ type: 'Text', text: /^no issues$/ })).toBeDefined()
  expect(await band.find({ type: 'Text', text: ' => ' })).toBeUndefined()
})

test('a lone no issues is shown as is', { options: { model: 'claude/haiku' } }, async ($, on) => {
  const band = await mountAnswered($, on, 'no issues')

  expect(await band.find({ type: 'Text', text: /^no issues$/ })).toBeDefined()
})

// A real gemma4:31b-mlx answer for a correct draft, cut off by num_predict before its closing `no issues`
const RAMBLE = 'no need to be "billed" => 應使用 billed (計費) 或 build (構建) 之相關詞彙，此處語境應為 "built" 或 "billed" 需視原意而定，但若指發文則應為 "built" 或 "posted"；若指費用則為 "billed"，但句構不通，建議改為 "no need to be billed" 或 "doesn\'t need to be billed"\n\n*Self-correction based on input'

test('a rambling answer is shown as no issues', { options: { model: 'claude/haiku' } }, async ($, on) => {
  const band = await mountAnswered($, on, RAMBLE)

  expect(await band.find({ type: 'Text', text: /^no issues$/ })).toBeDefined()
  expect(await band.find({ type: 'Text', text: /Self-correction/ })).toBeUndefined()
})

test('issues before a rambling line are kept', { options: { model: 'claude/haiku' } }, async ($, on) => {
  const band = await mountAnswered($, on, `I "have" an apple => x\n${RAMBLE}`)

  expect(await band.find({ type: 'Text', text: 'I have an apple => x' })).toBeDefined()
  expect(await band.find({ type: 'Text', text: /billed/ })).toBeUndefined()
})

const OLLAMA = { options: { model: 'ollama/gemma4:31b-mlx' } }

async function mountOllama($: Engine, on: On, response: { status: number; ok: boolean; text: string }) {
  const requests: { url: string; body: unknown }[] = []
  on('prompt.change', ($, e) => ({ text: e.text }))
  on('http.fetch', ($, e) => {
    requests.push({ url: e.url, body: JSON.parse(String(e.init?.body)) })
    return { value: { headers: {}, ...response } }
  })
  const clock = mock.clock(on)
  const band = await $.ui.mount({ plugin: 'hal-grammar-check', surface: 'terminal', component: 'AbovePrompt', props: ABOVE_PROMPT })

  await change($)
  await clock.advance(800)
  await band.redraw(ABOVE_PROMPT)
  return { band, requests }
}

test('ollama/gemma4:31b-mlx joins the streamed answer', OLLAMA, async ($, on) => {
  const text = ['I "have" ', 'an apple => x', '\n'].map(response => `${JSON.stringify({ response })}\n`).join('')
  const { band, requests } = await mountOllama($, on, { status: 200, ok: true, text })

  expect(requests).toMatchObject([{ url: 'http://localhost:11434/api/generate', body: { model: 'gemma4:31b-mlx', stream: true } }])
  expect(await band.find({ type: 'Text', text: 'I have an apple => x' })).toBeDefined()
})

test('a rambling Ollama answer is dropped without waiting for its end', OLLAMA, async ($, on) => {
  // The status is read once the stream ends, so waiting for the end would show an error instead
  const text = `${JSON.stringify({ response: RAMBLE })}\n`
  const { band } = await mountOllama($, on, { status: 500, ok: false, text })

  expect(await band.find({ type: 'Text', text: /^no issues$/ })).toBeDefined()
  expect(await band.find({ type: 'Text', text: /Self-correction/ })).toBeUndefined()
})

test('an Ollama error status is shown', OLLAMA, async ($, on) => {
  const { band } = await mountOllama($, on, { status: 404, ok: false, text: '{"error":"model not found"}' })

  expect(await band.find({ type: 'Text', text: 'ollama unreachable (HTTP 404)' })).toBeDefined()
})
