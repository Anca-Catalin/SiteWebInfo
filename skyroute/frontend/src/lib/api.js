import { get } from 'svelte/store'
import { authToken } from '../stores/index.js'

const BASE = '/api'

async function request(path, options = {}) {
  const token = get(authToken)
  const headers = { 'Content-Type': 'application/json', ...options.headers }
  if (token) headers['Authorization'] = `Bearer ${token}`
  const res = await fetch(`${BASE}${path}`, { ...options, headers })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Eroare necunoscută')
  }
  return res.json()
}

export const api = {
  // Public
  ping:         () => request('/'),
  seed:         () => request('/seed', { method: 'POST' }),
  getAirports:  (q = '') => request(`/airports${q ? `?q=${encodeURIComponent(q)}` : ''}`),
  searchFlights:({ origin, destination, date, passengers, cabin }) =>
    request(`/flights?origin=${origin}&destination=${destination}&departure_date=${date}&passengers=${passengers}&cabin_class=${cabin}`),
  getFlightById:(id) => request(`/flights/${id}`),

  // Auth
  register:     (d) => request('/auth/register', { method:'POST', body:JSON.stringify(d) }),
  login:        (d) => request('/auth/login',    { method:'POST', body:JSON.stringify(d) }),
  verify:       (t) => request(`/auth/verify?token=${encodeURIComponent(t)}`, { method:'POST' }),
  me:           () => request('/auth/me'),

  // Bookings (user)
  createBooking:(d) => request('/bookings', { method:'POST', body:JSON.stringify(d) }),
  myBookings:   () => request('/bookings/my'),
  getBooking:   (r) => request(`/bookings/${r.toUpperCase()}`),
  cancelBooking:(r) => request(`/bookings/${r.toUpperCase()}`, { method:'DELETE' }),

  // Admin — stats
  adminStats:   () => request('/admin/stats'),

  // Admin — users
  adminGetUsers:   ()         => request('/admin/users'),
  adminSetRole:    (id, role) => request(`/admin/users/${id}/role`,   { method:'PATCH', body:JSON.stringify({ role }) }),
  adminSetActive:  (id, val)  => request(`/admin/users/${id}/active`, { method:'PATCH', body:JSON.stringify({ is_active: val }) }),

  // Admin — bookings
  adminGetBookings:  ()    => request('/admin/bookings'),
  adminCancelBooking:(ref) => request(`/admin/bookings/${ref}`, { method:'DELETE' }),

  // Admin — flights
  adminGetFlights:   ()      => request('/admin/flights'),
  
  adminCreateFlight: (d)     => request('/admin/flights',       { method:'POST',  body:JSON.stringify(d) }),
  adminUpdateFlight: (id, d) => request(`/admin/flights/${id}`, { method:'PATCH', body:JSON.stringify(d) }),
  adminDeleteFlight: (id)    => request(`/admin/flights/${id}`, { method:'DELETE' }),

  // Admin — airports
  adminCreateAirport: (d)     => request('/admin/airports',        { method:'POST',  body:JSON.stringify(d) }),
  adminUpdateAirport: (id, d) => request(`/admin/airports/${id}`,  { method:'PATCH', body:JSON.stringify(d) }),
  adminDeleteAirport: (id)    => request(`/admin/airports/${id}`,  { method:'DELETE' }),
}
