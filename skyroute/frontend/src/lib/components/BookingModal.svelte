<script>
  import { selectedFlight, showBookingModal, confirmedBooking, showSuccessModal, searchParams, isLoggedIn, currentUser, currentPage } from '../../stores/index.js'
  import { api } from '../api.js'
  import { fmtDuration, fmtDate } from '../utils.js'

  let loading = false
  let errorMsg = ''

  $: passengers = $searchParams.passengers || '1'
  $: cabin = $searchParams.cabin || 'economy'

  const cabinKey = { economy: 'price_economy', business: 'price_business', first: 'price_first' }

  $: unitPrice = $selectedFlight ? $selectedFlight[cabinKey[cabin] || 'price_economy'] : 0
  $: total = (unitPrice * parseInt(passengers)).toFixed(2)

  function close() { showBookingModal.set(false); errorMsg = '' }

  function goLogin() { showBookingModal.set(false); currentPage.set('login') }

  async function submit() {
    errorMsg = ''; loading = true
    try {
      const b = await api.createBooking({
        flight_id:       $selectedFlight.id,
        passenger_name:  $currentUser.full_name,
        passenger_email: $currentUser.email,
        passengers:      parseInt(passengers),
        cabin_class:     cabin,
      })
      confirmedBooking.set(b)
      showBookingModal.set(false)
      showSuccessModal.set(true)
    } catch (e) {
      errorMsg = e.message
    } finally {
      loading = false
    }
  }
</script>

{#if $showBookingModal && $selectedFlight}
  <div class="overlay" on:click={close} role="dialog" aria-modal="true">
    <div class="modal" on:click|stopPropagation>
      <h2>✈ Rezervă zborul</h2>

      <div class="flight-info">
        <strong>{$selectedFlight.airline} {$selectedFlight.flight_number}</strong>
        <span>
          {$selectedFlight.origin_airport.city} → {$selectedFlight.destination_airport.city}
          &nbsp;·&nbsp; {$selectedFlight.departure_time} – {$selectedFlight.arrival_time}
          &nbsp;·&nbsp; {fmtDuration($selectedFlight.duration_minutes)}
          &nbsp;·&nbsp; {fmtDate($selectedFlight.departure_date)}
        </span>
      </div>

      {#if !$isLoggedIn}
        <!-- Utilizator neautentificat -->
        <div class="login-required">
          <div class="lock">🔒</div>
          <p>Trebuie să fii autentificat pentru a rezerva.</p>
          <button class="btn-login" on:click={goLogin}>Autentifică-te</button>
          <button class="btn-register" on:click={() => { showBookingModal.set(false); currentPage.set('register') }}>
            Creează cont gratuit
          </button>
        </div>
      {:else}
        <!-- Utilizator autentificat -->
        <div class="user-info">
          <span class="ui-label">Rezervare pentru</span>
          <span class="ui-val">👤 {$currentUser.full_name} &nbsp;·&nbsp; {$currentUser.email}</span>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>Pasageri</label>
            <select bind:value={passengers}>
              {#each [1,2,3,4] as n}<option value={String(n)}>{n}</option>{/each}
            </select>
          </div>
          <div class="form-group">
            <label>Clasă</label>
            <select bind:value={cabin}>
              <option value="economy">Economy</option>
              <option value="business">Business</option>
              <option value="first">First Class</option>
            </select>
          </div>
        </div>

        <div class="total">
          Total: <strong>€{total}</strong>
          <span>({passengers} × €{unitPrice.toFixed(2)})</span>
        </div>

        {#if errorMsg}
          <p class="form-error">{errorMsg}</p>
        {/if}

        <div class="actions">
          <button class="btn-cancel" on:click={close}>Anulează</button>
          <button class="btn-confirm" on:click={submit} disabled={loading}>
            {loading ? 'Se procesează...' : 'Confirmă rezervarea'}
          </button>
        </div>
      {/if}
    </div>
  </div>
{/if}

<style>
  .overlay { position:fixed; inset:0; z-index:200; background:rgba(0,0,0,.75); backdrop-filter:blur(6px); display:flex; align-items:center; justify-content:center; padding:1rem; }
  .modal { background:#0f1e38; border:1px solid rgba(255,255,255,.12); border-radius:20px; padding:2rem; width:100%; max-width:480px; box-shadow:0 40px 100px rgba(0,0,0,.6); animation:pop .25s ease; }
  @keyframes pop{from{opacity:0;transform:scale(.96)}to{opacity:1;transform:scale(1)}}

  h2 { font-family:'Syne',sans-serif; font-size:1.2rem; font-weight:700; margin-bottom:.75rem; }
  .flight-info { background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.1); border-radius:8px; padding:.85rem 1rem; margin-bottom:1.25rem; font-size:.82rem; }
  .flight-info strong { display:block; font-family:'Syne',sans-serif; font-size:.95rem; margin-bottom:.25rem; }
  .flight-info span { color:#94a3b8; line-height:1.6; }

  .login-required { text-align:center; padding:1rem 0; }
  .lock { font-size:2.5rem; margin-bottom:.75rem; }
  .login-required p { color:#94a3b8; font-size:.88rem; margin-bottom:1.25rem; }
  .btn-login { display:block; width:100%; background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.65rem; font-family:'Syne',sans-serif; font-weight:700; cursor:pointer; margin-bottom:.5rem; transition:background .2s; }
  .btn-login:hover { background:#fcd34d; }
  .btn-register { display:block; width:100%; background:none; border:1px solid rgba(255,255,255,.15); color:#94a3b8; border-radius:8px; padding:.65rem; font-family:'DM Sans',sans-serif; cursor:pointer; transition:all .2s; }
  .btn-register:hover { color:#fff; border-color:rgba(255,255,255,.3); }

  .user-info { display:flex; flex-direction:column; gap:.2rem; background:rgba(74,222,128,.06); border:1px solid rgba(74,222,128,.2); border-radius:8px; padding:.75rem 1rem; margin-bottom:1rem; }
  .ui-label { font-size:.68rem; text-transform:uppercase; letter-spacing:.08em; color:#4ade80; }
  .ui-val { font-size:.85rem; color:#e2e8f0; }

  .form-row { display:grid; grid-template-columns:1fr 1fr; gap:.75rem; margin-bottom:.75rem; }
  .form-group { display:flex; flex-direction:column; gap:.3rem; }
  .form-group label { font-size:.68rem; text-transform:uppercase; letter-spacing:.08em; color:#94a3b8; }
  .form-group select { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.1); border-radius:8px; padding:.6rem .85rem; color:#fff; font-family:'DM Sans',sans-serif; font-size:.88rem; outline:none; }

  .total { font-size:.85rem; color:#94a3b8; margin-bottom:.25rem; }
  .total strong { color:#f59e0b; font-size:1rem; }
  .total span { font-size:.78rem; opacity:.7; }
  .form-error { color:#f87171; font-size:.8rem; margin-top:.5rem; }

  .actions { display:flex; gap:.65rem; margin-top:1.25rem; }
  .btn-cancel { flex:1; background:none; border:1px solid rgba(255,255,255,.15); color:#94a3b8; border-radius:8px; padding:.6rem; font-family:'DM Sans',sans-serif; cursor:pointer; transition:all .2s; }
  .btn-cancel:hover { color:#fff; }
  .btn-confirm { flex:2; background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.6rem; font-family:'Syne',sans-serif; font-weight:700; font-size:.9rem; cursor:pointer; transition:all .2s; }
  .btn-confirm:hover:not(:disabled) { background:#fcd34d; }
  .btn-confirm:disabled { opacity:.6; cursor:not-allowed; }
</style>
