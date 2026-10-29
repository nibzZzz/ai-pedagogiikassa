<!-- Koodiblokki -->
<script lang="ts">
	import type { components } from '../api/schema';
	import CompleteForm from './workspaceForm.svelte';
	import CompleteResponse from './workspaceResponse.svelte';
    import CompleteForm2 from './workspaceEditForm.svelte';

	/*
	 * onSubmit = Palauttaa ensin funktion jolla hoidetaan lomakkeen tietojen siirto 
	 * response = Tekoälyn antama vastaus joka tulee näyttää
	 * disabled = Estää lomakkeen lähetyksen kun vastausta odotetaan
	 */
	let {
		onSubmit,
		response,
		disabled = false,
		textLevel
	}: {
		onSubmit: (request: components['schemas']['GenerateTextRequest']) => void;
		response: components['schemas']['GenerateTextResponse']['modified_text'] | null;
		disabled?: boolean;
		textLevel: string | null;
	} = $props();
</script>

<!-- Pohja itse jonne loppu formi rakentuu -->
<main class="main-content">
	<div class="workspace">
		<!--Vasen palsta jossa ensimmäinen ja toinen lomake-->
		<div class="input-panels">
			<section
				class="workspace-panel input-panel"
				aria-labelledby="input-heading"
			>
				<div class="panel-heading">
					<h2 id="input-heading">Alkuperäinen materiaali</h2>
				</div>
				<CompleteForm onSubmit={onSubmit} disabled={disabled} />
			</section>
			<section
				class="workspace-panel input-panel"
				aria-labelledby="second-input-heading"
			>
				<div class="panel-heading">
					<h2 id="second-input-heading">Muokkaa materiaalia</h2>
				</div>
				<CompleteForm2/>
			</section>
		</div>
		<CompleteResponse response={response} textLevel={textLevel}/>
	</div>
</main>

<!-- Tyliiblokki -->
<style>
	.main-content {
		padding: 24px 16px 32px 24px;
	}
	
	.workspace {
		display: grid;
		grid-template-columns: 1fr 2fr;
		align-items: start;
		gap: 32px;
	}

	.workspace-panel {
		min-width: 0;
		padding: 32px;
		border: 1px solid var(--border);
		border-radius: 16px;
	}

	.input-panels {
		display: flex;
		flex-direction: column;
		gap: 24px;
		min-width: 0;
	}
	
	.input-panel {
		background: #ffffff;
	}
	
	.panel-heading {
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