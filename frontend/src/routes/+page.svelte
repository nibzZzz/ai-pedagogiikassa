<script lang="ts">
	import type { PageProps } from './$types';
	import type { components } from '../lib/api/schema';
	import Topbar from '../lib/components/topbar.svelte';
	import Modal from '../lib/components/modal.svelte';
	import WorkspaceComplete from '../lib/components/workspaceBase.svelte';
    import { api } from '#lib/conf/generalConf.ts';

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
	let generating = $state(false);
	let generatedData = $state<components['schemas']['GenerateTextPackageResponse'] | null>(null);

	async function handleSubmit(request: components['schemas']['GenerateTextPackageRequest']) {
		generating = true;
		generatedData = null;

		try {
			const { data, error: requestError } = await api.POST('/generate-complete-package', { body: request });
			if (requestError || !data) {
				throw new Error('Backend palautti virheen.');
			}

			generatedData = data;
		} catch (cause) {
			generatedData = null;
			console.error('Virhe backendin käsittelyssä:', cause);
		} finally {
			generating = false;
		}
	}

	/* Backendin määräämät tekstit käytössä olevien mallien mukaan (ulkoisen API:n huomautus,
	   lisenssimaininta). Haetaan +page.ts:ssä ennen sivun renderöintiä. */
	let { data: pageData }: PageProps = $props();
	let notices = $derived(pageData.notices);

</script>

<svelte:head>
	<title>Svelte + FastAPI</title>
</svelte:head>

<Topbar onOpenInstructions={() => showInstructions = true} />

<!-- Pääkoodi sivuun itse -->
<WorkspaceComplete 
	onSubmit={handleSubmit} 
	data={generatedData}
	loading={generating}
	disclaimer={notices?.disclaimer}
/>

{#if notices?.footer}
	<footer class="model-footer">{notices.footer}</footer>
{/if}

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

	.model-footer {
		padding: 16px 32px;
		border-top: 1px solid var(--border);
		color: #374151;
		font-size: 14px;
		font-weight: 500;
		text-align: center;
	}
</style>
