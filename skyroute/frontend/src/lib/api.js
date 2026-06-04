const BASE = '/api'

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Eroare necunoscută')
  }
  return res.json()
}

export const api = {
  // Health check
  ping: () => request('/'),

  // Seed baza de date
  seed: () => request('/seed', { method: 'POST' }),

  // Aeroporturi
  getAirports: (q = '') => request(`/airports${q ? `?q=${encodeURIComponent(q)}` : ''}`),

  // Zboruri
  searchFlights: ({ origin, destination, date, passengers, cabin }) =>
    request(
      `/flights?origin=${origin}&destination=${destination}` +
      `&departure_date=${date}&passengers=${passengers}&cabin_class=${cabin}`
    ),

  getFlightById: (id) => request(`/flights/${id}`),

  // Rezervări
  createBooking: (data) =>
    request('/bookings', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  getBooking: (ref) => request(`/bookings/${ref.toUpperCase()}`),

  cancelBooking: (ref) =>
    request(`/bookings/${ref.toUpperCase()}`, { method: 'DELETE' }),
}
