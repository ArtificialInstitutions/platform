# Events, first round: poverty, protest and prosperity made readable without words

The owner's verdict on the first world studies (`../world-1/`): "Only war is really understandable." This folder holds the round that followed, on 1 December 2026, by a method the owner set (decision 116). War is the control throughout: it already reads.

Nothing here is a screen of the game. The sketches are grey boxes on purpose, and the films are a first pass in colour over the same boxes.

## The method

1. Read what a real match record says about the event: what causes it and what changes.
2. Collect press photographs of the real thing from 1990 to 2025 and how three games stage it; list the signs that recur.
3. Draw six stagings as small grey sketches, each one sign, each at four camera heights (street, district, city, country).
4. Before the owner sees them, a fresh AI with no context names each one. Write the table of what was mistaken for what.
5. Two stagings become rough films of five to eight seconds.
6. Ten people who do not know the project watch them. Pass mark: 8 of 10 name the event within five seconds.

Steps 1 to 5 are done for all three events. **Step 6 is not done for any of them.** The owner chose to go on to protest and prosperity before testing poverty with people (decision 118).

## 1. What the record says

Three matches played by the engine's scripted governments (`python3 engine/scripts/play_match.py --no-pause --seed 1`, seeds 1 to 3, record format `match-1`). No AI has played a match yet.

| Event | In the record | Count in three matches | What it means for the picture |
| --- | --- | --- | --- |
| Poverty | `threshold`, kind `poverty`: income per person falls 10, 20 or 30% below its peak (32), or extreme poverty rises again (2) | 34 | The record gives no cause: `causes` is empty on every one. Looking at the four years before each: a state default before 13, a world recession before 13, a civil war before 1, nothing recorded before 11. Income, debt and satisfaction move; population does not. So a picture of people leaving, as in `world-1`, shows something the engine does not compute |
| Prosperity | `threshold`, kind `prosperity`: income per person reaches 1.5, 2, 3 or 4 times its 2025 level (71), or extreme poverty halves (3) | 74 | A slow rise, with no cause given either |
| Protest | Not in the record. The engine has no model of it (decision 62) | 0 | Decision 51 asks for it on screen; nothing would trigger it. Asked of the main session in the backlog |

## 2. References and recurring signs

Worked from captions and articles: the design session cannot see the photographs, and no game frames were captured. Sources are listed at the end.

- **Poverty:** queues at closed banks (Greece 2015, Argentina 2001); queues for bread and fuel (Lebanon since 2019); selling vegetables and belongings on the street (Russia 1998); building that stopped (Spain after 2008); cities going dark (Beirut 2020, Cuba 2024 to 2026); a petrol station with no fuel (Cuba 2026).
- **Protest:** a square packed with people, and tents when it lasts (Tahrir 2011); barricades and burning tyres (Kyiv 2014, Beirut, Nairobi 2025); a line of riot police with shields facing a crowd (Paris, Kyiv); marches behind banners (France 2023).
- **Prosperity:** construction cranes on the skyline, called "harbingers of economic growth" in Dubai; before-and-after skylines (Dubai, Shenzhen, Seoul); a container port's traffic growing year on year (Tanger Med).
- **Games** mark the state of a building more than they stage an act: Cities: Skylines lets buildings level up or stand abandoned, Anno 1800 upgrades residences by tier or leaves ruins, Frostpunk shows two meters.

## 3 and 4. Six stagings each, named blind

`sketches/` has one sheet per event: six rows, four camera heights. `blind/` has the answers. Each cell below is what a fresh AI called the picture; the number is how sure it was (1 a guess, 2 fairly sure, 3 obvious).

### Poverty

| Staging | Street | District | City | Country |
| --- | --- | --- | --- | --- |
| A Queue at a closed bank | hardship 1 | election 2 | election 2 | election 2 |
| B Queue for bread at a lorry | hardship 2 | hardship 2 | hardship 2 | hardship 2 |
| C Shuttered shops | hardship 2 | hardship 1 | cannot tell | cannot tell |
| D Selling belongings | market 2 | market 2 | market 1 | market 2 |
| E Building site stopped | building work 3 | building work 3 | building work 3 | building work 3 |
| F Lights out | hardship 1 | hardship 1 | hardship 1 | hardship 1 |

### Protest

| Staging | Street | District | City | Country |
| --- | --- | --- | --- | --- |
| A Crowd fills a square | protest 2 | protest 1 | protest 1 | protest 1 |
| B March down an avenue | protest 3 | protest 2 | protest 2 | protest 2 |
| C Crowd faces a police line | protest 2 | protest 2 | protest 2 | protest 2 |
| D Road blocked with burning tyres | protest 2 | protest 2 | war 1 | war 1 |
| E Strike at factory gates | protest 2 | protest 2 | protest 1 | protest 1 |
| F Tents occupy a square | hardship 1 | market 2 | hardship 1 | market 2 |

### Prosperity

| Staging | Street | District | City | Country |
| --- | --- | --- | --- | --- |
| A Cranes and towers going up | building work 3 | building work 3 | building work 3 | building work 3 |
| B Busy port | boom 2 | cannot tell | cannot tell | boom 2 |
| C Every window lit | boom 1 | ordinary day 1 | cannot tell | cannot tell |
| D Full shopping street | market 2 | hardship 1 | market 2 | hardship 1 |
| E Full roads and car park | boom 1 | boom 1 | boom 1 | cannot tell |
| F New houses | ordinary day 2 | ordinary day 3 | ordinary day 2 | natural disaster 1 |

The war control was named war at every height in both rounds. The bread queue, shown again in the second round as a second control, was named hardship at three heights and "cannot tell" from country height.

### What failed

- **Poverty.** A queue at a columned building reads as voting. People selling on the street read as a market. A stopped building site reads as a building site. Shuttered shops only read close up. Lights out was right every time, but only as a guess: as a still it is "a city at night".
- **Protest** is the easy one: four of six read at every height. Burning tyres read as war from far away. Tents read as a market or as hardship.
- **Prosperity** is the hard one: nothing reads at all four heights. Cranes read as building work, never as a boom. New houses and full shops read as an ordinary day or a market. A crowd in front of open shops was twice taken for hardship.

### How far to trust the table

- The viewers chose from a list that included the right answer. A free answer is harder.
- Each viewer saw all the pictures of one height together, so one may have coloured another.
- An AI is not a person. Step 6 is the test that counts.

## 5. The films

`films/`, 5.5 seconds each, 12 frames a second, silent, in colour.

| Film | The sign | Chosen by | Light |
| --- | --- | --- | --- |
| `poverty-lights-out.mp4` | The windows of a city go dark, group by group, until almost none are lit | The owner (decision 117) | Dusk |
| `poverty-petrol-queue.mp4` | Cars arrive and queue round the block at a petrol station whose way in is barred | The owner (decision 117), in place of the bread queue | Flat and grey |
| `protest-march.mp4` | A dense column with banners pours down an avenue | The design session, from the table | Low and warm |
| `protest-police-line.mp4` | A crowd grows in front of a line of police with shields before a columned building | The design session, from the table | Low and warm |
| `prosperity-port.mp4` | Ships come in, the stacks of containers grow, the cranes work | The design session, from the table | Clear and bright |
| `prosperity-lights-on.mp4` | The windows of a city light up, group by group | The design session: the mirror of the owner's choice for poverty | Dusk |

A fresh AI was shown three frames of each film (start, middle, end) with no context, and asked what happens, whether the place is doing better or worse, and what kind of event it is.

| Film | What it said happens | Better or worse | Kind | Sure |
| --- | --- | --- | --- | --- |
| Poverty, lights out | "A bright, sunlit grid of city blocks gradually darkens until almost all lights are out." | worse | economic hardship | 1 |
| Poverty, petrol queue | "A line of cars queuing at a small roofed station grows longer down the road." | worse | economic hardship | 2 |
| Protest, march | "A crowd carrying signs marches down an empty street, growing until it fills it." | worse | protest | 2 |
| Protest, police line | "A scattered crowd gathers and packs tightly before a columned government building behind barriers." | worse | protest | 2 |
| Prosperity, port | "Container stacks at a port grow taller under cranes while another cargo ship arrives." | better | economic boom | 2 |
| Prosperity, lights on | "A dark city of blocks gradually lights up until nearly every building glows." | better | economic boom | 2 |

All six were named as meant. The weakest is the owner's favourite: lights out was a guess, and the viewer read its first frame as a sunlit city, so the film may read as night falling. Three frames are not the film: nobody has judged the motion.

## What is weak, plainly

- No person outside the project has seen any of this.
- The films show more than the record says. The engine computes no fuel, no electricity, no port traffic and no protest. Each film is a sign standing for a figure (income fell, income rose) or for nothing the engine has (protest). Whether that is allowed is a question for the research session (`docs/research/validity.md`), asked in the backlog.
- Prosperity has no staging that reads everywhere. The two films are the best of a weak set.
- Colour is a first pass: the design system's colours on grey boxes. The land, the light and the figures of `world-1` are not in these films yet, and the films are not placed on the globe.
- The towns are one repeated block. People are simple figures and slide instead of walking.
- The sketches at city and country height draw the sign many times its real size, as the war still does. Whether the game should do that (decision 51) is still open.

## The test sheet (step 6)

For each event, ten people who do not know the project, one at a time, on a phone, sound off.

1. Say only: "I'll show you a short clip. Tell me what is happening in this place."
2. Play one film once. Within five seconds of its end ask "What happened?" and write down the exact words.
3. Ask: "Is this place doing better, worse, or the same?"
4. Show half the people one film of the pair first, half the other. Show everyone the war picture as the control.
5. Poverty passes if they say worse and name money, shortage, crisis or poverty unprompted. Protest passes if they name a protest, march or demonstration. Prosperity passes if they say better and name growth, trade, wealth or a boom.
6. Pass mark: 8 of 10 for each film.

## Files

| Where | What |
| --- | --- |
| `sketches/` | Three sheets: six stagings at four heights for each event |
| `blind/` | The blind answers as tables |
| `films/` | The six films |
| `src/sketch.py` | Draws the eighteen stagings as grey sketches, or in colour |
| `src/film.py` | Makes the six films |

The scripts are a record, not a build step. They use Blender 5.3 as a Python module and the scene and figure code in `../world-1/src/` (`scene.py`, `props.py`), with fixed paths on the design session's machine.

## Sources and licences

No file brought in from outside is stored here. Sketches, films and scripts are the project's own. Blender is GPL; it is a tool.

The references read for step 2 (captions and text only):

- Greece 2015: Reuters footage record "Greek pensioners queue for pensions as banks close", 29 June 2015; Business Insider, "elderly people lining up outside banks", 29 June 2015.
- Argentina 2001: AFP in Kuwait Times, "Trauma of Argentine great crisis lives on 20 years later".
- Lebanon: The National, "People queue for bread as wheat shortages hit Lebanon – in pictures", 29 July 2022; Human Rights Watch photo caption, Beirut in the dark, 27 July 2020 (Patrick Baz/AFP); The National, "Beirut protesters demand end to power cuts – in pictures".
- Russia 1998: Business Insider, 53 Reuters and AP photographs of Russia's 1990s.
- Spain: CBC Day 6, "Photographing Spain's ghost towns 10 years after the financial crisis" (Markel Redondo).
- Cuba: AP galleries of the blackouts of March 2026; Al Jazeera gallery, 19 October 2024; Chatham House, The World Today, September 2026 (photographs by Daniel Desormais).
- Tahrir Square 2011: Foreign Policy, "The Arab Spring … from above"; ABC News, "Reporter's Notebook: The New Tahrir Square", 17 July 2011.
- Kyiv 2014: The Guardian picture gallery via inkl, "Riots continue in Ukraine – in pictures"; RFE/RL, "Protesters Burn Barricades Amid Crisis In Kyiv".
- Dubai: Gulf News, "Dubai skyline buzzing with action"; Business Insider, "Dramatic photos show how radically Dubai has changed in 50 years".
- Tanger Med: Morocco World News and Atalayar on container traffic in 2024.
- Games: Paradox forum and Steam discussions of building levels and abandonment in Cities: Skylines and Cities: Skylines II; Anno Union developer blog, "Residential Tiers"; the earlier reading on Frostpunk's discontent and hope.
