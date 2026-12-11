# The site and the match screen's console take "Warning yellow": the emblem's slate and silver, and one signal yellow

- Date: 2026-12-11
- Decided by: the owner, on a decision card in the thread "Rework the game's colours and nation markers"
- Replaces: the colours and number tubes of decision 195 ("Bunker, 3 a.m."). The map, the atlas inks and the flags of decision 198 stay.

Every page of the site (homepage, Background, privacy, 404, `/play/`) and the console around the board (match screen, swearing-in, the at-home start page) use one look, set in `launch/site/home/site.css` and at the top of each board page:

- Slate and silver from the Janus emblem for grounds, plates and text. No bakelite brown, no ivory.
- One signal yellow, `#ffd21a`, the emblem's gold eye pushed to the yellow of a radiation sign, for the one control to press and for numbers. Nothing else is yellow.
- Numbers in Saira SemiBold, the emblem's own lettering, instead of glowing Nixie tubes. Titles in Michroma, what an AI says in Spectral italic, reading text in Instrument Sans.
- Flat, square-cornered buttons; no bevels, glows or screws.
- Severity colours (blue, amber, red, white) stay on lines and marks only.

Three palettes were drawn on the real homepage and board (A warning yellow, B reactor blue, C steel with one red button); the owner picked A. Pictures: project files `wargame-board/colours/site/`.

Why: the owner, about the bunker look: "I don't like the orange, it just feels too old. We want something modern, cyber attacks, nuclear shit... We want it to be blended with our logo as well."
