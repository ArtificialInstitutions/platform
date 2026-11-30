A button starts an action. One primary button per view.

- **You provide:** a label of one to three words that names the action ("Watch the world", not "OK"). Upper case comes from the style.
- **Primary** (`ai-button`): a plate in `text` with the label in `ground`, the corner cut by `cut-m`, and the gold ball before the label (`ball-on-text`). The one thing to do next. On hover the whole plate turns gold.
- **Quiet** (`ai-button--quiet`): a 2px outline in `text`, no ball. Everything else.
- **Gold** (`ai-button--gold`): `accent` with `on-accent`. Only the main action of a title card in the loud volume, and never beside another gold thing.
- **Large** (`ai-button--large`): only the main action of a title card.
- Height is `control-m` (44px) so it can be touched. Never smaller on a phone.
- Use a real `<button>` or `<a>`. The focus ring is 2px `focus`, 2px away.
