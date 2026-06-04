<script>
  import { selectedFlight, showBookingModal, searchParams } from '../../stores/index.js'
  import { fmtDuration, initials, airlineColors } from '../../lib/utils.js'

  export let flight
  export let isBest = false

  const cabin = $searchParams.cabin || 'economy'
  const priceKey = { economy: 'price_economy', business: 'price_business', first: 'price_first' }[cabin] || 'price_economy'
  const price = flight[priceKey]
  const [bg, fg] = airlineColors(flight.airline)

  function book() {
    selectedFlight.set(flight)
    showBookingModal.set(true)
  }
</script>

<div class="card" class:featured={isBest} on:click={book} role="button" tabindex="0"
     on:keydown={e => e.key === 'Enter' && book()}>

  <!-- Airline -->
  <div class="airline">
    <div class="logo" style="background:{bg}; color:{fg}">{initials(flight.airline)}</div>
    <div>
      <div class="name">{flight.airline}</div>
      <div class="num">{flight.flight_number}</div>
      {#if isBest}<span class="badge">Cel mai ieftin</span>{/if}
    </div>
  </div>

  <!-- Dep time -->
  <div class="time-block">
    <div class="time">{flight.departure_time}</div>
    <div class="apt">{flight.origin_airport.code}</div>
  </div>

  <!-- Route -->
  <div class="route-mid">
    <div class="dur">{fmtDuration(flight.duration_minutes)}</div>
    <div class="line"><span class="plane">✈</span></div>
    <div class="stops" class:direct={flight.stops === 0}>
      {flight.stops === 0 ? 'Direct' : `${flight.stops} escală`}
    </div>
  </div>

  <!-- Arr time -->
  <div class="time-block">
    <div class="time">{flight.arrival_time}</div>
    <div class="apt">{flight.destination_airport.code}</div>
  </div>

  <!-- Price + CTA -->
  <div class="right">
    <div>
      <div class="price">€{price.toFixed(0)}</div>
      <div class="price-lbl">per persoană</div>
    </div>
    <button class="book-btn" on:click|stopPropagation={book}>Rezervă</button>
  </div>
</div>

<style>
  .card {
    background: rgba(255,255,255,.04);
    border: 1px solid rgba(255,255,255,.1);
    border-radius: 14px; padding: 1.35rem 1.6rem;
    margin-bottom: .85rem;
    display: grid; grid-template-columns: 1.1fr auto 1fr auto auto;
    align-items: center; gap: 1.25rem;
    cursor: pointer; transition: all .2s;
    animation: fadeUp .35s ease both;
  }
  @keyframes fadeUp { from { opacity:0; transform:translateY(14px); } to { opacity:1; transform:none; } }
  .card:hover { border-color: rgba(255,255,255,.22); background: rgba(255,255,255,.07); transform: translateY(-2px); }
  .card.featured { border-color: rgba(245,158,11,.4); }

  .airline { display: flex; align-items: center; gap: .65rem; }
  .logo { width: 34px; height: 34px; border-radius: 7px; display: flex; align-items: center; justify-content: center; font-family:'Syne',sans-serif; font-size: .62rem; font-weight: 700; flex-shrink: 0; }
  .name { font-size: .85rem; font-weight: 500; }
  .num  { font-size: .7rem; color: #94a3b8; }
  .badge { display:inline-block; font-size:.6rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; background:rgba(245,158,11,.15); color:#f59e0b; border:1px solid rgba(245,158,11,.3); border-radius:999px; padding:.18rem .55rem; margin-top:.25rem; }

  .time-block { text-align: center; }
  .time { font-family:'Syne',sans-serif; font-size: 1.3rem; font-weight: 700; }
  .apt  { font-size: .7rem; color: #94a3b8; text-transform: uppercase; letter-spacing: .05em; margin-top: .1rem; }

  .route-mid { display:flex; flex-direction:column; align-items:center; gap:.25rem; min-width:80px; }
  .dur  { font-size: .72rem; color: #94a3b8; }
  .line { width: 100%; height: 1px; background: rgba(255,255,255,.15); position: relative; }
  .plane { position:absolute; right:-6px; top:50%; transform:translateY(-50%); color:#f59e0b; font-size:.7rem; }
  .stops { font-size: .68rem; color: #f59e0b; }
  .stops.direct { color: #4ade80; }

  .right { display: flex; flex-direction: column; align-items: flex-end; gap: .45rem; }
  .price { font-family:'Syne',sans-serif; font-size: 1.45rem; font-weight: 800; color: #f59e0b; }
  .price-lbl { font-size: .68rem; color: #94a3b8; text-align: right; }
  .book-btn {
    background: transparent; border: 1px solid rgba(255,255,255,.15);
    color: #fff; border-radius: 8px; padding: .5rem 1.1rem;
    font-family:'DM Sans',sans-serif; font-size: .82rem; font-weight: 500;
    cursor: pointer; transition: all .2s; white-space: nowrap;
  }
  .book-btn:hover, .featured .book-btn { background: #f59e0b; color: #0a1628; border-color: #f59e0b; }
</style>
