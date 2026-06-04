import { writable, derived } from 'svelte/store'

// ── Navigare ──────────────────────────────────────────────
// page: 'home' | 'results' | 'my-bookings' | 'airports'
export const currentPage = writable('home')

// ── Parametri căutare ─────────────────────────────────────
export const searchParams = writable({
  origin: '',
  destination: '',
  date: '',
  passengers: '1',
  cabin: 'economy',
})

// ── Rezultate zboruri ─────────────────────────────────────
export const flights = writable([])
export const flightsLoading = writable(false)
export const flightsError = writable('')

// ── Zbor selectat pentru rezervare ───────────────────────
export const selectedFlight = writable(null)
export const showBookingModal = writable(false)

// ── Rezervare confirmată ──────────────────────────────────
export const confirmedBooking = writable(null)
export const showSuccessModal = writable(false)

// ── Status API ────────────────────────────────────────────
export const apiOnline = writable(false)
