<script>
  import { confirmedBooking, showSuccessModal } from '../../stores/index.js'
  import { fmtDuration, fmtDate } from '../../lib/utils.js'

  function close() {
    showSuccessModal.set(false)
    confirmedBooking.set(null)
  }
</script>

{#if $showSuccessModal && $confirmedBooking}
  <div class="overlay" on:click={close} role="dialog" aria-modal="true">
    <div class="modal" on:click|stopPropagation>
      <span class="icon">🎉</span>
      <h2>Rezervare confirmată!</h2>

      <div class="ref">{$confirmedBooking.reference}</div>
      <p class="ref-label">Referința rezervării tale</p>

      <div class="details">
        <div class="row">
          <span>Zbor</span>
          <strong>{$confirmedBooking.flight.airline} {$confirmedBooking.flight.flight_number}</strong>
        </div>
        <div class="row">
          <span>Rută</span>
          <strong>{$confirmedBooking.flight.origin_airport.city} → {$confirmedBooking.flight.destination_airport.city}</strong>
        </div>
        <div class="row">
          <span>Data</span>
          <strong>{fmtDate($confirmedBooking.flight.departure_date)}</strong>
        </div>
        <div class="row">
          <span>Orar</span>
          <strong>{$confirmedBooking.flight.departure_time} → {$confirmedBooking.flight.arrival_time}</strong>
        </div>
        <div class="row">
          <span>Pasageri</span>
          <strong>{$confirmedBooking.passengers} · {$confirmedBooking.cabin_class}</strong>
        </div>
        <div class="row total-row">
          <span>Total plătit</span>
          <strong>€{$confirmedBooking.total_price.toFixed(2)}</strong>
        </div>
      </div>

      <p class="email-note">Confirmarea a fost trimisă la <em>{$confirmedBooking.passenger_email}</em></p>

      <button class="close-btn" on:click={close}>Închide</button>
    </div>
  </div>
{/if}

<style>
  .overlay {
    position:fixed; inset:0; z-index:210; background:rgba(0,0,0,.75);
    backdrop-filter:blur(6px); display:flex; align-items:center; justify-content:center; padding:1rem;
  }
  .modal {
    background:#0f1e38; border:1px solid rgba(255,255,255,.12);
    border-radius:20px; padding:2.25rem; width:100%; max-width:420px;
    text-align:center; box-shadow:0 40px 100px rgba(0,0,0,.6);
    animation:pop .25s ease;
  }
  @keyframes pop { from{opacity:0;transform:scale(.96)} to{opacity:1;transform:scale(1)} }

  .icon { font-size:2.75rem; display:block; margin-bottom:.75rem; }
  h2 { font-family:'Syne',sans-serif; font-size:1.25rem; font-weight:700; margin-bottom:.5rem; }

  .ref { font-family:'Syne',sans-serif; font-size:2rem; font-weight:800; color:#f59e0b; letter-spacing:.12em; margin:.75rem 0 .2rem; }
  .ref-label { font-size:.72rem; color:#94a3b8; text-transform:uppercase; letter-spacing:.08em; margin-bottom:1.25rem; }

  .details {
    background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.1);
    border-radius:12px; padding:1rem; margin-bottom:1.25rem; text-align:left;
  }
  .row { display:flex; justify-content:space-between; padding:.4rem 0; border-bottom:1px solid rgba(255,255,255,.07); font-size:.82rem; }
  .row:last-child { border-bottom:none; }
  .row span { color:#94a3b8; }
  .row strong { color:#fff; }
  .total-row strong { color:#f59e0b; font-size:.95rem; }

  .email-note { font-size:.78rem; color:#94a3b8; margin-bottom:1.5rem; }
  .email-note em { color:#e2e8f0; font-style:normal; }

  .close-btn {
    width:100%; background:#f59e0b; color:#0a1628; border:none;
    border-radius:10px; padding:.7rem; font-family:'Syne',sans-serif;
    font-weight:700; font-size:.95rem; cursor:pointer; transition:background .2s;
  }
  .close-btn:hover { background:#fcd34d; }
</style>
