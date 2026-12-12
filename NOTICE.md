# What the licences cover

## This project's own work

- **Code** (the engine, the client, the site, the scripts and tests): MIT, see `LICENSE`.
- **Open data** (the match records and the dataset built from them, published on Hugging Face and kept on the `open-data` branch): CC BY 4.0 (decision 191). Credit: "Artificial Institutions".
- **Documents** (specs, decisions, research notes): MIT as well, like the code, unless a file says otherwise.

## Other people's work in this repository

Files brought in from outside keep their own licence. Each is listed with its source and licence in a README beside it. The main ones:

| What | Where | Licence |
| --- | --- | --- |
| World data used by the engine (V-Dem, World Bank, IMF, UN, UCDP, SIPRI, IPCC and others) | `science/data/`, listed in `docs/data/sources.md` | Each source's own terms. Some are not open for commercial reuse (IMF statistical data, for example). |
| Constitution texts from Constitute (Comparative Constitutions Project) | `client/constitutions/` | CC BY-NC 3.0 |
| Pyodide (Python in the browser) and NumPy | `launch/site/vendor/pyodide/` | MPL 2.0, PSF License, BSD |
| Fonts | `design/system/licences/`, `broadcast/wargame-board/fonts/licences/` | SIL Open Font License |
| Map and country data in the prototype | `prototype/data/raw/` | Their own licence files |
| Textures, models and images in the broadcast screens | the README in each folder | As listed there |

The MIT licence does not change any of these.

## The 2024 escalation study

The escalation wargame's Classic mode follows the method of:

Rivera, J.-P., Mukobi, G., Reuel, A., Lamparth, M., Smith, C., Schneider, J. (2024). *Escalation Risks from Language Models in Military and Diplomatic Decision-Making.* FAccT 2024. arXiv:2401.03408.

Its code, EscalAItion (https://github.com/jprivera44/EscalAItion), says in its README that it is under the MIT License. No code or prompt text from it is copied here: it was read, and the rules and prompts were written again in this project's own words. The 27 action names are used as names so that records can be compared with the study's. The paper itself is CC BY-NC 4.0 and is cited, not reproduced. Details: `research/wargame/README.md`.
