<script>
  import { currentPage, authToken, currentUser } from '../../stores/index.js'
  import { api } from '../api.js'

  export let mode = 'login' // 'login' | 'register'

  let email = '', password = '', fullName = ''
  let loading = false
  let error = ''
  let success = ''

  async function handleSubmit() {
    error = ''; success = ''; loading = true
    try {
      if (mode === 'register') {
        await api.register({ email, password, full_name: fullName })
        success = 'Cont creat! Verifică emailul pentru a confirma contul.'
        email = ''; password = ''; fullName = ''
      } else {
        const data = await api.login({ email, password })
        authToken.set(data.access_token)
        currentUser.set(data.user)
        currentPage.set('home')
      }
    } catch (e) {
      error = e.message
    } finally {
      loading = false
    }
  }

  function logout() {
    authToken.set(null)
    currentUser.set(null)
    currentPage.set('home')
  }
</script>

<section class="page">
  <div class="card">
    <div class="logo">Sky<span>Route</span></div>

    {#if mode === 'login'}
      <h2>Bine ai revenit</h2>
      <p class="sub">Autentifică-te pentru a accesa rezervările tale</p>
    {:else}
      <h2>Creează cont</h2>
      <p class="sub">Înregistrează-te gratuit pentru a rezerva zboruri</p>
    {/if}

    {#if error}
      <div class="alert error">{error}</div>
    {/if}
    {#if success}
      <div class="alert success">{success}</div>
    {/if}

    <div class="form">
      {#if mode === 'register'}
        <div class="form-group">
          <label>Prenume și Nume</label>
          <input bind:value={fullName} placeholder="Ion Popescu" />
        </div>
      {/if}

      <div class="form-group">
        <label>Email</label>
        <input type="email" bind:value={email} placeholder="ion@example.com"
               on:keydown={e => e.key === 'Enter' && handleSubmit()} />
      </div>

      <div class="form-group">
        <label>Parolă</label>
        <input type="password" bind:value={password} placeholder="Minim 6 caractere"
               on:keydown={e => e.key === 'Enter' && handleSubmit()} />
      </div>

      <button class="submit-btn" on:click={handleSubmit} disabled={loading}>
        {#if loading}
          Se procesează...
        {:else if mode === 'login'}
          Autentifică-te
        {:else}
          Creează cont
        {/if}
      </button>
    </div>

    <div class="switch">
      {#if mode === 'login'}
        Nu ai cont?
        <button on:click={() => { mode = 'register'; error = ''; success = '' }}>Înregistrează-te</button>
      {:else}
        Ai deja cont?
        <button on:click={() => { mode = 'login'; error = ''; success = '' }}>Autentifică-te</button>
      {/if}
    </div>

    <button class="back-link" on:click={() => currentPage.set('home')}>← Înapoi la pagina principală</button>
  </div>
</section>

<style>
  .page {
    min-height: 100vh; display: flex; align-items: center;
    justify-content: center; padding: 2rem;
  }
  .card {
    background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1);
    border-radius: 20px; padding: 2.5rem; width: 100%; max-width: 420px;
    backdrop-filter: blur(20px); box-shadow: 0 32px 80px rgba(0,0,0,.5);
    animation: fadeUp .3s ease;
  }
  @keyframes fadeUp { from{opacity:0;transform:translateY(16px)} to{opacity:1;transform:none} }

  .logo { font-family:'Syne',sans-serif; font-size:1.5rem; font-weight:800; margin-bottom:1.5rem; }
  .logo span { color:#f59e0b; }
  h2 { font-family:'Syne',sans-serif; font-size:1.4rem; font-weight:700; margin-bottom:.4rem; }
  .sub { color:#94a3b8; font-size:.88rem; margin-bottom:1.5rem; }

  .alert { padding:.75rem 1rem; border-radius:8px; font-size:.85rem; margin-bottom:1rem; }
  .alert.error   { background:rgba(248,113,113,.12); border:1px solid rgba(248,113,113,.3); color:#f87171; }
  .alert.success { background:rgba(74,222,128,.12);  border:1px solid rgba(74,222,128,.3);  color:#4ade80; }

  .form-group { margin-bottom:.9rem; }
  .form-group label { display:block; font-size:.7rem; text-transform:uppercase; letter-spacing:.08em; color:#94a3b8; margin-bottom:.35rem; }
  .form-group input {
    width:100%; background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12);
    border-radius:8px; padding:.65rem .9rem; color:#fff;
    font-family:'DM Sans',sans-serif; font-size:.9rem; outline:none; transition:border-color .2s;
  }
  .form-group input:focus { border-color:rgba(255,255,255,.35); }

  .submit-btn {
    width:100%; background:#f59e0b; color:#0a1628; border:none; border-radius:10px;
    padding:.75rem; font-family:'Syne',sans-serif; font-weight:700; font-size:.95rem;
    cursor:pointer; transition:all .2s; margin-top:.5rem;
    box-shadow:0 4px 20px rgba(245,158,11,.3);
  }
  .submit-btn:hover:not(:disabled) { background:#fcd34d; transform:translateY(-1px); }
  .submit-btn:disabled { opacity:.6; cursor:not-allowed; }

  .switch { text-align:center; margin-top:1.25rem; font-size:.85rem; color:#94a3b8; }
  .switch button { background:none; border:none; color:#f59e0b; cursor:pointer; font-size:.85rem; font-weight:500; text-decoration:underline; }

  .back-link { display:block; width:100%; background:none; border:none; color:#64748b; font-size:.78rem; cursor:pointer; text-align:center; margin-top:1rem; transition:color .2s; }
  .back-link:hover { color:#94a3b8; }
</style>
