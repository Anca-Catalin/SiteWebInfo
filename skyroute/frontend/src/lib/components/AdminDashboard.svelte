<script>
  import { onMount } from 'svelte'
  import { currentPage, currentUser, isLoggedIn } from '../../stores/index.js'
  import { api } from '../api.js'
  import AdminStats from './AdminStats.svelte'
  import AdminUsers from './AdminUsers.svelte'
  import AdminBookings from './AdminBookings.svelte'
  import AdminFlights from './AdminFlights.svelte'
  import AdminAirports from './AdminAirports.svelte'

  let tab = 'stats'

  onMount(() => {
    if (!$isLoggedIn || $currentUser?.role !== 'admin') {
      currentPage.set('home')
    }
  })

  const tabs = [
    { id: 'stats',    label: '📊 Statistici' },
    { id: 'bookings', label: '🎫 Rezervări'  },
    { id: 'users',    label: '👥 Utilizatori'},
    { id: 'flights',  label: '✈ Zboruri'    },
    { id: 'airports', label: '📍 Aeroporturi'},
  ]
</script>

<section class="admin">
  <div class="sidebar">
    <div class="brand">
      <div class="logo">Sky<span>Route</span></div>
      <div class="role-badge">Admin Panel</div>
    </div>

    <nav>
      {#each tabs as t}
        <button class="tab-btn" class:active={tab === t.id} on:click={() => tab = t.id}>
          {t.label}
        </button>
      {/each}
    </nav>

    <div class="sidebar-footer">
      <div class="admin-user">
        <div class="avatar">{$currentUser?.full_name?.[0]}</div>
        <div>
          <div class="admin-name">{$currentUser?.full_name}</div>
          <div class="admin-email">{$currentUser?.email}</div>
        </div>
      </div>
      <button class="back-btn" on:click={() => currentPage.set('home')}>← Site</button>
    </div>
  </div>

  <div class="content">
    {#if tab === 'stats'}
      <AdminStats />
    {:else if tab === 'bookings'}
      <AdminBookings />
    {:else if tab === 'users'}
      <AdminUsers />
    {:else if tab === 'flights'}
      <AdminFlights />
    {:else if tab === 'airports'}
      <AdminAirports />
    {/if}
  </div>
</section>

<style>
  .admin { display:flex; min-height:100vh; }

  .sidebar {
    width:240px; flex-shrink:0;
    background:#070f1d; border-right:1px solid rgba(255,255,255,.08);
    display:flex; flex-direction:column;
    position:fixed; top:0; left:0; bottom:0; z-index:50;
    padding:1.5rem 1rem;
  }
  .brand { margin-bottom:2rem; padding-bottom:1.25rem; border-bottom:1px solid rgba(255,255,255,.08); }
  .logo { font-family:'Syne',sans-serif; font-size:1.25rem; font-weight:800; }
  .logo span { color:#f59e0b; }
  .role-badge { font-size:.65rem; text-transform:uppercase; letter-spacing:.1em; color:#f59e0b; margin-top:.3rem; background:rgba(245,158,11,.1); border:1px solid rgba(245,158,11,.2); border-radius:999px; padding:.2rem .6rem; display:inline-block; }

  nav { flex:1; display:flex; flex-direction:column; gap:.25rem; }
  .tab-btn { background:none; border:none; color:#94a3b8; font-family:'DM Sans',sans-serif; font-size:.85rem; text-align:left; padding:.6rem .85rem; border-radius:8px; cursor:pointer; transition:all .2s; }
  .tab-btn:hover { color:#fff; background:rgba(255,255,255,.06); }
  .tab-btn.active { color:#fff; background:rgba(245,158,11,.12); border-left:2px solid #f59e0b; }

  .sidebar-footer { border-top:1px solid rgba(255,255,255,.08); padding-top:1rem; }
  .admin-user { display:flex; align-items:center; gap:.6rem; margin-bottom:.75rem; }
  .avatar { width:30px; height:30px; border-radius:50%; background:#f59e0b; color:#0a1628; display:flex; align-items:center; justify-content:center; font-family:'Syne',sans-serif; font-weight:700; font-size:.85rem; flex-shrink:0; }
  .admin-name { font-size:.8rem; font-weight:500; color:#fff; }
  .admin-email { font-size:.7rem; color:#64748b; }
  .back-btn { width:100%; background:rgba(255,255,255,.06); border:1px solid rgba(255,255,255,.1); color:#94a3b8; border-radius:8px; padding:.5rem; font-family:'DM Sans',sans-serif; font-size:.8rem; cursor:pointer; transition:all .2s; }
  .back-btn:hover { color:#fff; background:rgba(255,255,255,.1); }

  .content { margin-left:240px; flex:1; padding:2rem; min-height:100vh; background:#0a1628; }
</style>
