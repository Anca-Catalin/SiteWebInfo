<script>
  import { onMount } from 'svelte'
  import { currentPage } from '../../stores/index.js'
  import { api } from '../api.js'

  let status = 'loading' // 'loading' | 'success' | 'error'
  let message = ''

  onMount(async () => {
    const params = new URLSearchParams(window.location.search)
    const token  = params.get('token')

    if (!token) {
      status = 'error'
      message = 'Token lipsă din URL.'
      return
    }

    try {
      const res = await api.verify(token)
      message = res.message
      status  = 'success'
      // Curăță query string din URL
      window.history.replaceState({}, '', '/')
    } catch (e) {
      status  = 'error'
      message = e.message
    }
  })
</script>

<section class="page">
  <div class="card">
    <div class="logo">Sky<span>Route</span></div>

    {#if status === 'loading'}
      <div class="loading">
        <span class="dot"></span><span class="dot"></span><span class="dot"></span>
        <span>Se verifică contul...</span>
      </div>

    {:else if status === 'success'}
      <div class="icon">✅</div>
      <h2>Email confirmat!</h2>
      <p class="sub">{message}</p>
      <button class="btn" on:click={() => currentPage.set('login')}>
        Mergi la autentificare
      </button>

    {:else}
      <div class="icon">❌</div>
      <h2>Link invalid</h2>
      <p class="sub">{message}</p>
      <button class="btn" on:click={() => currentPage.set('home')}>
        Înapoi acasă
      </button>
    {/if}
  </div>
</section>

<style>
  .page { min-height:100vh; display:flex; align-items:center; justify-content:center; padding:2rem; }
  .card {
    background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.1);
    border-radius:20px; padding:2.5rem; width:100%; max-width:400px;
    text-align:center; backdrop-filter:blur(20px);
    box-shadow:0 32px 80px rgba(0,0,0,.5);
  }
  .logo { font-family:'Syne',sans-serif; font-size:1.5rem; font-weight:800; margin-bottom:1.5rem; }
  .logo span { color:#f59e0b; }
  .icon { font-size:3rem; margin-bottom:1rem; }
  h2 { font-family:'Syne',sans-serif; font-size:1.3rem; font-weight:700; margin-bottom:.5rem; }
  .sub { color:#94a3b8; font-size:.88rem; margin-bottom:1.5rem; line-height:1.6; }

  .loading { display:flex; align-items:center; justify-content:center; gap:.5rem; padding:2rem 0; color:#94a3b8; }
  .dot { width:7px; height:7px; border-radius:50%; background:#f59e0b; animation:bounce 1.2s infinite; }
  .dot:nth-child(2){animation-delay:.2s} .dot:nth-child(3){animation-delay:.4s}
  @keyframes bounce{0%,80%,100%{transform:scale(0)}40%{transform:scale(1)}}

  .btn {
    background:#f59e0b; color:#0a1628; border:none; border-radius:10px;
    padding:.7rem 2rem; font-family:'Syne',sans-serif; font-weight:700;
    cursor:pointer; transition:background .2s;
  }
  .btn:hover { background:#fcd34d; }
</style>
