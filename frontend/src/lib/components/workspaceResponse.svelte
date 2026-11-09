<!-- Koodiblokki -->
<script lang="ts">
	import type { components } from '../api/schema';

	let { response, textLevel }: 
		{ 
			response: components['schemas']['GenerateTextResponse']['modified_text'] | null, 
			textLevel: string | null
		} 
		= $props();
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
        <p>{response ?? "Eriytetty materiaali näkyy tässä."}</p>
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