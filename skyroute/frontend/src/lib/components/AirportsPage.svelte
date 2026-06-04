<script>
  import { onMount } from 'svelte'
  import { api } from '../../lib/api.js'

  let airports = []
  let loading = true
  let error = ''
  let query = ''
  let debounceTimer

  onMount(() => { fetchAirports() })

  async function fetchAirports(q = '') {
    loading = true; error = ''
    try {
      airports = await api.getAirports(q)
    } catch (e) {
      error = e.message
    } finally {
      loading = false
    }
  }

  function onQueryChange() {
    clearTimeout(debounceTimer)
    debounceTimer = setTimeout(() => fetchAirports(query), 300)
  }

  const FLAGS = {
    'România':'🇷🇴','Marea Britanie':'🇬🇧','Franța':'🇫🇷','Italia':'🇮🇹',
    'Spania':'🇪🇸','Olanda':'🇳🇱','Germania':'🇩🇪','Austria':'🇦🇹',
    'Portugalia':'🇵🇹','Turcia':'🇹🇷','default':'🌍'
  }
  const flag = c => FLAGS[c] || FLAGS.default
</script>

<section class="page">
  <div class="inner">
    <h1>Aeroporturi</h1>
    <p class="sub">Listă completă a aeroporturilor disponibile în SkyRoute.</p>

    <!-- Search -->
    <div class="search-wrap">
      <span class="ico">🔍</span>
      <input
        bind:value={query}
        on:input={onQueryChange}
        placeholder="Caută după cod, oraș sau nume..."
      />
      {#if query}
        <button class="clear" on:click={() => { query = ''; fetchAirports() }}>✕</button>
      {/if}
    </div>

    {#if loading}
      <div class="loading">
        <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        <span>Se încarcă aeroporturile...</span>
      </div>
    {:else if error}
      <p class="error-msg">⚠ {error}</p>
    {:else if !airports.length}
      <div class="empty">Nu am găsit aeroporturi pentru "{query}".</div>
    {:else}
      <div class="count">{airports.length} aeroporturi găsite</div>
      <div class="grid">
        {#each airports as a (a.id)}
          <div class="airport-card">
            <div class="code-badge">{a.code}</div>
            <div class="info">
              <div class="apt-name">{a.name}</div>
              <div class="apt-city">
                <span class="flag">{flag(a.country)}</span>
                {a.city}, {a.country}
              </div>
            </div>
          </div>
        {/each}
      </div>
    {/if}
  </div>
</section>

<style>
  .page { min-height:100vh; padding:6.5rem 1.5rem 4rem; }
  .inner { max-width:820px; margin:0 auto; }

  h1 { font-family:'Syne',sans-serif; font-size:2rem; font-weight:800; margin-bottom:.5rem; }
  .sub { color:#94a3b8; font-size:.9rem; margin-bottom:1.75rem; }

  .search-wrap {
    display:flex; align-items:center; gap:.5rem;
    background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12);
    border-radius:12px; padding:.65rem 1rem; margin-bottom:1.5rem;
    transition:border-color .2s;
  }
  .search-wrap:focus-within { border-color:rgba(255,255,255,.3); }
  .ico { font-size:.9rem; opacity:.5; flex-shrink:0; }
  .search-wrap input { background:none; border:none; outline:none; color:#fff; font-family:'DM Sans',sans-serif; font-size:.9rem; flex:1; }
  .search-wrap input::placeholder { color:#94a3b8; }
  .clear { background:none; border:none; color:#94a3b8; cursor:pointer; font-size:.85rem; transition:color .2s; }
  .clear:hover { color:#fff; }

  .count { font-size:.78rem; color:#94a3b8; margin-bottom:1rem; letter-spacing:.03em; }

  .loading { display:flex; align-items:center; gap:.5rem; padding:3rem 0; color:#94a3b8; font-size:.9rem; }
  .dot { width:7px; height:7px; border-radius:50%; background:#f59e0b; animation:bounce 1.2s infinite; }
  .dot:nth-child(2){animation-delay:.2s} .dot:nth-child(3){animation-delay:.4s}
  @keyframes bounce{0%,80%,100%{transform:scale(0)}40%{transform:scale(1)}}

  .error-msg { color:#f87171; font-size:.85rem; }
  .empty { text-align:center; color:#94a3b8; padding:3rem 0; }

  .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(260px,1fr)); gap:.75rem; }

  .airport-card {
    background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.1);
    border-radius:12px; padding:1.1rem 1.25rem;
    display:flex; align-items:center; gap:1rem;
    transition:all .2s; animation:fadeUp .3s ease both;
  }
  .airport-card:hover { border-color:rgba(255,255,255,.22); background:rgba(255,255,255,.07); transform:translateY(-2px); }
  @keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}

  .code-badge {
    background:rgba(245,158,11,.15); color:#f59e0b;
    border:1px solid rgba(245,158,11,.3); border-radius:8px;
    padding:.4rem .7rem; font-family:'Syne',sans-serif;
    font-size:1rem; font-weight:800; letter-spacing:.05em; flex-shrink:0;
  }
  .apt-name { font-size:.85rem; font-weight:500; color:#fff; margin-bottom:.2rem; }
  .apt-city { font-size:.75rem; color:#94a3b8; display:flex; align-items:center; gap:.3rem; }
  .flag { font-size:.9rem; }
</style>
