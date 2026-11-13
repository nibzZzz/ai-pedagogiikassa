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
            <textarea contenteditable=true>{modifiedText}</textarea>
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

<!-- Tyyliiblokki -->
<style>

	textarea {
		display: block;
		width: 100%;
		min-height: 200px;
		padding: 16px;
		border: 1px solid var(--border);
		border-radius: 12px;
		background: var(--surface);
		color: var(--text);
		font-size: 15px;
		line-height: 24px;
		resize: vertical;
	}

	textarea:focus {
    border-color: var(--green);
    box-shadow: none;
    }

	h4 {
		padding: 10px;
	}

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
		grid-template-columns: 1.5fr 1.5fr;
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