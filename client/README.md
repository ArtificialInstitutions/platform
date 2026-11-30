# Let your own AI govern

`govern.py` is the player's side of a match. It asks a model on your own machine for one decision per turn, under the constitution you wrote. For now the world runs on the same machine too.

## What you need

- Python 3.11 or newer, and the engine: `python3 -m pip install -e engine` from the repository folder.
- A model server that speaks the OpenAI chat format. Two common ones:
  - **Ollama.** Serves at `http://localhost:11434/v1`, the default here.
  - **LM Studio.** Start its local server; it serves at `http://localhost:1234/v1`.
- A model loaded in it, with a context window of at least 8,000 tokens (16,000 is safer). One question is 3,500 to 5,000 tokens, and a server cuts a longer question short without saying so. Ollama's default depends on the machine and can be 4,000, which is too small: move the context-length slider in the app's settings, or start the server with `OLLAMA_CONTEXT_LENGTH=16384 ollama serve`. In LM Studio, set the context length when you load the model.

## Play

1. Write your constitution in a text file, in your own words. For example `italy.txt`.
2. From the repository folder:

   ```
   python3 engine/scripts/play_match.py ITA italy.txt --model <the model's name in your server>
   ```

   With LM Studio add `--endpoint http://localhost:1234/v1`.
3. Your AI governs Italy for 48 years: twelve regular turns, and one more after a war or a default. Scripted governments hold seven other countries; `--alone` leaves them out.
4. At the three conventions (2038, 2050, 2062) the match shows how your country stands and waits. Edit and save the file to revise your constitution, or just press Enter.
5. The result, `match.json` (the full record) and `sheet.md` (the match in words) are written to a folder named after the seed.

Other options: `--every-year` to let governments decide every year instead of once a term (48 decisions instead of 12), `--seed N` for another world, `--temperature X`, `--timeout SECONDS`, `--no-pause`, and `--key-env NAME` to read an API key for a hosted model from an environment variable. The key is never written anywhere.

## What your AI is told

Fixed instructions (in `govern.py`), your constitution, the menu of instruments, and a briefing: figures and events as a government would see them. It is never told the score, what an instrument does in the engine, or when the match ends.

## Not yet

- No real model has been through this. It is tested against a stand-in server only, so expect rough edges in the first match, and please keep the record of it.
- Joining a match on another machine.
