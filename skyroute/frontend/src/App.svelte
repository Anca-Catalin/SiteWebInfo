<script>
  import { onMount } from 'svelte'
  import { currentPage, apiOnline, authToken, currentUser } from './stores/index.js'
  import { api } from './lib/api.js'

  import Navbar           from './lib/components/Navbar.svelte'
  import SearchForm       from './lib/components/SearchForm.svelte'
  import ResultsPage      from './lib/components/ResultsPage.svelte'
  import MyBookings       from './lib/components/MyBookings.svelte'
  import AirportsPage     from './lib/components/AirportsPage.svelte'
  import AuthPage         from './lib/components/AuthPage.svelte'
  import VerifyPage       from './lib/components/VerifyPage.svelte'
  import AdminDashboard   from './lib/components/AdminDashboard.svelte'
  import BookingModal     from './lib/components/BookingModal.svelte'
  import SuccessModal     from './lib/components/SuccessModal.svelte'

  $: isAdminPage = $currentPage === 'admin'
  $: isAuthPage  = ['login','register','verify'].includes($currentPage)

  onMount(async () => {
    // Detectează token de verificare email în URL
    const params = new URLSearchParams(window.location.search)
    if (params.get('token')) currentPage.set('verify')

    try { await api.ping(); apiOnline.set(true); await api.seed() }
    catch { apiOnline.set(false) }

    // Revalidează token JWT salvat
    if ($authToken) {
      try { const u = await api.me(); currentUser.set(u) }
      catch { authToken.set(null); currentUser.set(null) }
    }

    setInterval(async () => {
      try { await api.ping(); apiOnline.set(true) }
      catch { apiOnline.set(false) }
    }, 15000)
  })
</script>

<div class="app">
  {#if !isAdminPage && !isAuthPage}
    <Navbar />
  {/if}

  <main>
    {#if $currentPage === 'home'}
      <SearchForm />
    {:else if $currentPage === 'results'}
      <ResultsPage />
    {:else if $currentPage === 'my-bookings'}
      <MyBookings />
    {:else if $currentPage === 'airports'}
      <AirportsPage />
    {:else if $currentPage === 'login'}
      <AuthPage mode="login" />
    {:else if $currentPage === 'register'}
      <AuthPage mode="register" />
    {:else if $currentPage === 'verify'}
      <VerifyPage />
    {:else if $currentPage === 'admin'}
      <AdminDashboard />
    {/if}
  </main>

  <BookingModal />
  <SuccessModal />
</div>

<style>
  :global(*), :global(*::before), :global(*::after) { box-sizing:border-box; margin:0; padding:0; }
  :global(body) { background:#0a1628; color:#fff; font-family:'DM Sans',sans-serif; min-height:100vh; overflow-x:hidden; -webkit-font-smoothing:antialiased; }
  :global(option) { background:#0f1e38; color:#fff; }
  :global(::-webkit-scrollbar) { width:6px; }
  :global(::-webkit-scrollbar-track) { background:#0a1628; }
  :global(::-webkit-scrollbar-thumb) { background:rgba(255,255,255,.15); border-radius:3px; }
  .app { min-height:100vh; }
</style>
