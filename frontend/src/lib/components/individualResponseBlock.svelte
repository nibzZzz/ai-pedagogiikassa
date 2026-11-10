<!-- Koodiblokki -->
<script lang="ts">
	let { readingLvl, modifiedText, questions } = $props();
</script>

<!-- Template vastaukselle-->
<article class="level-material">
    <div class="material-header">
        <h3>{readingLvl}-taso</h3>
    </div>

    <div class="material-layout">
        <div class="material-text">
            <h4>Eriytetty teksti</h4>
            <p contenteditable=true>{modifiedText}</p>
        </div>

        <aside class="material-questions">
            <h4>Luetun ymmärtämisen tehtävät</h4>
            <ol>
				{#each questions as question}
					<li>{question}</li>
                {/each}
            </ol>
        </aside>
    </div>
</article>

<!-- Tyliiblokki -->
<style>
	.level-material {
		margin-bottom: 24px;
		border: 1px solid var(--border);
		border-radius: 12px;
		background: #ffffff;
		overflow: hidden;
	}
		
	.material-header {
		padding: 5px 20px;
		background: #f3f4f6;
		font-size: 16px;
		font-weight: 600;
	}

	.material-layout {
		display: grid;
		grid-template-columns: 2fr 1fr;
	}

	.material-text,
	.material-questions {
		padding: 10px;
	}

	.material-text {
		border-right: 1px solid var(--border);
	}

	.material-text p {
		margin: 0;
		line-height: 1.8;
	}

	.material-questions ol {
		margin: 0;
		padding-left: 20px;
		list-style-type: decimal;
	}

	.material-questions li {
		margin-bottom: 12px;
		line-height: 1.6;
	}
	
	h4 {
		font-weight: bolder;
	}

	@media (max-width: 900px) {
		.material-layout {
			grid-template-columns: 1fr;
		}

		.material-text {
			border-right: none;
			border-bottom: 1px solid var(--border);
		}
	}
</style>