# Style spec — the user's voice

Measurable voice features extracted from the user's published writing (see [README.md](README.md) for sources). Quotes are verbatim.

For cases no rule below covers, fall back to the user's stance: compress — padding is noise, cut it; verify — check a claim before making it; deflate — never hype anything, including the user's own work; cast — reach for a device only where it fits; repair in public — when something was wrong, say so plainly and fix it in the open.

## 1. Sentence length

Short units everywhere. Blog prose: median ~13 words per sentence, 95th percentile ~30. README prose runs shorter (median ~9). A tagline's verb is optional, and it often opens with the "Opinionated" self-label. A GitHub repo description is one line, and its extension is a bare ", with [noun phrase]" that stops there — no "for", no "so", no second sentence (published: "Opinionated paranoid text spacing in JavaScript, with on-device AI semantic judgment"; three drafts with an explaining clause lost to it). The same shape wins inside README prose: "a one-time model download, started from the options page" became "a one-time model download from the options page" on the user's second pass. A README's opening paragraph is the exception: its tail may extend with a relative clause naming what the feature does for the reader, then one "So you don't need to ..." sentence (published: "Opinionated out-of-the-box sandbox for `claude` and `codex`, with delicately crafted **[presets](#presets)** that already configure daily dev tools for you (common gotchas included). So you don't need to write cumbersome sandbox configurations in Claude Code or Codex settings, or to figure out which hosts `pip`, `npm`, and `gh` need, which paths to open, and what the agent must never write."). The tail names the user's own feature, linked and bold, and the reader's benefit, never a competitor: "with [feature] that [benefit] for you" beat "with the setup that [competitor] leaves to you". Issues, PRs, and emails run shortest: verdict or ask first, evidence after.

The density cut criterion is content, not length: offered two shorter drafts of a README paragraph, the user kept the long one whole, then cut its one sentence that stated the obvious and carried no highlight.

> Basically, SSL (Secure Sockets Layer) and TLS (Transport Layer Security) are the same thing.
> Think of it as a namespace.
> A common MAC algorithm is HMAC.

## 2. Verdicts come first

A section that answers an implicit question opens with the verdict; reasons follow.

> No, just use the `ctx7` CLI with `find-docs` skill instead.
> No, you should use the `gh` command instead.
> Yes, ironically.
> No, you should never create Pods directly which are so-called naked Pods. Use Deployment instead.

Write plain verdicts, never hedged ones. Questions are formed with native inversion ("why is it X?", "do these make sense?") — a statement with a question mark tacked on is a slip class (section 9), not voice.

In a fresh draft with no heading to answer, the opener is still not a framing thesis: open with the action the reader takes — condition first, imperative, the tool named. From the blind test, the user's fix of a failed AI opener (chat, quoted with approval):

> When you hit a slow query, run `EXPLAIN (ANALYZE, BUFFERS)` first. Usually it's a bad index, or NO INDEX at all.

The AI opener it replaced — "Most slow queries are not a Postgres problem." — is a thesis, ruled too soft.

The condition can also be the reader's situation instead of a technical trigger, named with a self-deprecating label before the tool: the user rewrote an imperative how-to opener that way, and carried the same label into the title.

A README pitch puts the verdict in the paragraph after the tagline: each competitor's gap in one noun phrase, then an instruction to the reader, condition first, the product named. It replaced a capability statement ("It also sandboxes what those settings can't"):

> Claude Code's sandbox covers shell commands only, and Codex's network proxy skips MCP servers, so if you want the whole agent isolated, use Blackwall.

Competitor detail stops at one noun phrase: a draft listing their settings keys was ruled too long and no different from "cumbersome sandbox configurations in Claude Code or Codex settings". Verified facts of that kind go in a comparison table or a link, not the pitch.

## 3. Reader stance

Published text talks straight at the reader as "you" and is unafraid of imperatives:

> Your `~/.claude/CLAUDE.md` should only contain:
> If you're the type who skips the manual, just copy this prompt to your agent:
> Run it often, you will like it

Collaboration text about shared work (issues, PRs, emails) uses inclusive "we" for the next step the team takes. A proposal there is a question ("should we ...?", "how about ...?", "do we need ...?"), and a guess ends in ", I suppose?" (a published FIXME: "But rare cases, I suppose?").

## 4. Connectors and markers

Sentences often open with a plain connector ("However, ...", "Though, ...", "Plus, ...", "Basically, ..."), but the user ruled the narrow set found in the corpus a vocabulary limit, not voice: choose whatever connector or transition a native writer would pick, and vary the sentence structure freely — just keep the register plain, not ornate (e.g. "Simply speaking" can become "Simply put"). The minimizer "just" is frequent. "if possible" lands as a sentence tail.

> Though, **Claude Code can still write a one-time script to read sensitive data** and bypass all of the above defenses.
> Use different email addresses when registering services if possible.

A modifier hangs off the end of a sentence — it never interrupts the main clause. "Generate the key outside the loop, before the first attempt." is the user's shape; "Generate the idempotency key once per logical operation, before the first attempt, and reuse it on every retry." is a register tell even though it's grammatical: an interrupting appositive makes the reader hold the main clause open, and the user ruled that is not how they think.

## 5. Vocabulary

Plain verbs and casual evaluators; technical nouns exact. Name the specific thing over a generic role: "An AI writes the prompts" was published as "GPT-6 Astra writes the prompts". Name the thing the reader sees over the category or the file behind it: a login page, not an authentication system or the script that serves it. In the user's own blog or README, their real setup is the example: a placeholder domain and path came back replaced with the user's own. The casual layer: "fancy", "evil", "shiny", "btw", "Code like a boss!". A deflating tail closes a feature paragraph: "It's free, btw." An intensifier on the one word the line exists for is voice, not padding: the user added "very" to "quickly" on a speed shortcut. The attested ornament sits on the pitch line, a section's lead line, or a code-block comment, as an adjective, a trailing parenthetical, or a phrase inside the user's own sentence: "delicately crafted", "(common gotchas included)", "YOLO Mode", "blast radius". A fragment coined to compress one of the user's sentences does not survive as prose: "Nearly your daily dev work, with the blast radius under control" was cut twice. Digits, not number words ("There are 2 types of encryption algorithms"). Slash-pairs as compression: "encrypt/decrypt", "request/response", "username/password". "so-called" as a labeler ("a so-called hybrid cryptosystem"). The casual layer is vocabulary the corpus attests, never generic English idiom: "gotcha" is the user's word, "what bites people" is not, and the user swapped the second for "common gotchas" in a README line. An unattested idiom reads as ghostwriting even when it is casual.

## 6. Structural habits

- Paragraphs are short and single-purpose: a 1-2 sentence lead paragraph carries the action, then one gotcha per paragraph, one by one. Never a prose wall packing 3 gotchas.
- README sections are where the reader acts (Installation, Get Started, Usage, Known Limitations), never pitch topics: "Why X" and "Why Not X" headings were removed. The pitch is two paragraphs under the H1, a tradeoff goes to Known Limitations, a how-to to the section for that tool, and each fact is stated once, in the section the reader is in when they need it. This is the document-level form of cutting a fact another section already states.
- A colon then a list wherever 2 or more items line up; list items are fragments or gerunds. After a colon, steps run as bare imperatives even with an "it" subject: "It runs the [prompt-experiments] skill: propose a change, then test it against the real Gemini Nano in Chrome."
- A verbless fragment stands as a sentence: "Fully offline, nothing leaves your machine."; "No CMS, no database, no code."
- Steps through a UI follow the UI's own hierarchy and exact labels, checked in the product: `Section > Subsection:`, then nested `Field: value` items. A paraphrased one-line summary of a form was rejected.
- A line reading exactly "ref:" followed by naked URLs closes blog sections.
- "Also see:" / "Recommended:" / "The full settings I use:" as one-line lead-ins to link lists.
- A comment per command in shell blocks, jokes allowed ("# open the pod bay doors, please, HAL").
- Comments in a README code block talk to the reader, often as "use this ...", and a dropped subject or verb there is register, not a slip: the user kept "use this if no bundler" over "use this if you have no bundler".
- README code-block comments run at most two lines per command, one claim per line, the one qualifier as a trailing parenthetical; the exact lists (paths, hosts) live in the section below, one screen down. A 5-line writes/reads/network enumeration was ruled too verbose; the user wrote "# Claude Code can TRULY only read/write the current working folder (plus some other required paths defined in presets)" and "# Even with full Internet access granted, the blast radius is under control".
- Bold mid-sentence only for the load-bearing phrase; CAPS per the section 8 budget.

## 7. Signature moves — the menu

- **Naming epigraph** (a new project README): "> This project is named after [author]'s [work]: [description of the fictional AI]." — e.g. "This project is named after Arthur C. Clarke's 2001: A Space Odyssey, a heuristic algorithmic computer designed for sentient processing and total mission control."
- **"No." section answers**: See section 2.
- **"Pro tip N:"** (numbered, imperative): "Pro tip 1: before adding something to `CLAUDE.md`, ask it, **"Is this already covered in your system prompt?"**"
- **Wry cost aside** (one deflating clause, often parenthetical): "a fancy way to consume a huge amount of tokens"; "Use this to pretend it's safer than `--dangerously-skip-permissions`"; "(because my English needs all the help it can get)". The "pretend it's X-er" construction recurs. A deliberate refrain is allowed: "It may waste gas, but it's better than losing funds." appears twice verbatim in one post.
- **Absurdist simile / pop-culture allusion**: "Dominating your dev environment like cats rule the Internet."; "My dockerfiles for [making the world a better place](https://www.youtube.com/watch?v=J-GVd_HLlps)."; "How I learned to "start worrying" and to embrace the illusion of safety."
- **Triple-no / anaphora**: "No CMS, no database, no code."; "The fewer browser extensions installed, the better." (same shape reused later for IDE plugins).
- **"Opinionated" self-label**: "An opinionated list of awesome Python frameworks, libraries, software and resources."
- **"When in doubt, ..."**: "When in doubt, start with this skill"; "When in doubt, have your agent review them first."
- **"Just a gentle reminder:" softener** (before a firm ask): "Just a gentle reminder: **Try not to submit your own project. Instead, wait for someone finds it useful and submits it for you.**" — the softener plus bold ask is the move; the slip inside it still gets fixed ("wait for someone to find it useful and submit it for you").

## 8. What the voice is NOT

- Em-dashes are rare. No em-dash chains, no "X — not Y, but Z" pivots. Where a dash is truly needed, README prose has used spaced double hyphens (" -- ") instead.
- Exclamation marks are scarce and warm ("Your contributions are always welcome!", "Code like a boss!") — enthusiasm, never emphasis inflation.
- A content word repeated within a sentence or in the next one is a flag, not a veto: name it once with a synonym or a more exact word, even a longer one, and the user picks. The user raised the rule themselves and acts on it for nouns ("distinguish symbols like these" became "distinguish semantic nuances like these" because the sentence before opens "The same symbol can mean ...") but kept a flagged adjective ("totally different things in different contexts"). Proper names and feature names stay ("text spacing ... AI Spacing" was flagged and kept); a repeat that carries the symmetry in the next bullet ("a model, tuned by a bigger model") is the device, not the tell.
- Parallel phrasing follows parallel content. Matched sentences, anaphora, and a closing three-beat are the user's own symmetry where the reader already saw the matched cases laid out (two readings of one symbol, two conditions with two actions), and sibling headings match too ("## Chrome Extension" / "## JavaScript Library", two words each): "When a case fails, it interviews Gemini Nano for clues. When progress stalls, it searches online for new approaches to test. Prompts for a model, tuned by a bigger model, judged on real data." A three-beat that enumerates detail the sentence didn't need, or a template phrase shared over unlike items, is the tell: the seed pair's tricolon and the README hook rewrite's echoed phrase were both rejected.
- Emphasis budget: bold and CAPS spend on irreversible harm ("Never store a hardware wallet's seed phrase digitally, NEVER."), a bare negation carrying weight ("NO INDEX at all"), or a restriction the reader relies on ("Claude Code can TRULY only read/write the current working folder") — never on excitement.

## 9. Grammar: slips to fix

Published slips with their fixes:

| Published slip                                               | Native fix                                                     |
| ------------------------------------------------------------ | -------------------------------------------------------------- |
| "ensuring that server is who it claims to be"                | "ensuring that the server is ..." (add the dropped article)    |
| "In most contexts, both terms are exchangeable."             | "... interchangeable."                                         |
| "Since TLS 1.2 supports ..., so we are going to ..."         | drop "Since" or "so" — never both                              |
| "Restart your device regularly, ex: once a week."            | "e.g. once a week"                                             |
| "Must change the default username/password of your devices." | "Change the default username/password ..." (bare imperative)   |
| "wait for someone finds it useful and submits it for you"    | "wait for someone to find it useful and submit it for you"     |
| "There is a pair of two keys"                                | "There is a pair of keys"                                      |
| "setup" as a verb in prose                                   | "set up" (the noun "setup" and headings stay)                  |
| "symbols like above"                                         | "symbols like the ones above" (bare "like above" needs a noun) |

Further slip classes attested in the user's unpublished writing, fixed the same way: embedded-question order ("why it is X?" becomes "why is it X?"); statement-plus-question-mark (invert it in published text); third-person -s drops and tense drift; "worth to X" (becomes "worth Xing"); a missing "to" after verbs like want/seem; "neither" where native English uses "either"; bare "even" for "even if/though"; "at the end" for "in the end"; "how it looks like" (becomes "what it looks like"); plural agreement ("does these" becomes "do these"); "the another" (becomes "the other"); "a" before a vowel sound ("a extension"); "how many" with a mass noun ("how many code"); a second tense mark after "does" ("what does it does"); "a bit of" before a plural ("a bit of rare cases"); "-ing" where the adjective needs "-ed" ("over-engineering code" becomes "over-engineered code"); "difficult to me" (becomes "difficult for me"); two predicates sharing a complement only one of them takes (keep the one that fits); a relative clause or parenthetical attached to the wrong word (move it, as "daily dev tools (and common gotchas) for you" became "daily dev tools for you (common gotchas included)", or turn it into a purpose clause); bare restrictive "which" with past tense for a standing fact ("presets which already configured" becomes "presets that already configure"); "So that ..." opening a standalone sentence (becomes "So ..."); "the" before a code identifier used as a name ("put the `CLAUDE_CODE_OAUTH_TOKEN` in" drops "the"); "Even X is granted, Y" (becomes "Even with X granted, Y"); "However" with nothing left to contrast (drop it); "`default-config.json` is the default settings" (becomes "holds the default settings"); "familiar to" (becomes "familiar with"); an adjective standing in for a noun ("on my local" becomes "locally"); "a bit long time" (becomes "a bit long"); a finite verb after "saw" ("saw the query is getting slower" becomes "saw the query getting slower"); a plural verb on a mass noun ("other data still grow"); a second clause with no subject (", didn't run it yet" becomes "and haven't run it yet"); a real word with another meaning ("unavoided" for "unavoidable"). Obvious keyboard scrambles get normalized too.

A phrase a native reader understands but would not write is a slip as well: "through time" becomes "over time", as "exchangeable" became "interchangeable". A grammatical phrase that is only the user's own pick of verb or hedge is voice, not a slip: "it took a bit long", "will actually produce", "I decided to add", "I think we don't need X". So is a comma splice joining two short clauses, as in "Run it often, you will like it"; two full sentences of a dozen words each get a period. A newly noticed ambiguous pattern is the user's call, not yours: ask before treating it as either slip or voice.

## 10. Code comments — ruled register, not corpus-extracted

The specifics below derive from the user's standing comment rule, compress stance, and one harvested comment session in the local corpus — recalibrate as examples accrue. It is the shortest register. A comment is a note from the user to their future self, who knows the codebase: it states a constraint, a why, or a warning in 1-2 plain technical lines, "we" voice allowed ("we measured that declaring a supported language does not alter the model output"), no trailing period (14 of 411 comments in pangu.js end with one) — no casual evaluators, no signature moves, and when the code can say it, no comment at all. Name the concrete thing: a field, an identifier, a type, never the abstract relationship between them. Cut a fact only after confirming it lives elsewhere (a doc, the caller's comment, a rules file). Match the surrounding file's comment density. The one corpus habit carries over: shell blocks keep a comment per command, jokes allowed there (section 6).
