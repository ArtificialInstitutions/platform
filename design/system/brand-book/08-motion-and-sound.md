# Motion and sound

## Timing

| Name | Time | Used for |
| --- | --- | --- |
| Instant | 80 ms | A press, a tick of the year |
| Quick | 160 ms | Hover, focus, a fade in the quiet volume |
| Base | 240 ms | A panel sliding in |
| Slow | 480 ms | The bar of the year clock; a block changing size |
| Scene | 900 to 1,500 ms | The camera moving to a country |
| Light | 2 to 3 s | The day turning in a crisis |

Movement starts fast and settles: cubic-bezier(0.2, 0.8, 0.2, 1). Nothing bounces, wobbles or overshoots.

## The stamp

A decision is the brand's signature movement. The seal drops in 120 ms, lands with no bounce, and its ring draws itself arc by arc for 200 ms. Then the sentence appears. In the loud volume the picture may shake by 2px, once. A stamp is never repeated for effect.

## The ball

The gold ball moves along a line, never through the air: along the bar of the year clock as the years pass, at the pace of the bar. It does not pulse, blink or glow.

## Rules

- **One movement at a time.** While an event plays, panels do not animate.
- **Movement shows cause.** A panel comes from the side of the thing it describes. The camera moves to a country before its event plays.
- **Text does not move while it is read.**
- **The quiet volume only fades.**
- **Reduced motion:** when a person asks their system for less motion, every movement becomes a cut or a fade of at most 160 ms, the camera jumps, and events are shown as their first and last picture with the account beside them.

## Sound

- A low room tone, almost silence.
- Model sounds, soft: a stamp landing, paper, distant engines, a crowd as a murmur.
- A crisis lowers the tone; it does not add alarm sirens.
- No music under text that is read. No jingles on results.
- Everything said by sound is also said on screen.
