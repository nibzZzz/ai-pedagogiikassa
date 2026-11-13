<!-- Koodiblokki -->
<script lang="ts">
	import type { components } from '../api/schema';
	import CompleteForm from './workspaceForm.svelte';
	import CompleteResponse from './workspaceResponse.svelte';

	/*
	 * onSubmit = Palauttaa ensin funktion jolla hoidetaan lomakkeen tietojen siirto 
	 * response = Tekoälyn antama vastaus joka tulee näyttää
	 * disabled = Estää lomakkeen lähetyksen kun vastausta odotetaan
	 * disclaimer = Backendin antama huomautus (esim. ulkoinen API), näytetään lähetysnapin yläpuolella
	 */
	let {
		onSubmit,
		data = null,
		loading = false,
		disclaimer = null
	}: {
		onSubmit: (request: components['schemas']['GenerateTextPackageRequest']) => void;
		data: components['schemas']['GenerateTextPackageResponse'] | null;
		loading?: boolean;
		disclaimer?: string | null;
	} = $props();
</script>

<!-- Pohja itse jonne loppu formi rakentuu -->
<main class="main-content">
	<div class="workspace">
		<section
			class="workspace-panel input-panel"
			aria-labelledby="input-heading"
		>
			<div class="panel-heading">
				<h2 id="input-heading">Alkuperäinen materiaali</h2>
			</div>
			<CompleteForm onSubmit={onSubmit} disabled={loading} {disclaimer} />
		</section>
		<CompleteResponse data={data} loading={loading} />
	</div>
</main>

<!-- Tyliiblokki -->
<style>
	.main-content {
		padding: 24px 32px 16px 24px;
	}
	
	.workspace {
		display: grid;
		grid-template-columns: minmax(0, 5.5fr) minmax(0, 9fr);
		align-items: start;
		gap: 24px;
	}

	.workspace-panel {
		min-width: 0;
		padding: 32px;
		border: 1px solid var(--border);
		border-radius: 16px;
	}
	
	.input-panel {
		background: #ffffff;
	}
	
	.panel-heading {
		display: flex;
		align-items: center;
		gap: 12px;
		margin-bottom: 24px;
	}
	
	.panel-heading h2 {
		margin: 0;
		font-size: 20px;
		font-weight: 600;
		line-height: 1.4;
	}
	
	@media (max-width: 1100px) {
		.main-content {
			padding: 32px;
		}
		
		.workspace {
			grid-template-columns: repeat(2, minmax(0, 1fr));
			gap: 24px;
		}
		
		.workspace-panel {
			padding: 24px;
		}

		.panel-heading h2 {
			font-size: 18px;
		}
	}
	
	@media (max-width: 760px) {
		.main-content {
			padding: 28px 20px 40px;
		}
		
		.workspace {
			grid-template-columns: 1fr;
		}
	}

	@media (max-width: 400px) {
		.workspace-panel {
			padding: 18px;
		}
	}
</style>