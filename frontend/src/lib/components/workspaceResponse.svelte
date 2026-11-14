<!-- Koodiblokki -->
<script lang="ts">
	import { onDestroy } from "svelte";
	import type { components } from "../api/schema";
	import ResponseBlock from "./individualResponseBlock.svelte";

	let imageUrl = $state<string | null>(null);
	let imageLoading = $state(false);
	let imageError = $state<string | null>(null);
	let lastGeneratedText = "";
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

	function printMaterial() {window.print();}

	async function generateImage(text: string) {
		// Poistetaan vanha kuva ja vapautetaan sen käyttämä osoite
    	if (imageUrl) {
        	URL.revokeObjectURL(imageUrl);
        	imageUrl = null;
    	}
		imageLoading = true;
		imageError = null;

		try {
			const result = await fetch("http://localhost:8000/generate-image", {
				method: "POST",
				headers: {
					"Content-Type": "application/json"
				},
				body: JSON.stringify({
					prompt: text,
					steps: 2,
					width: 512,
					height: 512
				})
			});

			if (!result.ok) {
				throw new Error("Kuvan generointi epäonnistui.")
			}

			const blob = await result.blob();

        	imageUrl = URL.createObjectURL(blob);

		} catch (error) {
			console.error(error);
			imageError = "Kuvan luominen epäonnistui."
		} finally {
			imageLoading = false;
		}
	}

	// Käynnistetään kuvan generointi, kun uudet tekstit ovat saatavilla.
	$effect(() => {
		if (!data) return;

		const generatedText = Object.values(data.modified_texts ?? {})
			.join("\n\n")
			.trim();

		if (generatedText && generatedText !== lastGeneratedText) {
			lastGeneratedText = generatedText;
			void generateImage(generatedText);
		}
	});

	onDestroy(() => {
		if (imageUrl) {
			URL.revokeObjectURL(imageUrl);
		}
	});

</script>

<!-- Pohja, itse vastaus -->
<section class="workspace-panel output-panel" aria-labelledby="output-heading">
	<div class="panel-heading">
		<h2 id="output-heading">Eriytetty materiaali</h2>
		<!-- Tulostuspainike -->
        <button
            class="print-button"
            onclick={printMaterial}
			aria-label="Tulosta materiaali"
        >
		<svg
			xmlns="http://www.w3.org/2000/svg"
			width="20"
			height="20"
			viewBox="0 0 24 24"
			fill="none"
			stroke="currentColor"
			stroke-width="1.8"
			stroke-linecap="round"
			stroke-linejoin="round"
			aria-hidden="true"
		>
			<polyline points="6 9 6 2 18 2 18 9" />
			<path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2" />
			<rect x="6" y="14" width="12" height="8" />
		</svg>
        <span class="print-tooltip">Tulosta</span>
        </button>
	</div>

	<div class="output-content">
		{#if !data}
			<p class={`!mt-8 text-gray-600 ${loading ? "animate-pulse" : ""}`}>
				{loading
					? "Odota..."
					: "Ei vielä eriytettyä materiaalia. Lähetä teksti ja odota vastausta."}
			</p>
		{:else}
			<!-- AI:n generoima kuva -->
			{#if imageLoading}
    			<div class="image-card image-placeholder">
        			<p>Luodaan kuvaa...</p>
    			</div>
			{:else if imageUrl}
    			<div class="image-card">
        			<img
            			src={imageUrl}
            			alt="Tekstiin liittyvä tekoälyn luoma kuva"
        			>
    			</div>
			{:else if imageError}
    			<div class="image-card image-placeholder">
       				<p>{imageError}</p>
    			</div>
			{/if}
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
	    width: min(100%, 250px);
        aspect-ratio: 1;
		margin: 0 auto 24px;
		overflow: hidden;
		border: 1px solid var(--border);
		border-radius: 12px;
		background: #ffffff;
	}

	.image-card img {
    	display: block;
    	width: 100%;
    	height: 100%;
    	object-fit: contain;
	}

	.image-placeholder {
		display: flex;
		justify-content: center;
		align-items: center;
		color: #6b7280;
		background: #f9fafb;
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
