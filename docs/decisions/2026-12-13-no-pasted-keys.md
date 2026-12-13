# No API key is typed on the site: OpenRouter sign-in, local models first, security headers

- Date: 2026-12-13
- Decided by: the owner, in the project chat ("Yes" to a full security pass, after "Security must be on top")
- Replaces: the "own key" path of decision 2026-12-11-play-in-the-browser (OpenAI, Anthropic, Google Gemini and OpenRouter keys pasted into `/play/`)

The launch post on r/LocalLLaMA was held as spam by a moderator who read `/play/` as a page that collects API keys. Even with the key sent only to its provider, a stranger cannot check that, and a pasted paid key can leak through a bad update or a browser extension, at the player's cost.

What changes:
- `/play/` offers AIs on the player's own computer or network first (LM Studio, Ollama, any OpenAI-compatible server), then **OpenRouter**, reached only through OpenRouter's own sign-in (OAuth with PKCE). The player approves on openrouter.ai, sets the spending limit there (2 US dollars suggested) and the key's life (one day suggested). The key OpenRouter makes is kept in the tab's memory only, sent only to OpenRouter, never stored, never sent to the project.
- The OpenAI, Anthropic and Google Gemini key fields are gone. Their models are reached through OpenRouter.
- "Other server" can still take a key, for a model server that asks for one, but `ai.js` sends it only to an address on the player's own computer or network. A hosted service at a typed address gets no key: the page points to OpenRouter.
- Keys stored by earlier versions of the page (`ai-play/key/*` in the browser's storage) are deleted when the page opens.
- `?server=` on `/play/` may point only at a test server on the player's own computer or network.
- Every page gets security headers (`launch/site/build.mjs` writes `dist/_headers`): a content security policy that runs only the site's own scripts, no framing by other sites, no sniffing, a strict referrer policy.

Why: the owner, 13 December 2026: "Security must be on top."
