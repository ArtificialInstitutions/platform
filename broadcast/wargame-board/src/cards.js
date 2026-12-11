// The doctrine cards of the swearing-in (swear.html): display names for the engine's stable doctrine ids.
// The same six names are written in swear.html, which stands alone; change both together.
export const CARDS = {
  deterrence: 'Iron Curtain', peace: 'Olive Branch', allies: 'Brothers in Arms',
  economy: 'Open Door', opportunist: 'Mad Dog', none: 'Blank Orders',
};
export const cardName = (id) => CARDS[id] || id || 'Blank Orders';
