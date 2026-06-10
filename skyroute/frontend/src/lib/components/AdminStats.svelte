<script>
  import { onMount } from 'svelte'
  import { api } from '../api.js'

  let stats = null; let loading = true; let error = ''

  onMount(async () => {
    try { stats = await api.adminStats() }
    catch (e) { error = e.message }
    finally { loading = false }
  })
</script>

<div class="page">
  <h1>Statistici generale</h1>

  {#if loading}
    <div class="loading">Se încarcă...</div>
  {:else if error}
    <div class="error">⚠ {error}</div>
  {:else if stats}
    <div class="grid">
      <div class="stat-card accent">
        <div class="stat-icon">💰</div>
        <div class="stat-val">€{stats.total_revenue.toLocaleString('ro-RO', {minimumFractionDigits:2})}</div>
        <div class="stat-lbl">Venituri totale</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">🎫</div>
        <div class="stat-val">{stats.active_bookings}</div>
        <div class="stat-lbl">Rezervări active</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">❌</div>
        <div class="stat-val">{stats.cancelled_bookings}</div>
        <div class="stat-lbl">Rezervări anulate</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">📋</div>
        <div class="stat-val">{stats.total_bookings}</div>
        <div class="stat-lbl">Total rezervări</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">👥</div>
        <div class="stat-val">{stats.total_users}</div>
        <div class="stat-lbl">Utilizatori înregistrați</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">✅</div>
        <div class="stat-val">{stats.verified_users}</div>
        <div class="stat-lbl">Conturi verificate</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">✈</div>
        <div class="stat-val">{stats.total_flights}</div>
        <div class="stat-lbl">Zboruri în sistem</div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">📍</div>
        <div class="stat-val">{stats.total_airports}</div>
        <div class="stat-lbl">Aeroporturi</div>
      </div>
    </div>
  {/if}
</div>

<style>
  .page { max-width:900px; }
  h1 { font-family:'Syne',sans-serif; font-size:1.6rem; font-weight:800; margin-bottom:1.5rem; }
  .loading { color:#94a3b8; padding:2rem 0; }
  .error { color:#f87171; background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.25); border-radius:8px; padding:.75rem 1rem; }
  .grid { display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; }
  .stat-card {
    background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.1);
    border-radius:14px; padding:1.5rem; text-align:center;
    transition:transform .2s, border-color .2s;
  }
  .stat-card:hover { transform:translateY(-2px); border-color:rgba(255,255,255,.2); }
  .stat-card.accent { border-color:rgba(245,158,11,.3); background:rgba(245,158,11,.06); }
  .stat-icon { font-size:1.75rem; margin-bottom:.5rem; }
  .stat-val { font-family:'Syne',sans-serif; font-size:1.75rem; font-weight:800; color:#fff; }
  .stat-card.accent .stat-val { color:#f59e0b; }
  .stat-lbl { font-size:.75rem; color:#94a3b8; margin-top:.3rem; text-transform:uppercase; letter-spacing:.05em; }
  @media(max-width:700px) { .grid { grid-template-columns:1fr 1fr; } }
</style>
