# The world model

How the world of a match is drawn. These are rules for whoever builds it; the pictures come with the world studies.

## What it is

One world, seen from far and from near. It looks like the visualisation of a newly planned district: realistic light, clean and detailed shapes, and plainly a model, not a photograph.

- **Drawn from map data, never from a satellite picture.** Coasts, borders and relief are computed, so nothing goes soft when the camera comes close.
- **Country level.** The unit is the country. There are no cities to zoom into.
- **One setting.** Choosing a country moves the camera closer. The viewer never lands in a different room.
- **Detailed.** Relief, coasts, rivers, the texture of land. Not flat colour.

## Light

- Daylight by default: `scene-sun` on the land, `scene-sky-zenith` to `scene-sky-horizon` above, shadows tinted with `scene-shade`.
- In a crisis the light itself turns towards `scene-crisis-sky` and `scene-crisis-sun`, over two to three seconds, and turns back when the crisis ends.
- Never night as a default, and never a dark room with a lit object.

## Colour of the world

- Land in natural tones on a base of `scene-land`. Countries in the match are in full colour; the rest are pale.
- A country's state shows on the country: it brightens and builds when it does well, greys and empties when it does not.
- Plates over the world are `slate`, solid, with light type and one gold thing for what matters now.

## Not allowed

- A globe from a photograph.
- Glowing lines, arcs between countries, pulsing rings, dots for people.
- Labels floating over every country. A name appears when a country is chosen or acts.
- A dark background.
