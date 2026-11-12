<!-- Koodiblokki -->
<script lang="ts">
	import type { components } from "../api/schema";
	import ResponseBlock from "./individualResponseBlock.svelte";

	/**
	 * TODO: muokkaukset
	 */
	let {
		data,
		loading,
	}: {
		data: components["schemas"]["GenerateTextPackageResponse"] | null;
		loading?: boolean;
	} = $props();
</script>

<!-- Pohja, itse vastaus -->
<section class="workspace-panel output-panel" aria-labelledby="output-heading">
	<div class="panel-heading">
		<h2 id="output-heading">Eriytetty materiaali</h2>
	</div>

	<div class="output-content">
		<div class="image-card">
			<img
				src="https://placehold.co/900x300"
				alt="Aiheeseen liittyvä kuva"
			/>
			<!-- TEMP KUVA, lisää propseihin oikea kuva jos otetaan vastaan -->
		</div>
		{#if !data}
			<p class={`!mt-8 text-gray-600 ${loading ? "animate-pulse" : ""}`}>
				{loading
					? "Odota..."
					: "Ei vielä eriytettyä materiaalia. Lähetä teksti ja odota vastausta."}
			</p>
		{:else}
			{#each Object.entries(data?.modified_texts || {}) as [level, text]}
				<ResponseBlock
					readingLvl={level}
					modifiedText={text}
					questions={[]} // LISÄÄ TASOKOHTAISET KYSYMYKSET TÄHÄN, KUN OVAT SAATAVILLA FRONTISSA!
				/>
			{/each}
		{/if}
	</div>
</section>

<!-- Tyyliblokki -->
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

	.print-button {
		position: relative;
		margin-left: auto;
		width: 40px;
		height: 40px;
		display: flex;
		align-items: center;
		justify-content: center;
		border: 1px solid var(--control-border);
		border-radius: 8px;
		background: #ffffff;
		color: #374151;
		cursor: pointer;
	}

	
	.print-tooltip {
		display: none;
		position: absolute;
		bottom: 100%;
		left: 50%;
		transform: translate(-50%, -5px);
		background: white;
		color: #374151;
		border: 1px solid #374151;
		padding: 6px 10px;
		z-index: 10;
		white-space: nowrap;
		border-radius: 8px;
		font-size: small;
		font-weight: 400;
	}


	.print-button:hover .print-tooltip,
	.print-button:focus-visible .print-tooltip {
	display: block;
	}

	.print-button:hover {
    border-color: var(--green);
    color: var(--green);
	}

	.print-button:focus-visible {
		outline: 3px solid #86efac;
		outline-offset: 3px;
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

	@media print {

		:global(body *) {
			visibility: hidden;
		}

		.output-content,
		.output-content :global(*) {
			visibility: visible;
		}

		.output-content {
			position: absolute;
			left: 0;
			top: 0;
			width: 100%;
			min-height: auto;
			padding: 0;
			border: none;
			border-radius: 0;
			overflow: visible;
			background: white;
			color: black;
		}

		.print-button {
			display: none;
		}

		.workspace-panel {
			border: none;
			padding: 0;
			background: white;
		}

		.image-card {
			break-inside: avoid;
		}

		@page {
			size: A4;
			margin: 20mm;
		}
	}
</style>
