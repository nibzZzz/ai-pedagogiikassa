<!-- Koodiblokki -->
<script lang="ts">
	import type { components } from '../api/schema';
	import ResponseBlock from './individualResponseBlock.svelte';

	/**
	 * TODO: muokkaukset
	 */
	let { response, textLevel }: 
		{ 
			response: components['schemas']['GenerateTextResponse']['modified_text'] | null, 
			textLevel: string | null
		} 
		= $props();
	
	/**
	 * Vain testaamiseen käytettävät muuttujat. Demoaa miten näyttää jos useampi teksti palautetaan, tai ylipäätään miltä palautettu teksti näyttäisi
	 */
	let tempQuestions = [ "Kuka", "Missä", "Mitä" ];
	let tempMaterials = [
    {
		readingLvl: "A1",
		returnedText: "Eka teksti",
		temp2Questions: [
			"Kuka",
			"Mitä"
		]
    },
    {
		readingLvl: "A2",
		returnedText: "Toka teksti",
		temp2Questions: [
			"Kuka",
			"Mitä",
			"Missä"
		]
    }
	];
</script>

<!-- Pohja, itse vastaus -->
<section
    class="workspace-panel output-panel"
    aria-labelledby="output-heading"
>
    <div class="panel-heading">
        <h2 id="output-heading">Eriytetty materiaali { textLevel !== null ? `(${textLevel})` : ""}</h2>
    </div>

    <div class="output-content">
		{#if !response}
			<p>{response ?? "Eriytetty materiaali näkyy tässä."}</p>
		{:else} <!-- Tämä näkyviin vasta kun palautetana vastaus -->
			<!-- AI:n generoima kuva. NOTE: VOI POISTAA JOS EI TULE KUVAA -->
			<div class="image-card">
				<img
					src="https://placehold.co/900x300"
					alt="Aiheeseen liittyvä kuva"
				> <!-- TEMP KUVA, lisää propseihin oikea kuva jos otetaan vastaan -->
			</div>
			<ResponseBlock readingLvl={textLevel} modifiedText={response} questions={tempQuestions} />
			{#each tempMaterials as material} <!-- TÄMÄ KÄYTTÄÄ TESTIDATAA. Näyttä vain että pystyy luomaan useamman nätisti -->
				<ResponseBlock readingLvl={material.readingLvl} modifiedText={material.returnedText} questions={material.temp2Questions} />
            {/each}
		{/if}
    </div>
</section>

<!-- Tyliiblokki -->
<style>
	.workspace-panel {
		min-width: 0;
		padding: 32px;
		border: 1px solid var(--border);
		border-radius: 16px;
	}
	
	.output-panel {
		min-height: 660px;
		background: var(--surface);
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
	
	.output-content {
		min-height: 480px;
		padding: 24px;
		border: 1px solid var(--border);
		border-radius: 12px;
		background: #ffffff;
		overflow-wrap: anywhere;
	}

	.output-content p {
		margin: 0;
		font-size: 16px;
		line-height: 26px;
	}
	
	.image-card {
		margin-bottom: 24px;
		overflow: hidden;
		border: 1px solid var(--border);
		border-radius: 12px;
		background: #ffffff;
	}

	.image-card img {
		display: block;
		width: 100%;
		height: 280px;
		object-fit: cover;
	}
	
	@media (max-width: 1100px) {
		.workspace-panel {
			padding: 24px;
		}

		.panel-heading h2 {
			font-size: 18px;
		}
	}
	
	@media (max-width: 760px) {
		.output-panel {
			min-height: auto;
		}
		
		.output-content {
			min-height: 300px;
		}
	}

	@media (max-width: 400px) {
		.workspace-panel {
			padding: 18px;
		}
	}
</style>