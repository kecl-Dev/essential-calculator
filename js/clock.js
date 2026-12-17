// Singapore time, shown only when the device's clock is in a zone whose
// time differs from Singapore's (e.g. Tokyo, New York; not Kuala Lumpur or Perth).
const SG = 'Asia/Singapore';

// Wall-clock reading (date + hour + minute) of `now` in a time zone.
// `zone` undefined means the device's own time zone.
function wallClock(now, zone) {
  return new Intl.DateTimeFormat('en-GB', {
    timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  }).format(now);
}

// Returns e.g. "Singapore 9:01 pm" or "Singapore 9:01 am, Fri", or null at home.
export function singaporeLine(now, { clock24 = false, localZone } = {}) {
  if (wallClock(now, localZone) === wallClock(now, SG)) return null;
  const time = now.toLocaleTimeString('en-SG', { timeZone: SG, hour: 'numeric', minute: '2-digit', hour12: !clock24 });
  const day = (z) => now.toLocaleDateString('en-SG', { timeZone: z, weekday: 'short' });
  const otherDay = day(SG) !== day(localZone);
  return `Singapore ${time}${otherDay ? ', ' + day(SG) : ''}`;
}
