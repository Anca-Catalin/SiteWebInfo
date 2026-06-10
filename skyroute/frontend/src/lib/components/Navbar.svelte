<script>
  import { currentPage, apiOnline, isLoggedIn, currentUser, authToken } from '../../stores/index.js'

  function logout() {
    authToken.set(null); currentUser.set(null); currentPage.set('home')
  }
  $: isAdmin = $currentUser?.role === 'admin'
</script>

<nav>
  <button class="logo" on:click={() => $currentPage = 'home'}>Sky<span>Route</span></button>

  <div class="links">
    <button class="nav-link" class:active={$currentPage==='home'}     on:click={() => $currentPage='home'}>Zboruri</button>
    <button class="nav-link" class:active={$currentPage==='airports'} on:click={() => $currentPage='airports'}>Aeroporturi</button>
    {#if $isLoggedIn}
      <button class="nav-link" class:active={$currentPage==='my-bookings'} on:click={() => $currentPage='my-bookings'}>Rezervările mele</button>
    {/if}
    {#if isAdmin}
      <button class="nav-link admin-link" class:active={$currentPage==='admin'} on:click={() => $currentPage='admin'}>
        👑 Admin Panel
      </button>
    {/if}
  </div>

  <div class="right">
    <div class="api-badge" class:online={$apiOnline} class:offline={!$apiOnline}>
      <span class="dot"></span>{$apiOnline ? 'API online' : 'API offline'}
    </div>
    {#if $isLoggedIn}
      <div class="user-menu">
        <span class="user-name">👤 {$currentUser?.full_name?.split(' ')[0]}</span>
        <button class="logout-btn" on:click={logout}>Delogare</button>
      </div>
    {:else}
      <button class="auth-btn" on:click={() => $currentPage='login'}>Autentificare</button>
    {/if}
  </div>
</nav>

<style>
  nav { position:fixed; top:0; left:0; right:0; z-index:100; display:flex; align-items:center; justify-content:space-between; padding:1.1rem 2.5rem; background:rgba(10,22,40,.9); backdrop-filter:blur(16px); border-bottom:1px solid rgba(255,255,255,.08); }
  .logo { font-family:'Syne',sans-serif; font-size:1.35rem; font-weight:800; background:none; border:none; cursor:pointer; color:#fff; letter-spacing:-.02em; }
  .logo span { color:#f59e0b; }
  .links { display:flex; gap:.25rem; }
  .nav-link { background:none; border:none; color:#94a3b8; font-family:'DM Sans',sans-serif; font-size:.875rem; padding:.45rem .9rem; border-radius:8px; cursor:pointer; transition:all .2s; }
  .nav-link:hover { color:#fff; background:rgba(255,255,255,.06); }
  .nav-link.active { color:#fff; background:rgba(255,255,255,.1); }
  .admin-link { color:#f59e0b !important; }
  .admin-link:hover, .admin-link.active { background:rgba(245,158,11,.12) !important; }
  .right { display:flex; align-items:center; gap:.75rem; }
  .api-badge { display:flex; align-items:center; gap:.4rem; font-size:.72rem; padding:.3rem .75rem; border-radius:999px; border:1px solid rgba(255,255,255,.1); background:rgba(255,255,255,.04); color:#94a3b8; }
  .dot { width:7px; height:7px; border-radius:50%; background:#94a3b8; transition:background .3s; }
  .api-badge.online .dot  { background:#4ade80; box-shadow:0 0 6px #4ade80; }
  .api-badge.offline .dot { background:#f87171; box-shadow:0 0 6px #f87171; }
  .api-badge.online  { color:#4ade80; border-color:rgba(74,222,128,.25); }
  .api-badge.offline { color:#f87171; border-color:rgba(248,113,113,.25); }
  .user-menu { display:flex; align-items:center; gap:.6rem; }
  .user-name { font-size:.82rem; color:#e2e8f0; }
  .logout-btn { background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.15); color:#94a3b8; border-radius:8px; padding:.35rem .85rem; font-family:'DM Sans',sans-serif; font-size:.78rem; cursor:pointer; transition:all .2s; }
  .logout-btn:hover { color:#fff; }
  .auth-btn { background:#f59e0b; color:#0a1628; border:none; border-radius:8px; padding:.45rem 1.1rem; font-family:'Syne',sans-serif; font-weight:700; font-size:.82rem; cursor:pointer; }
  .auth-btn:hover { background:#fcd34d; }
</style>
