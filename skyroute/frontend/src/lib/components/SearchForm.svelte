<script>
  import { searchParams, flights, flightsLoading, flightsError, currentPage } from '../../stores/index.js'
  import { api } from '../../lib/api.js'
  import { todayPlus } from '../../lib/utils.js'

  // Valori implicite
  if (!$searchParams.date) {
    searchParams.update(p => ({ ...p, date: todayPlus(14) }))
  }

  let tripType = 'round'
  let errorMsg = ''

  const POPULAR = [
    { from: 'OTP', to: 'LHR', label: 'București → Londra',    price: '€89' },
    { from: 'OTP', to: 'CDG', label: 'București → Paris',     price: '€74' },
    { from: 'OTP', to: 'FCO', label: 'București → Roma',      price: '€69' },
    { from: 'CLJ', to: 'BCN', label: 'Cluj → Barcelona',      price: '€112' },
    { from: 'OTP', to: 'AMS', label: 'București → Amsterdam', price: '€95' },
    { from: 'TSR', to: 'BER', label: 'Timișoara → Berlin',    price: '€81' },
  ]

  function swapAirports() {
    searchParams.update(p => ({ ...p, origin: p.destination, destination: p.origin }))
  }

  async function handleSearch() {
    const p = $searchParams
    if (!p.origin || !p.destination) { errorMsg = 'Introdu aeroportul de plecare și destinație!'; return }
    if (!p.date) { errorMsg = 'Selectează data plecării!'; return }
    errorMsg = ''

    flightsLoading.set(true)
    flightsError.set('')
    flights.set([])
    currentPage.set('results')

    try {
      const data = await api.searchFlights(p)
      flights.set(data)
    } catch (e) {
      flightsError.set(e.message)
    } finally {
      flightsLoading.set(false)
    }
  }

  function quickSearch(from, to) {
    searchParams.update(p => ({ ...p, origin: from, destination: to }))
    handleSearch()
  }
</script>

<section class="hero">
  <div class="stars"></div>
  <div class="glow"></div>

  <div class="hero-content">
    <p class="eyebrow">✦ Cea mai bună experiență de zbor</p>
    <h1>Zboară spre <em>destinația</em><br>visurilor tale</h1>
    <p class="sub">Compară sute de zboruri în timp real.<br>Prețuri garantate, rezervare simplă.</p>

    <!-- Search Card -->
    <div class="card">
      <!-- Trip type tabs -->
      <div class="tabs">
        {#each [['round','Dus-întors'],['one','Dus'],['multi','Multicity']] as [val, label]}
          <button class="tab" class:active={tripType === val} on:click={() => tripType = val}>
            {label}
          </button>
        {/each}
      </div>

      <!-- Row 1: origin / swap / dest / date -->
      <div class="fields-row">
        <div class="field">
          <label>De la (IATA)</label>
          <div class="input-wrap">
            <span class="ico">📍</span>
            <input
              bind:value={$searchParams.origin}
              placeholder="OTP"
              maxlength="3"
              on:input={e => searchParams.update(p => ({ ...p, origin: e.target.value.toUpperCase() }))}
            />
          </div>
        </div>

        <button class="swap" on:click={swapAirports} title="Schimbă direcția">⇄</button>

        <div class="field">
          <label>Până la (IATA)</label>
          <div class="input-wrap">
            <span class="ico">🛬</span>
            <input
              bind:value={$searchParams.destination}
              placeholder="LHR"
              maxlength="3"
              on:input={e => searchParams.update(p => ({ ...p, destination: e.target.value.toUpperCase() }))}
            />
          </div>
        </div>

        <div class="field">
          <label>Data plecării</label>
          <div class="input-wrap">
            <span class="ico">📅</span>
            <input type="date" bind:value={$searchParams.date} min={todayPlus(0)} />
          </div>
        </div>
      </div>

      <!-- Row 2: pax / cabin / button -->
      <div class="fields-row row2">
        <div class="field">
          <label>Pasageri</label>
          <div class="input-wrap">
            <span class="ico">👤</span>
            <select bind:value={$searchParams.passengers}>
              {#each [1,2,3,4] as n}
                <option value={String(n)}>{n} {n === 1 ? 'adult' : 'adulți'}</option>
              {/each}
            </select>
          </div>
        </div>

        <div class="field">
          <label>Clasă</label>
          <div class="input-wrap">
            <span class="ico">💺</span>
            <select bind:value={$searchParams.cabin}>
              <option value="economy">Economy</option>
              <option value="business">Business</option>
              <option value="first">First Class</option>
            </select>
          </div>
        </div>

        <button class="search-btn" on:click={handleSearch}>
          🔍 &nbsp;Caută Zboruri
        </button>
      </div>

      {#if errorMsg}
        <p class="form-error">{errorMsg}</p>
      {/if}

      <!-- Stats -->
      <div class="stats">
        {#each [['500+','Companii aeriene'],['2M+','Zboruri/lună'],['98%','Clienți mulțumiți'],['24/7','Suport']] as [num, lbl]}
          <div class="stat">
            <div class="stat-num">{num}</div>
            <div class="stat-lbl">{lbl}</div>
          </div>
        {/each}
      </div>
    </div>

    <!-- Popular routes -->
    <div class="popular">
      <h2>Rute populare</h2>
      <div class="routes-grid">
        {#each POPULAR as r}
          <button class="route-card" on:click={() => quickSearch(r.from, r.to)}>
            <div>
              <div class="route-name">{r.from} → {r.to}</div>
              <div class="route-label">{r.label}</div>
            </div>
            <div class="route-price">{r.price}</div>
          </button>
        {/each}
      </div>
    </div>
  </div>
</section>

<style>
  .hero {
    min-height: 100vh; position: relative;
    display: flex; flex-direction: column;
    align-items: center; padding: 6.5rem 1.5rem 4rem;
    overflow: hidden;
  }
  .stars {
    position: absolute; inset: 0; pointer-events: none;
    background:
      radial-gradient(1px 1px at 15% 20%, rgba(255,255,255,.6) 0%, transparent 100%),
      radial-gradient(1.5px 1.5px at 55% 12%, rgba(255,255,255,.7) 0%, transparent 100%),
      radial-gradient(1px 1px at 72% 38%, rgba(255,255,255,.5) 0%, transparent 100%),
      radial-gradient(1.5px 1.5px at 88% 65%, rgba(255,255,255,.6) 0%, transparent 100%),
      radial-gradient(1px 1px at 40% 78%, rgba(255,255,255,.4) 0%, transparent 100%),
      radial-gradient(1px 1px at 8%  72%, rgba(255,255,255,.5) 0%, transparent 100%);
  }
  .glow {
    position: absolute; bottom: -80px; left: 50%; transform: translateX(-50%);
    width: 70%; height: 350px; pointer-events: none;
    background: radial-gradient(ellipse, rgba(30,80,180,.3) 0%, transparent 70%);
  }
  .hero-content { position: relative; width: 100%; max-width: 820px; }
  .eyebrow { font-size: .75rem; font-weight: 500; letter-spacing: .15em; text-transform: uppercase; color: #f59e0b; margin-bottom: 1rem; }
  h1 { font-family: 'Syne',sans-serif; font-size: clamp(2.4rem,5.5vw,4.2rem); font-weight: 800; line-height: 1.05; letter-spacing: -.03em; margin-bottom: 1rem; }
  h1 em { font-style: normal; color: #f59e0b; }
  .sub { color: #94a3b8; font-size: 1rem; font-weight: 300; line-height: 1.7; margin-bottom: 2rem; }

  /* Card */
  .card {
    background: rgba(255,255,255,.04);
    border: 1px solid rgba(255,255,255,.1);
    border-radius: 20px; padding: 1.75rem;
    backdrop-filter: blur(20px);
    box-shadow: 0 32px 80px rgba(0,0,0,.45);
    margin-bottom: 3rem;
  }
  .tabs { display: flex; gap: .4rem; margin-bottom: 1.5rem; }
  .tab {
    background: none; border: 1px solid rgba(255,255,255,.12);
    color: #94a3b8; border-radius: 999px; padding: .35rem .95rem;
    font-size: .78rem; font-family: 'DM Sans',sans-serif;
    cursor: pointer; transition: all .2s;
  }
  .tab.active { background: #f59e0b; color: #0a1628; border-color: #f59e0b; font-weight: 500; }
  .tab:not(.active):hover { border-color: rgba(255,255,255,.3); color: #fff; }

  .fields-row { display: grid; grid-template-columns: 1fr 40px 1fr 1fr; gap: .65rem; align-items: end; }
  .row2 { grid-template-columns: 1fr 1fr auto; margin-top: .65rem; }

  .field { display: flex; flex-direction: column; gap: .35rem; }
  .field label { font-size: .68rem; letter-spacing: .08em; text-transform: uppercase; color: #94a3b8; font-weight: 500; }
  .input-wrap {
    background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.1);
    border-radius: 8px; padding: .6rem .85rem;
    display: flex; align-items: center; gap: .45rem;
    transition: border-color .2s;
  }
  .input-wrap:focus-within { border-color: rgba(255,255,255,.3); }
  .ico { font-size: .85rem; opacity: .5; flex-shrink: 0; }
  .input-wrap input, .input-wrap select {
    background: none; border: none; outline: none;
    color: #fff; font-family: 'DM Sans',sans-serif;
    font-size: .88rem; font-weight: 500; width: 100%;
  }
  .input-wrap input::placeholder { color: #94a3b8; font-weight: 300; }
  .input-wrap input[type="date"]::-webkit-calendar-picker-indicator { filter: invert(.6); cursor: pointer; }

  .swap {
    background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.1);
    border-radius: 50%; width: 32px; height: 32px;
    display: flex; align-items: center; justify-content: center;
    cursor: pointer; color: #94a3b8; font-size: .95rem;
    transition: all .25s; align-self: flex-end; margin-bottom: 2px;
  }
  .swap:hover { color: #f59e0b; border-color: #f59e0b; transform: rotate(180deg); }

  .search-btn {
    background: #f59e0b; color: #0a1628; border: none;
    border-radius: 8px; height: 44px; padding: 0 1.5rem;
    font-family: 'Syne',sans-serif; font-size: .9rem; font-weight: 700;
    cursor: pointer; transition: all .2s; white-space: nowrap;
    box-shadow: 0 4px 20px rgba(245,158,11,.35);
    align-self: flex-end;
  }
  .search-btn:hover { background: #fcd34d; transform: translateY(-2px); box-shadow: 0 8px 28px rgba(245,158,11,.45); }

  .form-error { color: #f87171; font-size: .82rem; margin-top: .75rem; }

  .stats { display: flex; gap: 2.5rem; justify-content: center; padding-top: 1.5rem; border-top: 1px solid rgba(255,255,255,.08); margin-top: 1.5rem; }
  .stat { text-align: center; }
  .stat-num { font-family: 'Syne',sans-serif; font-size: 1.2rem; font-weight: 700; color: #f59e0b; }
  .stat-lbl { font-size: .68rem; color: #94a3b8; text-transform: uppercase; letter-spacing: .05em; }

  /* Popular */
  .popular h2 { font-family: 'Syne',sans-serif; font-size: 1.3rem; font-weight: 700; margin-bottom: .5rem; }
  .routes-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: .75rem; margin-top: 1rem; }
  .route-card {
    background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.1);
    border-radius: 12px; padding: 1rem 1.25rem;
    display: flex; justify-content: space-between; align-items: center;
    cursor: pointer; transition: all .25s; text-align: left;
    font-family: 'DM Sans',sans-serif; color: #fff;
  }
  .route-card:hover { border-color: rgba(245,158,11,.4); background: rgba(245,158,11,.05); transform: translateY(-2px); }
  .route-name { font-family: 'Syne',sans-serif; font-size: .95rem; font-weight: 700; }
  .route-label { font-size: .75rem; color: #94a3b8; margin-top: .2rem; }
  .route-price { font-family: 'Syne',sans-serif; font-size: 1rem; font-weight: 700; color: #f59e0b; }

  @media (max-width: 640px) {
    .fields-row { grid-template-columns: 1fr 1fr; }
    .swap { display: none; }
    .row2 { grid-template-columns: 1fr 1fr; }
    .search-btn { grid-column: 1/-1; }
    .routes-grid { grid-template-columns: 1fr 1fr; }
    .stats { gap: 1rem; flex-wrap: wrap; }
  }
</style>
