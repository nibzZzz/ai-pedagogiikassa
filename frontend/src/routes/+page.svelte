<script lang="ts">
	import createClient from 'openapi-fetch';
	import type { paths } from '../lib/api/schema';
	import Topbar from './topbar.svelte';

	const api = createClient<paths>({ baseUrl: 'http://localhost:8000' });

	let response = $state<string | null>(null);
	let error = $state<string | null>(null);
	let loading = $state(false);
	let showInstructions = $state(false);

	async function checkBackend() {
		loading = true;
		response = null;
		error = null;

		try {
			const { data, error: requestError } = await api.GET('/');
			if (requestError) {
				throw new Error('The backend returned an error response.');
			}
			if (!data) {
				throw new Error('The backend returned an empty response.');
			}

			response = data.Hello;
		} catch (cause) {
			error = cause instanceof Error ? cause.message : 'Could not connect to the backend.';
		} finally {
			loading = false;
		}
	}
</script>

<svelte:head>
	<title>Svelte + FastAPI</title>
</svelte:head>

<Topbar onOpenInstructions={() => showInstructions = true} />

<main>
	<h1>Svelte + FastAPI</h1>
	<p>Send a request from this Svelte page to the FastAPI backend.</p>

	<button onclick={checkBackend} disabled={loading}>
		{loading ? 'Connecting…' : 'Check backend connection'}
	</button>

	{#if response}
		<p>Backend response: {response}</p>
	{:else if error}
		<p>Request failed: {error}</p>
	{/if}
</main>

{#if showInstructions}
    <div class="container">
        <div class="dialog">
            <h2 class="dialog_title">Käyttöohjeet</h2>
            <p class= "dialog_text">
				1. Valitse oppilaan suomen kielen kielitasoa vastaava kielitaso lomakkeesta painamalla kielitason nimeä.<br>
				2. Kirjoita tai liitä haluamasi materiaali lomakkeen tekstikenttään.<br>
				3. Paina "Luo eriytetty materiaali" nappia. <br>
				4. Tekoälyn luoma eriytetty materiaali näkyy näytössä oikealla puolella olevassa tekstikentässä. <br>
			</p>
            <button class="ohje_button" type="button" onclick={() => showInstructions = false}>Sulje ohjeet</button>
        </div>
	</div>
{/if}


<style>
	main {
		max-width: 40rem;
		margin: 4rem auto;
		padding: 0 1.5rem;
		font-family: system-ui, sans-serif;
	}

	h1 {
		margin-bottom: 0.5rem;
	}

	button {
		margin-top: 1rem;
		padding: 0.65rem 1rem;
		border: 0;
		border-radius: 0.35rem;
		background: #2563eb;
		color: white;
		cursor: pointer;
	}

	button:disabled {
		cursor: wait;
		opacity: 0.7;
	}

	.container {
  		position: fixed;
  		top: 0;
  		left: 0;
  		width: 100vw;
 		height: 100vh;
  		background-color: rgba(0, 0, 0, 0.5);
		display: flex;
  		justify-content: center;
  		align-items: center;
    }

	.dialog {
  		background: white;
  		padding: 30px;
  		border-radius: 8px;
  		max-width: 500px;
  		width: 100%;
		display: flex;
		flex-direction: column;
		justify-content: center;
		align-items: center;
    }

	.dialog_title {
		font-weight: bolder;
		align-items: center;
	}

</style>
