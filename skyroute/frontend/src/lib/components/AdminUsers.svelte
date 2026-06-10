<script>
  import { onMount } from 'svelte'
  import { api } from '../api.js'

  let users = []; let loading = true; let error = ''; let msg = ''

  onMount(load)
  async function load() {
    loading = true; error = ''
    try { users = await api.adminGetUsers() }
    catch (e) { error = e.message }
    finally { loading = false }
  }

  async function toggleRole(u) {
    const newRole = u.role === 'admin' ? 'user' : 'admin'
    if (!confirm(`Schimbi rolul lui ${u.full_name} la ${newRole}?`)) return
    try { await api.adminSetRole(u.id, newRole); msg = 'Rol actualizat.'; await load() }
    catch (e) { error = e.message }
  }

  async function toggleActive(u) {
    const action = u.is_active ? 'blochezi' : 'deblochezi'
    if (!confirm(`Vrei să ${action} contul lui ${u.full_name}?`)) return
    try { await api.adminSetActive(u.id, !u.is_active); msg = 'Status actualizat.'; await load() }
    catch (e) { error = e.message }
  }
</script>

<div class="page">
  <h1>Gestionare utilizatori</h1>
  {#if msg}<div class="alert success">✓ {msg}</div>{/if}
  {#if error}<div class="alert error">⚠ {error}</div>{/if}

  {#if loading}
    <div class="loading">Se încarcă...</div>
  {:else}
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>ID</th><th>Nume</th><th>Email</th><th>Rol</th><th>Verificat</th><th>Status</th><th>Acțiuni</th>
          </tr>
        </thead>
        <tbody>
          {#each users as u (u.id)}
            <tr class:blocked={!u.is_active}>
              <td class="id">#{u.id}</td>
              <td><strong>{u.full_name}</strong></td>
              <td class="muted">{u.email}</td>
              <td>
                <span class="badge" class:admin={u.role==='admin'} class:user={u.role==='user'}>
                  {u.role === 'admin' ? '👑 Admin' : '👤 User'}
                </span>
              </td>
              <td>{u.is_verified ? '✅' : '⏳'}</td>
              <td>
                <span class="status" class:active={u.is_active} class:blocked={!u.is_active}>
                  {u.is_active ? 'Activ' : 'Blocat'}
                </span>
              </td>
              <td class="actions">
                <button class="btn-sm" on:click={() => toggleRole(u)}>
                  {u.role === 'admin' ? 'Revocă admin' : 'Fă admin'}
                </button>
                <button class="btn-sm danger" on:click={() => toggleActive(u)}>
                  {u.is_active ? 'Blochează' : 'Deblochează'}
                </button>
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</div>

<style>
  .page { max-width:1000px; }
  h1 { font-family:'Syne',sans-serif; font-size:1.6rem; font-weight:800; margin-bottom:1.25rem; }
  .alert { padding:.65rem 1rem; border-radius:8px; font-size:.85rem; margin-bottom:1rem; }
  .alert.success { background:rgba(74,222,128,.1); border:1px solid rgba(74,222,128,.25); color:#4ade80; }
  .alert.error   { background:rgba(248,113,113,.1); border:1px solid rgba(248,113,113,.25); color:#f87171; }
  .loading { color:#94a3b8; padding:2rem 0; }
  .table-wrap { overflow-x:auto; }
  table { width:100%; border-collapse:collapse; font-size:.85rem; }
  th { text-align:left; padding:.65rem .9rem; font-size:.7rem; text-transform:uppercase; letter-spacing:.08em; color:#64748b; border-bottom:1px solid rgba(255,255,255,.08); }
  td { padding:.75rem .9rem; border-bottom:1px solid rgba(255,255,255,.06); }
  tr:hover td { background:rgba(255,255,255,.03); }
  tr.blocked td { opacity:.55; }
  .id { color:#64748b; font-size:.78rem; }
  .muted { color:#94a3b8; }
  .badge { font-size:.72rem; padding:.2rem .6rem; border-radius:999px; font-weight:600; }
  .badge.admin { background:rgba(245,158,11,.15); color:#f59e0b; border:1px solid rgba(245,158,11,.3); }
  .badge.user  { background:rgba(148,163,184,.1); color:#94a3b8; border:1px solid rgba(148,163,184,.2); }
  .status { font-size:.75rem; padding:.2rem .6rem; border-radius:999px; }
  .status.active  { background:rgba(74,222,128,.1); color:#4ade80; }
  .status.blocked { background:rgba(248,113,113,.1); color:#f87171; }
  .actions { display:flex; gap:.4rem; }
  .btn-sm { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12); color:#e2e8f0; border-radius:6px; padding:.3rem .65rem; font-size:.75rem; font-family:'DM Sans',sans-serif; cursor:pointer; transition:all .2s; white-space:nowrap; }
  .btn-sm:hover { background:rgba(255,255,255,.14); }
  .btn-sm.danger { color:#f87171; border-color:rgba(248,113,113,.25); }
  .btn-sm.danger:hover { background:rgba(248,113,113,.12); }
</style>
