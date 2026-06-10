<script>
  import { onMount } from 'svelte'
  import { currentUser, isLoggedIn, currentPage } from '../../stores/index.js'
  import { api } from '../api.js'
  import { fmtDuration, fmtDate } from '../utils.js'

  let bookings = []
  let loading = true
  let error = ''
  let cancelMsg = ''

  onMount(async () => {
    if (!$isLoggedIn) { currentPage.set('login'); return }
    await loadBookings()
  })

  async function loadBookings() {
    loading = true; error = ''
    try {
      bookings = await api.myBookings()
    } catch (e) {
      error = e.message
    } finally {
      loading = false
    }
  }

  async function cancel(ref) {
    if (!confirm(`Anulezi rezervarea ${ref}?`)) return
    try {
      await api.cancelBooking(ref)
      cancelMsg = `Rezervarea ${ref} a fost anulată.`
      await loadBookings()
    } catch (e) {
      error = e.message
    }
  }
</script>

<section class="page">
  <div class="inner">
    <h1>Rezervările mele</h1>
    <p class="sub">Bună, <strong>{$currentUser?.full_name}</strong>! Iată toate rezervările tale active.</p>

    {#if cancelMsg}
      <div class="alert success">✓ {cancelMsg}</div>
    {/if}
    {#if error}
      <div class="alert error">⚠ {error}</div>
    {/if}

    {#if loading}
      <div class="loading">
        <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        <span>Se încarcă rezervările...</span>
      </div>
    {:else if !bookings.length}
      <div class="empty">
        <span>🎫</span>
        <p>Nu ai nicio rezervare activă.</p>
        <button on:click={() => currentPage.set('home')}>Caută un zbor</button>
      </div>
    {:else}
      <div class="bookings-list">
        {#each bookings as b (b.id)}
          <div class="booking-card">
            <div class="bheader">
              <div>
                <div class="bref">{b.reference}</div>
                <div class="bairline">{b.flight.airline} {b.flight.flight_number}</div>
              </div>
              <div class="status active">✓ Activ</div>
            </div>

            <div class="flight-row">
              <div class="tcol">
                <div class="btime">{b.flight.departure_time}</div>
                <div class="bcity">{b.flight.origin_airport.city}</div>
                <div class="bcode">{b.flight.origin_airport.code}</div>
              </div>
              <div class="bmid">
                <div class="bdur">{fmtDuration(b.flight.duration_minutes)}</div>
                <div class="barrow">──✈──</div>
                <div class="bstops">{b.flight.stops === 0 ? 'Direct' : b.flight.stops + ' escală'}</div>
              </div>
              <div class="tcol right">
                <div class="btime">{b.flight.arrival_time}</div>
                <div class="bcity">{b.flight.destination_airport.city}</div>
                <div class="bcode">{b.flight.destination_airport.code}</div>
              </div>
            </div>

            <div class="detail-grid">
              <div class="det"><span>Data</span><strong>{fmtDate(b.flight.departure_date)}</strong></div>
              <div class="det"><span>Pasageri</span><strong>{b.passengers}</strong></div>
              <div class="det"><span>Clasă</span><strong>{b.cabin_class}</strong></div>
              <div class="det accent"><span>Total</span><strong>€{b.total_price.toFixed(2)}</strong></div>
            </div>

            <button class="cancel-btn" on:click={() => cancel(b.reference)}>
              Anulează rezervarea
            </button>
          </div>
        {/each}
      </div>
    {/if}
  </div>
</section>

<style>
  .page { min-height:100vh; padding:6.5rem 1.5rem 4rem; }
  .inner { max-width:700px; margin:0 auto; }
  h1 { font-family:'Syne',sans-serif; font-size:2rem; font-weight:800; margin-bottom:.4rem; }
  .sub { color:#94a3b8; font-size:.9rem; margin-bottom:1.5rem; }
  .sub strong { color:#fff; }

  .alert { padding:.75rem 1rem; border-radius:8px; font-size:.85rem; margin-bottom:1rem; }
  .alert.success { background:rgba(74,222,128,.1); border:1px solid rgba(74,222,128,.25); color:#4ade80; }
  .alert.error   { background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.25); color:#f87171; }

  .loading { display:flex; align-items:center; gap:.5rem; padding:3rem 0; color:#94a3b8; }
  .dot { width:7px; height:7px; border-radius:50%; background:#f59e0b; animation:bounce 1.2s infinite; }
  .dot:nth-child(2){animation-delay:.2s} .dot:nth-child(3){animation-delay:.4s}
  @keyframes bounce{0%,80%,100%{transform:scale(0)}40%{transform:scale(1)}}

  .empty { text-align:center; padding:4rem 0; color:#94a3b8; }
  .empty span { font-size:2.5rem; display:block; margin-bottom:.75rem; }
  .empty button { margin-top:1rem; background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.6rem 1.5rem; font-family:'Syne',sans-serif; font-weight:700; cursor:pointer; }

  .booking-card {
    background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.1);
    border-radius:16px; padding:1.5rem; margin-bottom:1rem;
    animation:fadeUp .3s ease;
  }
  @keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
  .bheader { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1.25rem; }
  .bref { font-family:'Syne',sans-serif; font-size:1.4rem; font-weight:800; color:#f59e0b; letter-spacing:.1em; }
  .bairline { font-size:.78rem; color:#94a3b8; margin-top:.2rem; }
  .status.active { font-size:.75rem; padding:.3rem .75rem; border-radius:999px; background:rgba(74,222,128,.1); color:#4ade80; border:1px solid rgba(74,222,128,.25); }

  .flight-row { display:flex; justify-content:space-between; align-items:center; background:rgba(255,255,255,.03); border-radius:10px; padding:1rem 1.25rem; margin-bottom:1rem; }
  .tcol { text-align:center; }
  .tcol.right { text-align:center; }
  .btime { font-family:'Syne',sans-serif; font-size:1.5rem; font-weight:800; }
  .bcity { font-size:.78rem; color:#e2e8f0; margin-top:.15rem; }
  .bcode { font-size:.68rem; color:#94a3b8; text-transform:uppercase; letter-spacing:.05em; }
  .bmid { text-align:center; }
  .bdur { font-size:.7rem; color:#94a3b8; margin-bottom:.25rem; }
  .barrow { color:#f59e0b; font-size:.8rem; }
  .bstops { font-size:.68rem; color:#4ade80; margin-top:.25rem; }

  .detail-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.6rem; margin-bottom:1rem; }
  .det { background:rgba(255,255,255,.04); border-radius:8px; padding:.6rem .75rem; }
  .det span { display:block; font-size:.62rem; text-transform:uppercase; letter-spacing:.06em; color:#94a3b8; margin-bottom:.2rem; }
  .det strong { font-size:.85rem; }
  .det.accent strong { color:#f59e0b; }

  .cancel-btn {
    width:100%; background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.25);
    color:#f87171; border-radius:8px; padding:.65rem;
    font-family:'DM Sans',sans-serif; font-size:.88rem; cursor:pointer; transition:all .2s;
  }
  .cancel-btn:hover { background:rgba(248,113,113,.2); }
</style>
