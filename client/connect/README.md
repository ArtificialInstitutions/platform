# The connection check

`index.html` answers one question: can a page in a browser talk straight to the AI on the same machine? It is the test of the first way to connect an AI in `docs/specs/website.md`. It is one file, loads nothing from the internet, and sends nothing anywhere but to the model server on the machine it is opened on.

The local app serves it at `http://127.0.0.1:8765/connect`. That tests half of the question: whether the model server lets a page in. The other half, whether a browser lets a page *from the internet* reach the machine, needs the page on a web address that starts with `https`.

## Putting it on a free address (decision 144)

On github.com, signed in:

1. Top right, **+**, **New repository**. Name: `connect-check`. Choose **Public**. **Create repository**.
2. On the next page, the link **uploading an existing file**. Drag `index.html` from this folder into the page. **Commit changes**.
3. **Settings** (of that repository), **Pages** in the left column. Under "Branch" choose `main`, leave `/ (root)`, **Save**.
4. After about a minute the same page shows the address, of the form `https://<your account>.github.io/connect-check/`.

## The test

With LM Studio's local server running and a model loaded:

1. Open the address in Chrome. If the browser asks whether the page may reach apps or devices on this machine or network, allow it. Do what the page says, ask the test question, press **Copy the result**.
2. The same in Safari and in Firefox.
3. Paste the three results to the main session.

Nothing on the page says what the project is, and the address is known only to whoever is given it.
