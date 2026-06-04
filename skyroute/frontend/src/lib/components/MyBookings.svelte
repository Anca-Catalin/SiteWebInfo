<script>
  import { api } from '../../lib/api.js'
  import { fmtDuration, fmtDate } from '../../lib/utils.js'

  let ref = ''
  let booking = null
  let loading = false
  let error = ''
  let cancelMsg = ''
  let cancelLoading = false

  async function lookup() {
    if (!ref.trim()) { error = 'Introdu referința rezervării!'; return }
    error = ''
    cancelMsg = ''
    booking = null
    loading = true
    try {
      booking = await api.getBooking(ref.trim())
    } catch (e) {
      error = e.message === 'Rezervarea nu a fost găsită'
        ? 'Nu am găsit nicio rezervare cu această referință.'
        : e.message
    } finally {
      loading = false
    }
  }

  async function cancel() {
    if (!confirm(`Ești sigur că vrei să anulezi rezervarea ${booking.reference}?`)) return
    cancelLoading = true
    try {
      await api.cancelBooking(booking.reference)
      cancelMsg = 'Rezervarea a fost anulată cu succes.'
      booking = null
      ref = ''
    } catch (e) {
      error = e.message
    } finally {
      cancelLoading = false
    }
  }
</script>

<section class="page">
  <div class="inner">
    <h1>Rezervările mele</h1>
    <p class="sub">Introdu referința primită la confirmare pentru a vedea detaliile sau a anula rezervarea.</p>

    <!-- Search -->
    <div class="search-box">
      <input
        bind:value={ref}
        placeholder="ex: AB12CD34"
        maxlength="8"
        on:input={e => ref = e.target.value.toUpperCase()}
        on:keydown={e => e.key === 'Enter' && lookup()}
      />
      <button on:click={lookup} disabled={loading}>
        {loading ? '...' : 'Caută'}
      </button>
    </div>

    {#if error}
      <p class="error-msg">{error}</p>
    {/if}
    {#if cancelMsg}
      <p class="success-msg">✓ {cancelMsg}</p>
    {/if}

    <!-- Booking card -->
    {#if booking}
      <div class="booking-card">
        <div class="booking-header">
          <div>
            <div class="bref">{booking.reference}</div>
            <div class="bsub">{booking.flight.airline} {booking.flight.flight_number}</div>
          </div>
          <div class="status" class:cancelled={booking.is_cancelled}>
            {booking.is_cancelled ? '✗ Anulat' : '✓ Activ'}
          </div>
        </div>

        <div class="flight-row">
          <div class="time-col">
            <div class="big-time">{booking.flight.departure_time}</div>
            <div class="city">{booking.flight.origin_airport.city}</div>
            <div class="code">{booking.flight.origin_airport.code}</div>
          </div>
          <div class="mid">
            <div class="dur">{fmtDuration(booking.flight.duration_minutes)}</div>
            <div class="arrow">────✈────</div>
            <div class="stops">{booking.flight.stops === 0 ? 'Direct' : booking.flight.stops + ' escală'}</div>
          </div>
          <div class="time-col right">
            <div class="big-time">{booking.flight.arrival_time}</div>
            <div class="city">{booking.flight.destination_airport.city}</div>
            <div class="code">{booking.flight.destination_airport.code}</div>
          </div>
        </div>

        <div class="detail-grid">
          <div class="detail"><span>Data</span><strong>{fmtDate(booking.flight.departure_date)}</strong></div>
          <div class="detail"><span>Pasageri</span><strong>{booking.passengers}</strong></div>
          <div class="detail"><span>Clasă</span><strong>{booking.cabin_class}</strong></div>
          <div class="detail"><span>Pasager</span><strong>{booking.passenger_name}</strong></div>
          <div class="detail"><span>Email</span><strong>{booking.passenger_email}</strong></div>
          <div class="detail accent"><span>Total plătit</span><strong>€{booking.total_price.toFixed(2)}</strong></div>
        </div>

        {#if !booking.is_cancelled}
          <button class="cancel-btn" on:click={cancel} disabled={cancelLoading}>
            {cancelLoading ? 'Se procesează...' : 'Anulează rezervarea'}
          </button>
        {/if}
      </div>
    {/if}
  </div>
</section>

<style>
  .page { min-height:100vh; padding:6.5rem 1.5rem 4rem; }
  .inner { max-width:620px; margin:0 auto; }

  h1 { font-family:'Syne',sans-serif; font-size:2rem; font-weight:800; margin-bottom:.5rem; }
  .sub { color:#94a3b8; font-size:.9rem; margin-bottom:2rem; line-height:1.6; }

  .search-box { display:flex; gap:.65rem; margin-bottom:1rem; }
  .search-box input {
    flex:1; background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12);
    border-radius:10px; padding:.7rem 1rem; color:#fff;
    font-family:'DM Sans',sans-serif; font-size:.95rem; font-weight:500;
    outline:none; letter-spacing:.08em; text-transform:uppercase;
    transition:border-color .2s;
  }
  .search-box input:focus { border-color:rgba(255,255,255,.3); }
  .search-box input::placeholder { text-transform:none; letter-spacing:0; color:#94a3b8; font-weight:300; }
  .search-box button {
    background:#f59e0b; color:#0a1628; border:none; border-radius:10px;
    padding:.7rem 1.5rem; font-family:'Syne',sans-serif; font-weight:700;
    cursor:pointer; transition:background .2s; white-space:nowrap;
  }
  .search-box button:hover:not(:disabled) { background:#fcd34d; }
  .search-box button:disabled { opacity:.6; cursor:not-allowed; }

  .error-msg { color:#f87171; font-size:.85rem; margin-bottom:1rem; }
  .success-msg { color:#4ade80; font-size:.85rem; margin-bottom:1rem; }

  .booking-card {
    background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.1);
    border-radius:16px; padding:1.75rem; margin-top:1.5rem;
    animation:fadeUp .3s ease;
  }
  @keyframes fadeUp { from{opacity:0;transform:translateY(12px)} to{opacity:1;transform:none} }

  .booking-header { display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1.5rem; }
  .bref { font-family:'Syne',sans-serif; font-size:1.5rem; font-weight:800; color:#f59e0b; letter-spacing:.1em; }
  .bsub { font-size:.8rem; color:#94a3b8; margin-top:.2rem; }
  .status { font-size:.78rem; font-weight:600; padding:.3rem .75rem; border-radius:999px; }
  .status:not(.cancelled) { background:rgba(74,222,128,.12); color:#4ade80; border:1px solid rgba(74,222,128,.25); }
  .status.cancelled { background:rgba(248,113,113,.12); color:#f87171; border:1px solid rgba(248,113,113,.25); }

  .flight-row { display:flex; align-items:center; justify-content:space-between; background:rgba(255,255,255,.03); border-radius:12px; padding:1.25rem; margin-bottom:1.25rem; }
  .time-col { text-align:center; }
  .time-col.right { text-align:center; }
  .big-time { font-family:'Syne',sans-serif; font-size:1.6rem; font-weight:800; }
  .city { font-size:.8rem; color:#e2e8f0; margin-top:.15rem; }
  .code { font-size:.7rem; color:#94a3b8; text-transform:uppercase; letter-spacing:.05em; }
  .mid { text-align:center; }
  .dur { font-size:.72rem; color:#94a3b8; margin-bottom:.3rem; }
  .arrow { color:#f59e0b; font-size:.85rem; letter-spacing:.05em; }
  .stops { font-size:.7rem; color:#4ade80; margin-top:.3rem; }

  .detail-grid { display:grid; grid-template-columns:1fr 1fr 1fr; gap:.65rem; margin-bottom:1.25rem; }
  .detail { background:rgba(255,255,255,.04); border-radius:8px; padding:.65rem .85rem; }
  .detail span { display:block; font-size:.65rem; text-transform:uppercase; letter-spacing:.06em; color:#94a3b8; margin-bottom:.2rem; }
  .detail strong { font-size:.88rem; color:#fff; }
  .detail.accent strong { color:#f59e0b; font-size:.95rem; }

  .cancel-btn {
    width:100%; background:rgba(248,113,113,.12); border:1px solid rgba(248,113,113,.3);
    color:#f87171; border-radius:10px; padding:.7rem;
    font-family:'DM Sans',sans-serif; font-size:.9rem; font-weight:500;
    cursor:pointer; transition:all .2s;
  }
  .cancel-btn:hover:not(:disabled) { background:rgba(248,113,113,.22); }
  .cancel-btn:disabled { opacity:.6; cursor:not-allowed; }
</style>
