<script>
  import { onMount } from 'svelte'
  import { currentPage, apiOnline } from './stores/index.js'
  import { api } from './lib/api.js'

  import Navbar       from './lib/components/Navbar.svelte'
  import SearchForm   from './lib/components/SearchForm.svelte'
  import ResultsPage  from './lib/components/ResultsPage.svelte'
  import MyBookings   from './lib/components/MyBookings.svelte'
  import AirportsPage from './lib/components/AirportsPage.svelte'
  import BookingModal from './lib/components/BookingModal.svelte'
  import SuccessModal from './lib/components/SuccessModal.svelte'

  onMount(async () => {
    // Verifică status API și face seed automat
    try {
      await api.ping()
      apiOnline.set(true)
      await api.seed()
    } catch {
      apiOnline.set(false)
    }

    // Re-verifică la fiecare 15 secunde
    setInterval(async () => {
      try { await api.ping(); apiOnline.set(true) }
      catch { apiOnline.set(false) }
    }, 15000)
  })
</script>

<div class="app">
  <Navbar />

  <main>
    {#if $currentPage === 'home'}
      <SearchForm />
    {:else if $currentPage === 'results'}
      <ResultsPage />
    {:else if $currentPage === 'my-bookings'}
      <MyBookings />
    {:else if $currentPage === 'airports'}
      <AirportsPage />
    {/if}
  </main>

  <!-- Modals - rendered above everything -->
  <BookingModal />
  <SuccessModal />
</div>

<style>
  :global(*), :global(*::before), :global(*::after) {
    box-sizing: border-box; margin: 0; padding: 0;
  }
  :global(body) {
    background: #0a1628;
    color: #ffffff;
    font-family: 'DM Sans', sans-serif;
    min-height: 100vh;
    overflow-x: hidden;
    -webkit-font-smoothing: antialiased;
  }
  :global(option) {
    background: #0f1e38;
    color: #fff;
  }
  :global(::-webkit-scrollbar) { width: 6px; }
  :global(::-webkit-scrollbar-track) { background: #0a1628; }
  :global(::-webkit-scrollbar-thumb) { background: rgba(255,255,255,.15); border-radius: 3px; }

  .app { min-height: 100vh; }
  main { min-height: 100vh; }
</style>
