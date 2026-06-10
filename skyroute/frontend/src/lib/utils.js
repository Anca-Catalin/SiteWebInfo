export function fmtDuration(minutes) {
  return `${Math.floor(minutes / 60)}h ${minutes % 60}m`
}

export function fmtDate(dateStr) {
  return new Date(dateStr).toLocaleDateString('ro-RO', {
    day: 'numeric', month: 'long', year: 'numeric'
  })
}

export function initials(name) {
  return name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
}

export const AIRLINE_COLORS = {
  'Wizz Air':       ['#c0392b', '#fff'],
  'Ryanair':        ['#005daa', '#fff'],
  'TAROM':          ['#003c6e', '#c8a85a'],
  'British Airways':['#1a1a2e', '#c8a85a'],
  'Air France':     ['#002157', '#d4a853'],
  'ITA Airways':    ['#009246', '#fff'],
  'KLM':            ['#00a1de', '#fff'],
  'Lufthansa':      ['#05164d', '#ffd700'],
  'Vueling':        ['#ffd700', '#333'],
  'LOT':            ['#003087', '#c4272f'],
}

export function airlineColors(name) {
  return AIRLINE_COLORS[name] || ['#334155', '#fff']
}

export function todayPlus(days) {
  const d = new Date()
  d.setDate(d.getDate() + days)
  return d.toISOString().split('T')[0]
}
