"""The emblem's drawing. One head, two faces: the human one looks back, the machine one looks ahead. A gold ball is the hinge.

Every function takes three paints: m for the emblem, g for what is cut out of it, o for the ball.
"""
from kit import college_ring, f, pol, rpoly, text_circle

# The human profile, drawn in curves, from the crown at the seam down to the base of the neck.
HUMAN = ('M495 232C428 230 350 268 331 368C328 390 321 412 317 430Q314 443 322 453L269 538Q258 553 272 557L293 563Q301 566 301 576L301 588'
         'Q284 596 282 608Q284 619 303 622Q288 630 288 642Q292 655 307 660Q294 676 296 700Q300 725 327 730L380 734Q395 736 396 757L398 806'
         'Q398 848 362 884L495 884Z')
SEAM = 505  # where the machine half starts; the human half ends at 495


def human(m, g, small=False):
    o = f'<path d="{HUMAN}" fill="{m}"/>'
    if small:
        return o + f'<path d="M392 464Q366 440 332 458Q362 480 392 464Z" fill="{g}"/>'
    o += f'<path d="M388 462Q366 444 338 458Q362 474 388 462Z" fill="{g}"/>'                                          # eye
    o += f'<path d="M495 330Q412 352 335 349" stroke="{g}" stroke-width="9" fill="none"/>'                              # band in the hair
    o += f'<path d="M318 549Q331 556 328 573" stroke="{g}" stroke-width="5" fill="none" stroke-linecap="round"/>'     # wing of the nose
    return o


def machine(m, g, small=False):
    s = SEAM

    def plate(p, r=4):
        return f'<path d="{rpoly(p, r)}" fill="{m}"/>'

    o = plate([(s, 232), (548, 234), (594, 250), (632, 282), (658, 326), (672, 388), (s, 388)], 5)                     # skull cap
    if small:
        o += plate([(s, 400), (676, 400), (684, 432), (680, 448), (738, 548), (706, 566), (700, 590), (716, 610), (700, 622), (710, 644),
                    (694, 660), (702, 702), (672, 730), (s + 40, 730), (s, 690)], 4)
        o += plate([(s, 744), (s + 104, 744), (s + 102, 800), (s, 800)], 3) + plate([(s, 814), (s + 106, 814), (s + 140, 884), (s, 884)], 3)
        return o + f'<path d="{rpoly([(596, 448), (668, 448), (680, 472), (596, 472)], 2)}" fill="{g}"/>'
    o += plate([(s + 92, 398), (676, 398), (684, 432), (680, 448), (738, 548), (706, 566), (700, 590), (716, 610), (700, 622), (710, 644),
                (694, 660), (702, 702), (672, 730), (s + 92, 730)], 4)                                                  # face plate
    o += plate([(s, 398), (s + 82, 398), (s + 82, 730), (s + 40, 730), (s, 690)], 4)                                    # plate behind the face
    for (y, w0, w1) in ((742, 104, 101), (776, 101, 104), (810, 105, 120)):                                             # neck rings
        o += plate([(s, y), (s + w0, y), (s + w1, y + 24), (s, y + 24)], 3)
    o += plate([(s, 844), (s + 128, 844), (s + 148, 884), (s, 884)], 3)
    o += f'<path d="{rpoly([(604, 452), (668, 452), (676, 468), (604, 468)], 2)}" fill="{g}"/>'                          # visor
    for i in range(3):                                                                                                 # vents
        x = 618 + i * 22
        o += f'<path d="M{x} 650L{x + 12} 700" stroke="{g}" stroke-width="7"/>'
    o += f'<path d="M{s + 92} 520L650 520L672 548" stroke="{g}" stroke-width="5" fill="none"/>'                          # cheek seam
    return o


def head(m, g, o, small=False):
    """The head alone. small=True is the plainer head for 32 px and under."""
    out = human(m, g, small) + machine(m, g, small)
    if small:
        return out + f'<circle cx="500" cy="548" r="62" fill="{g}"/><circle cx="500" cy="548" r="44" fill="{o}"/>'
    return out + (f'<circle cx="500" cy="548" r="52" fill="{g}"/><circle cx="500" cy="548" r="45" fill="none" stroke="{m}" stroke-width="3"/>'
                  f'<circle cx="500" cy="548" r="34" fill="{o}"/>')


def band(m):
    """The lettered ring: the name, the motto, two silver balls, and the nine colleges as a broken ring."""
    out = (f'<circle cx="500" cy="500" r="472" fill="none" stroke="{m}" stroke-width="12"/>'
           f'<circle cx="500" cy="500" r="388" fill="none" stroke="{m}" stroke-width="5"/>')
    out += f'<path d="{text_circle("ARTIFICIAL INSTITUTIONS", 54, 500, 500, 410, 10)}" fill="{m}"/>'
    out += f'<path d="{text_circle("LEX SCRIPTA", 54, 500, 500, 448, 12, bottom=True)}" fill="{m}"/>'
    for a in (118, 242):
        x, y = pol(500, 500, 429, a)
        out += f'<circle cx="{f(x)}" cy="{f(y)}" r="10" fill="{m}"/>'
    return out + college_ring(500, 500, 362, 372, m)


def seal(m, g, o):
    """The whole emblem: the band, and the head cut by the inner circle."""
    return band(m) + ('<clipPath id="cut"><circle cx="500" cy="500" r="346"/></clipPath><g clip-path="url(#cut)">'
                      f'<g transform="translate(500,538) scale(1.06) translate(-500,-548)">{head(m, g, o)}</g></g>')
