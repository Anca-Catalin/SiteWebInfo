<script>
  import { currentPage, apiOnline } from '../../stores/index.js'

  const links = [
    { id: 'home',       label: 'Zboruri' },
    { id: 'airports',   label: 'Aeroporturi' },
    { id: 'my-bookings',label: 'Rezervările mele' },
  ]
</script>

<nav>
  <button class="logo" on:click={() => $currentPage = 'home'}>
    Sky<span>Route</span>
  </button>

  <div class="links">
    {#each links as link}
      <button
        class="nav-link"
        class:active={$currentPage === link.id}
        on:click={() => $currentPage = link.id}
      >
        {link.label}
      </button>
    {/each}
  </div>

  <div class="api-badge" class:online={$apiOnline} class:offline={!$apiOnline}>
    <span class="dot"></span>
    {$apiOnline ? 'API online' : 'API offline'}
  </div>
</nav>

<style>
  nav {
    position: fixed; top: 0; left: 0; right: 0; z-index: 100;
    display: flex; align-items: center; justify-content: space-between;
    padding: 1.1rem 2.5rem;
    background: rgba(10, 22, 40, 0.85);
    backdrop-filter: blur(16px);
    border-bottom: 1px solid rgba(255,255,255,0.08);
  }

  .logo {
    font-family: 'Syne', sans-serif;
    font-size: 1.35rem; font-weight: 800;
    background: none; border: none; cursor: pointer;
    color: #fff; letter-spacing: -0.02em;
  }
  .logo span { color: #f59e0b; }

  .links { display: flex; gap: 0.25rem; }

  .nav-link {
    background: none; border: none;
    color: #94a3b8; font-family: 'DM Sans', sans-serif;
    font-size: 0.875rem; padding: 0.45rem 0.9rem;
    border-radius: 8px; cursor: pointer;
    transition: color 0.2s, background 0.2s;
  }
  .nav-link:hover { color: #fff; background: rgba(255,255,255,0.06); }
  .nav-link.active { color: #fff; background: rgba(255,255,255,0.1); }

  .api-badge {
    display: flex; align-items: center; gap: 0.4rem;
    font-size: 0.72rem; font-family: 'DM Sans', sans-serif;
    padding: 0.3rem 0.75rem; border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.1);
    background: rgba(255,255,255,0.04);
    color: #94a3b8;
  }
  .dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: #94a3b8; transition: background 0.3s;
  }
  .api-badge.online .dot  { background: #4ade80; box-shadow: 0 0 6px #4ade80; }
  .api-badge.offline .dot { background: #f87171; box-shadow: 0 0 6px #f87171; }
  .api-badge.online  { color: #4ade80; border-color: rgba(74,222,128,0.25); }
  .api-badge.offline { color: #f87171; border-color: rgba(248,113,113,0.25); }
</style>
