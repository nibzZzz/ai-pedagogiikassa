<script lang="ts">
	import createClient from 'openapi-fetch';
	import type { paths } from '../lib/api/schema';
	import Topbar from '../lib/components/topbar.svelte';
	import Modal from '../lib/components/modal.svelte';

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
	
	/* Formiin liittyvät koodit */
	import WorkspaceComplete from '../lib/components/workspaceBase.svelte';
    import type { LanguageLevel } from '../util/types';
	
	let generatedResponse: string | null = $state(null);
	let loading_text = $state(false);
	let targetLevel: LanguageLevel | null = $state(null);
	
	async function handleSubmit(formData: { enteredText: string; selectedLevel: string }) {
		console.log("Lomake ok, ", formData);

		loading_text = true;
		targetLevel = null;
		
		// Tähän tilalle oikea API kutsu joka taas liitetään tuohon generatedResponse ja vastaus ilmaantuu tauluun
		const resp = await api.POST('/generate', {
			body: {
				text: formData.enteredText,
				target_level: formData.selectedLevel as LanguageLevel
			}
		});
		const respText = resp.data?.modified_text ?? null;
		
		generatedResponse = respText;
		loading_text = false;
		targetLevel = formData.selectedLevel as LanguageLevel;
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

<!-- Pääkoodi sivuun itse -->
<WorkspaceComplete 
	onSubmit={handleSubmit} 
	response={generatedResponse}
	loadingText={loading_text}
	targetLevel={targetLevel}
/>

{#if showInstructions}
    <Modal closeInstructions={() => showInstructions = false} />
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
	
	/* Itse oikea css tässä alla, poista yllä oleva osa kun ei enää tarvetta */
	
	:root {
		--green: #16a34a;
		--green-hover: #15803d;
		--text: #111827;
		--muted: #6b7280;
		--border: #e5e7eb;
		--control-border: #d1d5db;
		--surface: #f9fafb;
	}

	* {
		box-sizing: border-box;
	}

	body {
		margin: 0;
		background: #ffffff;
		color: var(--text);
		font-family: Inter, Arial, sans-serif;
		-webkit-font-smoothing: antialiased;
	}

	button, textarea, input {
		font: inherit;
	}

	button {
		cursor: pointer;
	}

	.app-shell {
		min-height: 100vh;
	}
</style>
