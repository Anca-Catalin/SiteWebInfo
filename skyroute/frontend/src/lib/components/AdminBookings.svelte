<script>
  import { onMount } from 'svelte'
  import { api } from '../api.js'
  import { fmtDate } from '../utils.js'

  let bookings = []; let loading = true; let error = ''; let msg = ''
  let filter = 'all' // 'all' | 'active' | 'cancelled'

  onMount(load)
  async function load() {
    loading = true; error = ''
    try { bookings = await api.adminGetBookings() }
    catch (e) { error = e.message }
    finally { loading = false }
  }

  async function cancel(ref) {
    if (!confirm(`Anulezi rezervarea ${ref}?`)) return
    try { await api.adminCancelBooking(ref); msg = `Rezervarea ${ref} anulată.`; await load() }
    catch (e) { error = e.message }
  }

  $: filtered = filter === 'all' ? bookings
    : filter === 'active'    ? bookings.filter(b => !b.is_cancelled)
    : bookings.filter(b => b.is_cancelled)
</script>

<div class="page">
  <div class="header">
    <h1>Toate rezervările</h1>
    <div class="filters">
      {#each [['all','Toate'],['active','Active'],['cancelled','Anulate']] as [val,lbl]}
        <button class="filter-btn" class:active={filter===val} on:click={() => filter=val}>{lbl}</button>
      {/each}
    </div>
  </div>

  {#if msg}<div class="alert success">✓ {msg}</div>{/if}
  {#if error}<div class="alert error">⚠ {error}</div>{/if}

  {#if loading}
    <div class="loading">Se încarcă...</div>
  {:else if !filtered.length}
    <div class="empty">Nu există rezervări.</div>
  {:else}
    <div class="count">{filtered.length} rezervări</div>
    <div class="table-wrap">
      <table>
        <thead><tr>
          <th>Referință</th><th>Pasager</th><th>Zbor</th><th>Rută</th><th>Data</th><th>Total</th><th>Status</th><th></th>
        </tr></thead>
        <tbody>
          {#each filtered as b (b.id)}
            <tr>
              <td><span class="ref">{b.reference}</span></td>
              <td>
                <div>{b.passenger_name}</div>
                <div class="muted small">{b.passenger_email}</div>
              </td>
              <td class="muted">{b.flight.airline}<br><span class="small">{b.flight.flight_number}</span></td>
              <td>{b.flight.origin_airport.code} → {b.flight.destination_airport.code}</td>
              <td class="muted small">{fmtDate(b.flight.departure_date)}</td>
              <td class="accent">€{b.total_price.toFixed(2)}</td>
              <td>
                <span class="status" class:active={!b.is_cancelled} class:cancelled={b.is_cancelled}>
                  {b.is_cancelled ? 'Anulat' : 'Activ'}
                </span>
              </td>
              <td>
                {#if !b.is_cancelled}
                  <button class="btn-sm danger" on:click={() => cancel(b.reference)}>Anulează</button>
                {/if}
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</div>

<style>
  .page { max-width:1100px; }
  .header { display:flex; justify-content:space-between; align-items:center; margin-bottom:1.25rem; flex-wrap:wrap; gap:.75rem; }
  h1 { font-family:'Syne',sans-serif; font-size:1.6rem; font-weight:800; }
  .filters { display:flex; gap:.4rem; }
  .filter-btn { background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.1); color:#94a3b8; border-radius:8px; padding:.35rem .85rem; font-size:.8rem; font-family:'DM Sans',sans-serif; cursor:pointer; transition:all .2s; }
  .filter-btn.active { background:rgba(245,158,11,.12); color:#f59e0b; border-color:rgba(245,158,11,.3); }
  .alert { padding:.65rem 1rem; border-radius:8px; font-size:.85rem; margin-bottom:1rem; }
  .alert.success { background:rgba(74,222,128,.1); border:1px solid rgba(74,222,128,.25); color:#4ade80; }
  .alert.error   { background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.25); color:#f87171; }
  .loading,.empty { color:#94a3b8; padding:2rem 0; }
  .count { font-size:.78rem; color:#64748b; margin-bottom:.75rem; }
  .table-wrap { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; font-size:.83rem; }
  th { text-align:left; padding:.6rem .85rem; font-size:.68rem; text-transform:uppercase; letter-spacing:.08em; color:#64748b; border-bottom:1px solid rgba(255,255,255,.08); }
  td { padding:.7rem .85rem; border-bottom:1px solid rgba(255,255,255,.06); vertical-align:top; }
  tr:hover td { background:rgba(255,255,255,.03); }
  .ref { font-family:'Syne',sans-serif; font-weight:700; color:#f59e0b; letter-spacing:.06em; }
  .muted { color:#94a3b8; }
  .small { font-size:.75rem; }
  .accent { color:#f59e0b; font-weight:600; }
  .status { font-size:.72rem; padding:.2rem .55rem; border-radius:999px; }
  .status.active    { background:rgba(74,222,128,.1); color:#4ade80; }
  .status.cancelled { background:rgba(248,113,113,.1); color:#f87171; }
  .btn-sm { background:transparent; border:1px solid rgba(248,113,113,.25); color:#f87171; border-radius:6px; padding:.3rem .65rem; font-size:.75rem; cursor:pointer; transition:all .2s; white-space:nowrap; }
  .btn-sm:hover { background:rgba(248,113,113,.12); }
  .btn-sm.danger { color:#f87171; }
</style>
