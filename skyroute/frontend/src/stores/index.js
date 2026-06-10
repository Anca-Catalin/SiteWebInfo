import { writable, derived } from 'svelte/store'

// ── Navigare ─────────────────────────────────────────────
// page: 'home' | 'results' | 'my-bookings' | 'airports' | 'login' | 'register' | 'verify'
export const currentPage = writable('home')

// ── Parametri căutare ────────────────────────────────────
export const searchParams = writable({
  origin: '', destination: '', date: '', passengers: '1', cabin: 'economy',
})

// ── Zboruri ──────────────────────────────────────────────
export const flights = writable([])
export const flightsLoading = writable(false)
export const flightsError = writable('')

// ── Modal rezervare ──────────────────────────────────────
export const selectedFlight = writable(null)
export const showBookingModal = writable(false)
export const confirmedBooking = writable(null)
export const showSuccessModal = writable(false)

// ── Auth ─────────────────────────────────────────────────
// Persistăm token-ul în localStorage
function createAuthStore() {
  const stored = typeof localStorage !== 'undefined' ? localStorage.getItem('skyroute_token') : null
  const storedUser = typeof localStorage !== 'undefined' ? localStorage.getItem('skyroute_user') : null

  const token = writable(stored || null)
  const user  = writable(storedUser ? JSON.parse(storedUser) : null)

  token.subscribe(val => {
    if (typeof localStorage === 'undefined') return
    if (val) localStorage.setItem('skyroute_token', val)
    else     localStorage.removeItem('skyroute_token')
  })
  user.subscribe(val => {
    if (typeof localStorage === 'undefined') return
    if (val) localStorage.setItem('skyroute_user', JSON.stringify(val))
    else     localStorage.removeItem('skyroute_user')
  })

  return { token, user }
}

export const { token: authToken, user: currentUser } = createAuthStore()
export const isLoggedIn = derived(currentUser, $u => !!$u)

// ── Status API ───────────────────────────────────────────
export const apiOnline = writable(false)
