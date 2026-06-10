<script>
  import { onMount } from 'svelte'
  import { api } from '../api.js'

  let airports = []; let loading = true; let error = ''; let msg = ''
  let showForm = false
  let editAirport = null; let editData = {}
  let form = { code:'', name:'', city:'', country:'' }

  onMount(load)
  async function load() {
    loading = true; error = ''
    try { airports = await api.getAirports() }
    catch (e) { error = e.message }
    finally { loading = false }
  }

  async function add() {
    try { await api.adminCreateAirport(form); msg='Aeroport adăugat.'; showForm=false; form={code:'',name:'',city:'',country:''}; await load() }
    catch(e) { error = e.message }
  }

  function startEdit(a) { editAirport=a; editData={name:a.name, city:a.city, country:a.country} }

  async function saveEdit() {
    try { await api.adminUpdateAirport(editAirport.id, editData); msg='Aeroport actualizat.'; editAirport=null; await load() }
    catch(e) { error=e.message }
  }

  async function del(id, code) {
    if (!confirm(`Ștergi aeroportul ${code}?`)) return
    try { await api.adminDeleteAirport(id); msg='Aeroport șters.'; await load() }
    catch(e) { error=e.message }
  }
</script>

<div class="page">
  <div class="header">
    <h1>Gestionare aeroporturi</h1>
    <button class="add-btn" on:click={() => showForm=!showForm}>{showForm ? '✕ Anulează' : '+ Adaugă aeroport'}</button>
  </div>

  {#if msg}<div class="alert success">✓ {msg}</div>{/if}
  {#if error}<div class="alert error">⚠ {error}</div>{/if}

  {#if showForm}
    <div class="form-card">
      <h3>Aeroport nou</h3>
      <div class="form-grid">
        <div class="fg"><label>Cod IATA</label><input bind:value={form.code} placeholder="OTP" maxlength="4"/></div>
        <div class="fg"><label>Nume</label><input bind:value={form.name} placeholder="Aeroportul Henri Coandă"/></div>
        <div class="fg"><label>Oraș</label><input bind:value={form.city} placeholder="București"/></div>
        <div class="fg"><label>Țară</label><input bind:value={form.country} placeholder="România"/></div>
      </div>
      <button class="save-btn" on:click={add}>Adaugă</button>
    </div>
  {/if}

  {#if editAirport}
    <div class="modal-overlay" on:click={() => editAirport=null}>
      <div class="modal" on:click|stopPropagation>
        <h3>Editează: {editAirport.code}</h3>
        <div class="form-grid">
          <div class="fg"><label>Nume</label><input bind:value={editData.name}/></div>
          <div class="fg"><label>Oraș</label><input bind:value={editData.city}/></div>
          <div class="fg"><label>Țară</label><input bind:value={editData.country}/></div>
        </div>
        <div class="modal-actions">
          <button class="btn-cancel" on:click={() => editAirport=null}>Anulează</button>
          <button class="save-btn" on:click={saveEdit}>Salvează</button>
        </div>
      </div>
    </div>
  {/if}

  {#if loading}
    <div class="loading">Se încarcă...</div>
  {:else}
    <div class="grid">
      {#each airports as a (a.id)}
        <div class="apt-card">
          <div class="code">{a.code}</div>
          <div class="info">
            <div class="apt-name">{a.name}</div>
            <div class="apt-city">{a.city}, {a.country}</div>
          </div>
          <div class="actions">
            <button class="btn-sm" on:click={() => startEdit(a)}>✏</button>
            <button class="btn-sm danger" on:click={() => del(a.id, a.code)}>🗑</button>
          </div>
        </div>
      {/each}
    </div>
  {/if}
</div>

<style>
  .page { max-width:900px; }
  .header { display:flex; justify-content:space-between; align-items:center; margin-bottom:1.25rem; }
  h1 { font-family:'Syne',sans-serif; font-size:1.6rem; font-weight:800; }
  .add-btn { background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.5rem 1.1rem; font-family:'Syne',sans-serif; font-weight:700; font-size:.85rem; cursor:pointer; }
  .alert { padding:.65rem 1rem; border-radius:8px; font-size:.85rem; margin-bottom:1rem; }
  .alert.success { background:rgba(74,222,128,.1); border:1px solid rgba(74,222,128,.25); color:#4ade80; }
  .alert.error   { background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.25); color:#f87171; }
  .loading { color:#94a3b8; padding:2rem 0; }
  .form-card { background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.12); border-radius:14px; padding:1.5rem; margin-bottom:1.5rem; }
  h3 { font-family:'Syne',sans-serif; font-size:1rem; font-weight:700; margin-bottom:1rem; }
  .form-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:.75rem; margin-bottom:1rem; }
  .fg { display:flex; flex-direction:column; gap:.3rem; }
  .fg label { font-size:.68rem; text-transform:uppercase; letter-spacing:.08em; color:#94a3b8; }
  .fg input { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12); border-radius:7px; padding:.55rem .75rem; color:#fff; font-family:'DM Sans',sans-serif; font-size:.85rem; outline:none; }
  .save-btn { background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.6rem 1.5rem; font-family:'Syne',sans-serif; font-weight:700; cursor:pointer; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(300px,1fr)); gap:.75rem; }
  .apt-card { background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.1); border-radius:12px; padding:1rem 1.1rem; display:flex; align-items:center; gap:.85rem; }
  .code { background:rgba(245,158,11,.15); color:#f59e0b; border:1px solid rgba(245,158,11,.3); border-radius:7px; padding:.35rem .65rem; font-family:'Syne',sans-serif; font-size:.95rem; font-weight:800; letter-spacing:.05em; flex-shrink:0; }
  .info { flex:1; }
  .apt-name { font-size:.82rem; font-weight:500; margin-bottom:.15rem; }
  .apt-city { font-size:.72rem; color:#94a3b8; }
  .actions { display:flex; gap:.35rem; }
  .btn-sm { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.1); color:#e2e8f0; border-radius:6px; padding:.3rem .55rem; font-size:.8rem; cursor:pointer; transition:all .2s; }
  .btn-sm.danger { color:#f87171; border-color:rgba(248,113,113,.25); }
  .btn-sm.danger:hover { background:rgba(248,113,113,.12); }
  .modal-overlay { position:fixed; inset:0; background:rgba(0,0,0,.7); backdrop-filter:blur(4px); z-index:100; display:flex; align-items:center; justify-content:center; padding:1rem; }
  .modal { background:#0f1e38; border:1px solid rgba(255,255,255,.15); border-radius:16px; padding:1.75rem; width:100%; max-width:500px; }
  .modal-actions { display:flex; gap:.65rem; margin-top:1rem; }
  .btn-cancel { flex:1; background:none; border:1px solid rgba(255,255,255,.15); color:#94a3b8; border-radius:8px; padding:.6rem; font-family:'DM Sans',sans-serif; cursor:pointer; }
</style>
