<script lang="ts">
	import createClient from 'openapi-fetch';
	import type { components, paths } from '../lib/api/schema';
	import Topbar from '../lib/components/topbar.svelte';
	import Modal from '../lib/components/modal.svelte';
	import WorkspaceComplete from '../lib/components/workspaceBase.svelte';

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
	let generatedResponse = $state<string | null>(null);
	let generating = $state(false);

	async function handleSubmit(request: components['schemas']['GenerateTextRequest']) {
		generating = true;
		generatedResponse = 'Luodaan eriytettyä materiaalia…';

		try {
			const { data, error: requestError } = await api.POST('/generate', { body: request });
			if (requestError || !data) {
				throw new Error('Backend palautti virheen.');
			}

			generatedResponse = data.modified_text;
		} catch (cause) {
			generatedResponse =
				cause instanceof Error ? cause.message : 'Yhteys backendiin epäonnistui.';
		} finally {
			generating = false;
		}
	}

</script>

<svelte:head>
	<title>Svelte + FastAPI</title>
</svelte:head>

<Topbar onOpenInstructions={() => showInstructions = true} />

<!-- Pääkoodi sivuun itse -->
<WorkspaceComplete 
	onSubmit={handleSubmit} 
	response={generatedResponse}
	disabled={generating}
/>

{#if showInstructions}
    <Modal closeInstructions={() => showInstructions = false} />
{/if}


<style>
	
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
</style>
