<script>
  import { flights, flightsLoading, flightsError, searchParams, currentPage } from '../../stores/index.js'
  import FlightCard from './FlightCard.svelte'
  import { fmtDate } from '../../lib/utils.js'

  let sortBy = 'price'

  const cabinKey = { economy: 'price_economy', business: 'price_business', first: 'price_first' }

  $: sorted = [...$flights].sort((a, b) => {
    if (sortBy === 'price')    return a[cabinKey[$searchParams.cabin]] - b[cabinKey[$searchParams.cabin]]
    if (sortBy === 'duration') return a.duration_minutes - b.duration_minutes
    if (sortBy === 'depart')   return a.departure_time.localeCompare(b.departure_time)
    return 0
  })

  $: minPrice = sorted.length
    ? Math.min(...sorted.map(f => f[cabinKey[$searchParams.cabin] || 'price_economy']))
    : Infinity
</script>

<section class="results">
  <div class="header">
    <div>
      <button class="back" on:click={() => currentPage.set('home')}>← Înapoi</button>
      <h2>
        {#if $flightsLoading}
          Se caută zboruri...
        {:else if $flights.length}
          {$flights.length} zboruri — {$searchParams.origin} → {$searchParams.destination}
        {:else}
          Rezultate căutare
        {/if}
      </h2>
      {#if $searchParams.date && !$flightsLoading}
        <p class="sub">{fmtDate($searchParams.date)} · {$searchParams.passengers} pasager · {$searchParams.cabin}</p>
      {/if}
    </div>

    <select bind:value={sortBy} class="sort">
      <option value="price">Sortare: Preț</option>
      <option value="duration">Sortare: Durată</option>
      <option value="depart">Sortare: Ora plecării</option>
    </select>
  </div>

  <!-- Loading -->
  {#if $flightsLoading}
    <div class="loading">
      <span class="dot"></span><span class="dot"></span><span class="dot"></span>
      <span>Se caută cele mai bune prețuri...</span>
    </div>

  <!-- Error -->
  {:else if $flightsError}
    <div class="error">
      <p>⚠ Nu s-a putut contacta API-ul.</p>
      <small>{$flightsError}</small>
      <p>Asigurați-vă că backend-ul rulează: <code>py -3.12 -m uvicorn main:app --reload</code></p>
    </div>

  <!-- Empty -->
  {:else if !sorted.length}
    <div class="empty">
      <span>🔍</span>
      <p>Nu am găsit zboruri pentru această rută și dată.</p>
      <button on:click={() => currentPage.set('home')}>Încearcă altă căutare</button>
    </div>

  <!-- Flights -->
  {:else}
    {#each sorted as flight (flight.id)}
      <FlightCard {flight} isBest={flight[cabinKey[$searchParams.cabin] || 'price_economy'] === minPrice} />
    {/each}
  {/if}
</section>

<style>
  .results { max-width: 900px; margin: 0 auto; padding: 6rem 1.5rem 4rem; }

  .header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1.75rem; }
  .back { background:none; border:none; color:#94a3b8; font-family:'DM Sans',sans-serif; font-size:.82rem; cursor:pointer; margin-bottom:.4rem; transition:color .2s; padding:0; }
  .back:hover { color:#fff; }
  h2 { font-family:'Syne',sans-serif; font-size:1.35rem; font-weight:700; }
  .sub { font-size:.8rem; color:#94a3b8; margin-top:.25rem; }

  .sort {
    background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.1);
    color: #fff; font-family:'DM Sans',sans-serif; font-size:.82rem;
    border-radius: 8px; padding: .5rem .75rem; cursor: pointer; outline: none;
  }

  .loading { display:flex; align-items:center; gap:.5rem; padding:3rem 0; color:#94a3b8; font-size:.9rem; }
  .dot { width:7px; height:7px; border-radius:50%; background:#f59e0b; animation:bounce 1.2s infinite; }
  .dot:nth-child(2) { animation-delay:.2s; }
  .dot:nth-child(3) { animation-delay:.4s; }
  @keyframes bounce { 0%,80%,100%{transform:scale(0)} 40%{transform:scale(1)} }

  .error { background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.3); border-radius:12px; padding:1.5rem; color:#f87171; text-align:center; }
  .error small { display:block; opacity:.7; margin:.35rem 0 .75rem; }
  .error code { background:rgba(0,0,0,.3); padding:.15rem .4rem; border-radius:4px; font-size:.78rem; color:#e2e8f0; }

  .empty { text-align:center; padding:4rem 0; color:#94a3b8; }
  .empty span { font-size:2.5rem; display:block; margin-bottom:.75rem; }
  .empty button { margin-top:1rem; background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.6rem 1.5rem; font-family:'Syne',sans-serif; font-weight:700; cursor:pointer; }
</style>
