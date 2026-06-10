<script>
  import { onMount } from 'svelte'
  import { api } from '../api.js'
  import { fmtDate } from '../utils.js'

  let flights = []; let airports = []; let loading = true; let error = ''; let msg = ''
  let showForm = false
  let editFlight = null  // zbor selectat pentru editare preț/locuri
  let editData = {}

  // Form adăugare zbor nou
  let form = { flight_number:'', airline:'', origin_id:'', destination_id:'',
    departure_time:'', arrival_time:'', duration_minutes:'', departure_date:'',
    price_economy:'', price_business:'', price_first:'', seats_available:150, stops:0 }

  onMount(load)
  async function load() {
    loading = true; error = ''
    try {
      [flights, airports] = await Promise.all([
        api.adminGetFlights(), api.getAirports()
      ])
    } catch (e) { error = e.message }
    finally { loading = false }
  }

  async function addFlight() {
    error = ''
    try {
      await api.adminCreateFlight({
        ...form,
        origin_id: parseInt(form.origin_id),
        destination_id: parseInt(form.destination_id),
        duration_minutes: parseInt(form.duration_minutes),
        price_economy: parseFloat(form.price_economy),
        price_business: parseFloat(form.price_business),
        price_first: parseFloat(form.price_first),
        seats_available: parseInt(form.seats_available),
        stops: parseInt(form.stops),
      })
      msg = 'Zbor adăugat cu succes.'
      showForm = false
      form = { flight_number:'', airline:'', origin_id:'', destination_id:'',
        departure_time:'', arrival_time:'', duration_minutes:'', departure_date:'',
        price_economy:'', price_business:'', price_first:'', seats_available:150, stops:0 }
      await load()
    } catch (e) { error = e.message }
  }

  function startEdit(f) {
    editFlight = f
    editData = { price_economy: f.price_economy, price_business: f.price_business,
                 price_first: f.price_first, seats_available: f.seats_available }
  }

  async function saveEdit() {
    try {
      await api.adminUpdateFlight(editFlight.id, editData)
      msg = 'Zbor actualizat.'; editFlight = null; await load()
    } catch (e) { error = e.message }
  }

  async function deleteFlight(id, fn) {
    if (!confirm(`Ștergi zborul ${fn}?`)) return
    try { await api.adminDeleteFlight(id); msg = 'Zbor șters.'; await load() }
    catch (e) { error = e.message }
  }

  // Afișăm doar zboruri din viitor (primele 50)
  $: upcoming = flights.filter(f => new Date(f.departure_date) >= new Date()).slice(0, 50)
</script>

<div class="page">
  <div class="header">
    <h1>Gestionare zboruri</h1>
    <button class="add-btn" on:click={() => showForm = !showForm}>
      {showForm ? '✕ Anulează' : '+ Adaugă zbor'}
    </button>
  </div>

  {#if msg}<div class="alert success">✓ {msg}</div>{/if}
  {#if error}<div class="alert error">⚠ {error}</div>{/if}

  <!-- FORM ADĂUGARE -->
  {#if showForm}
    <div class="form-card">
      <h3>Zbor nou</h3>
      <div class="form-grid">
        <div class="fg"><label>Nr. zbor</label><input bind:value={form.flight_number} placeholder="W6 1234"/></div>
        <div class="fg"><label>Companie</label><input bind:value={form.airline} placeholder="Wizz Air"/></div>
        <div class="fg"><label>Origine</label>
          <select bind:value={form.origin_id}>
            <option value="">Selectează...</option>
            {#each airports as a}<option value={a.id}>{a.code} — {a.city}</option>{/each}
          </select>
        </div>
        <div class="fg"><label>Destinație</label>
          <select bind:value={form.destination_id}>
            <option value="">Selectează...</option>
            {#each airports as a}<option value={a.id}>{a.code} — {a.city}</option>{/each}
          </select>
        </div>
        <div class="fg"><label>Plecare</label><input bind:value={form.departure_time} placeholder="06:15"/></div>
        <div class="fg"><label>Sosire</label><input bind:value={form.arrival_time} placeholder="09:35"/></div>
        <div class="fg"><label>Durată (min)</label><input type="number" bind:value={form.duration_minutes} placeholder="200"/></div>
        <div class="fg"><label>Data</label><input type="date" bind:value={form.departure_date}/></div>
        <div class="fg"><label>Preț Economy (€)</label><input type="number" bind:value={form.price_economy} placeholder="89"/></div>
        <div class="fg"><label>Preț Business (€)</label><input type="number" bind:value={form.price_business} placeholder="249"/></div>
        <div class="fg"><label>Preț First (€)</label><input type="number" bind:value={form.price_first} placeholder="399"/></div>
        <div class="fg"><label>Locuri</label><input type="number" bind:value={form.seats_available} placeholder="150"/></div>
        <div class="fg"><label>Escale</label><input type="number" bind:value={form.stops} placeholder="0"/></div>
      </div>
      <button class="save-btn" on:click={addFlight}>Adaugă zbor</button>
    </div>
  {/if}

  <!-- MODAL EDITARE -->
  {#if editFlight}
    <div class="modal-overlay" on:click={() => editFlight=null}>
      <div class="modal" on:click|stopPropagation>
        <h3>Editează: {editFlight.airline} {editFlight.flight_number}</h3>
        <div class="form-grid">
          <div class="fg"><label>Preț Economy (€)</label><input type="number" bind:value={editData.price_economy}/></div>
          <div class="fg"><label>Preț Business (€)</label><input type="number" bind:value={editData.price_business}/></div>
          <div class="fg"><label>Preț First (€)</label><input type="number" bind:value={editData.price_first}/></div>
          <div class="fg"><label>Locuri disponibile</label><input type="number" bind:value={editData.seats_available}/></div>
        </div>
        <div class="modal-actions">
          <button class="btn-cancel" on:click={() => editFlight=null}>Anulează</button>
          <button class="save-btn" on:click={saveEdit}>Salvează</button>
        </div>
      </div>
    </div>
  {/if}

  {#if loading}
    <div class="loading">Se încarcă...</div>
  {:else}
    <div class="count">Afișând {upcoming.length} zboruri viitoare</div>
    <div class="table-wrap">
      <table>
        <thead><tr><th>Zbor</th><th>Companie</th><th>Rută</th><th>Data</th><th>Orar</th><th>Economy</th><th>Locuri</th><th>Acțiuni</th></tr></thead>
        <tbody>
          {#each upcoming as f (f.id)}
            <tr>
              <td><span class="fn">{f.flight_number}</span></td>
              <td>{f.airline}</td>
              <td><strong>{f.origin_airport.code}</strong> → <strong>{f.destination_airport.code}</strong></td>
              <td class="muted small">{fmtDate(f.departure_date)}</td>
              <td class="muted">{f.departure_time} – {f.arrival_time}</td>
              <td class="accent">€{f.price_economy.toFixed(0)}</td>
              <td class:low={f.seats_available < 20}>{f.seats_available}</td>
              <td class="actions">
                <button class="btn-sm" on:click={() => startEdit(f)}>Editează</button>
                <button class="btn-sm danger" on:click={() => deleteFlight(f.id, f.flight_number)}>Șterge</button>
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
  .header { display:flex; justify-content:space-between; align-items:center; margin-bottom:1.25rem; }
  h1 { font-family:'Syne',sans-serif; font-size:1.6rem; font-weight:800; }
  .add-btn { background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.5rem 1.1rem; font-family:'Syne',sans-serif; font-weight:700; font-size:.85rem; cursor:pointer; }
  .add-btn:hover { background:#fcd34d; }
  .alert { padding:.65rem 1rem; border-radius:8px; font-size:.85rem; margin-bottom:1rem; }
  .alert.success { background:rgba(74,222,128,.1); border:1px solid rgba(74,222,128,.25); color:#4ade80; }
  .alert.error   { background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.25); color:#f87171; }
  .loading,.count { color:#94a3b8; padding:.5rem 0; font-size:.82rem; }
  .form-card { background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.12); border-radius:14px; padding:1.5rem; margin-bottom:1.5rem; }
  h3 { font-family:'Syne',sans-serif; font-size:1rem; font-weight:700; margin-bottom:1rem; }
  .form-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.75rem; margin-bottom:1rem; }
  .fg { display:flex; flex-direction:column; gap:.3rem; }
  .fg label { font-size:.68rem; text-transform:uppercase; letter-spacing:.08em; color:#94a3b8; }
  .fg input, .fg select { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12); border-radius:7px; padding:.55rem .75rem; color:#fff; font-family:'DM Sans',sans-serif; font-size:.85rem; outline:none; }
  .save-btn { background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.6rem 1.5rem; font-family:'Syne',sans-serif; font-weight:700; cursor:pointer; }
  .table-wrap { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; font-size:.83rem; }
  th { text-align:left; padding:.6rem .85rem; font-size:.68rem; text-transform:uppercase; letter-spacing:.08em; color:#64748b; border-bottom:1px solid rgba(255,255,255,.08); }
  td { padding:.7rem .85rem; border-bottom:1px solid rgba(255,255,255,.06); }
  tr:hover td { background:rgba(255,255,255,.03); }
  .fn { font-family:'Syne',sans-serif; font-weight:700; color:#e2e8f0; }
  .muted { color:#94a3b8; } .small { font-size:.78rem; }
  .accent { color:#f59e0b; font-weight:600; }
  .low { color:#f87171; font-weight:600; }
  .actions { display:flex; gap:.4rem; }
  .btn-sm { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12); color:#e2e8f0; border-radius:6px; padding:.3rem .65rem; font-size:.75rem; font-family:'DM Sans',sans-serif; cursor:pointer; transition:all .2s; white-space:nowrap; }
  .btn-sm:hover { background:rgba(255,255,255,.14); }
  .btn-sm.danger { color:#f87171; border-color:rgba(248,113,113,.25); }
  .btn-sm.danger:hover { background:rgba(248,113,113,.12); }
  .modal-overlay { position:fixed; inset:0; background:rgba(0,0,0,.7); backdrop-filter:blur(4px); z-index:100; display:flex; align-items:center; justify-content:center; padding:1rem; }
  .modal { background:#0f1e38; border:1px solid rgba(255,255,255,.15); border-radius:16px; padding:1.75rem; width:100%; max-width:700px; box-sizing:border-box; }
  .modal .form-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
  .modal-actions { display:flex; gap:.65rem; margin-top:1rem; }
  .btn-cancel { flex:1; background:none; border:1px solid rgba(255,255,255,.15); color:#94a3b8; border-radius:8px; padding:.6rem; font-family:'DM Sans',sans-serif; cursor:pointer; }

  @media (max-width:640px) {
    .form-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
    .modal .form-grid { grid-template-columns:1fr; }
    .modal-actions { flex-direction:column; }
  }

  @media (max-width:460px) {
    .form-grid { grid-template-columns:1fr; }
  }
</style>
