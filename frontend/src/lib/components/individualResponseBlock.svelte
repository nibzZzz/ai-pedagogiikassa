<!-- Koodiblokki -->
<script lang="ts">
	import { api } from '#lib/conf/generalConf.ts';
	import type { CEFRLevel } from '#lib/util/types.ts';
	import {
		copyStudentVersion,
		printStudentVersion,
		type TrueFalseExercise
	} from '#lib/util/exerciseExport.ts';

	let { readingLvl, modifiedText }: { readingLvl: string; modifiedText: string } = $props();

	let text = $derived(modifiedText);

	let exercises = $state<TrueFalseExercise[]>([]);
	let exercisesSourceText = $state<string | null>(null);
	let generating = $state(false);
	let errorMessage = $state<string | null>(null);
	let showAnswers = $state(true);
	let copyNote = $state<string | null>(null);

	let stale = $derived(exercisesSourceText !== null && exercisesSourceText !== text);

	async function generateExercises() {
		generating = true;
		errorMessage = null;
		const sentText = text;
		try {
			const { data, error } = await api.POST('/generate-exercises', {
				body: { text: sentText, level: readingLvl as CEFRLevel, count: 6 }
			});
			if (error || !data) throw new Error('Backend palautti virheen.');
			exercises = data.true_false;
			exercisesSourceText = sentText;
		} catch {
			errorMessage = 'Tehtävien luonti epäonnistui. Yritä uudelleen.';
		} finally {
			generating = false;
		}
	}

	async function copy() {
		try {
			await copyStudentVersion(text, exercises);
			copyNote = 'Oppilaan versio kopioitu leikepöydälle.';
		} catch {
			copyNote = 'Kopiointi epäonnistui.';
		}
		setTimeout(() => (copyNote = null), 4000);
	}
</script>

<!-- Template vastaukselle-->
<article class="level-material">
	<div class="material-header">
		<h3>{readingLvl}-taso</h3>
	</div>

	<div class="material-layout">
		<div class="material-text">
			<h4>Eriytetty teksti</h4>
			<textarea
				value={text}
				oninput={(e) => (text = e.currentTarget.value)}
				aria-label="Eriytetty teksti (muokattavissa)"
			></textarea>
		</div>

		<aside class="material-questions">
			<h4>Oikein vai väärin?</h4>

			{#if exercises.length === 0}
				<p class="muted">
					Tehtävät luodaan tekstistä sellaisena kuin se on nyt, joten tee mahdolliset muokkaukset
					ensin.
				</p>
			{:else}
				{#if stale}
					<p class="notice">
						Tekstiä on muokattu tehtävien luomisen jälkeen. Tarkista tehtävät tai luo ne uudelleen.
					</p>
				{/if}

				<label class="toggle">
					<input type="checkbox" bind:checked={showAnswers} />
					Näytä vastaukset
				</label>

				<ol>
					{#each exercises as exercise, i (exercise)}
						<li>
							<div class="statement-row">
								<textarea
									class="statement"
									rows="1"
									bind:value={exercise.statement}
									aria-label={`Väite ${i + 1}`}
								></textarea>
								<button
									type="button"
									class="remove"
									title="Poista väite"
									aria-label={`Poista väite ${i + 1}`}
									onclick={() => exercises.splice(i, 1)}>×</button
								>
							</div>
							{#if showAnswers}
								<div class="answer-row">
									<button
										type="button"
										class={['answer', exercise.answer ? 'is-true' : 'is-false']}
										title="Vaihda vastaus"
										onclick={() => (exercise.answer = !exercise.answer)}
									>
										{exercise.answer ? 'Oikein' : 'Väärin'}
									</button>
									<span class="evidence">Tekstissä: ”{exercise.evidence}”</span>
								</div>
							{/if}
						</li>
					{/each}
				</ol>

				<div class="export-actions">
					<button type="button" class="secondary" onclick={copy}>Kopioi oppilaan versio</button>
					<button
						type="button"
						class="secondary"
						onclick={() => printStudentVersion(text, exercises)}>Tulosta oppilaan versio</button
					>
				</div>
				<p class="muted small">Oppilaan versiossa on teksti ja väitteet ilman vastauksia ja tasoa.</p>
				{#if copyNote}
					<p class="muted small" role="status">{copyNote}</p>
				{/if}
			{/if}

			{#if errorMessage}
				<p class="error" role="alert">{errorMessage}</p>
			{/if}

			<button
				type="button"
				class="generate"
				onclick={generateExercises}
				disabled={generating || !text.trim()}
			>
				{generating
					? 'Luodaan tehtäviä…'
					: exercises.length > 0
						? 'Luo tehtävät uudelleen'
						: 'Luo tehtävät'}
			</button>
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

	.material-questions ol {
		margin: 0 0 12px;
		padding-left: 20px;
		list-style-type: decimal;
	}

	.material-questions li {
		margin-bottom: 12px;
		line-height: 1.6;
	}

	.statement-row {
		display: flex;
		align-items: flex-start;
		gap: 4px;
	}

	.statement {
		flex: 1;
		min-width: 0;
		min-height: 0; /* kumoaa yleisen textarea-tyylin 200px minimikorkeuden */
		padding: 2px 4px;
		background: transparent;
		border: 1px solid transparent;
		border-radius: 4px;
		font: inherit;
		line-height: inherit;
		field-sizing: content; /* kasvaa väitteen mittaiseksi, jotta pitkä väite näkyy kokonaan */
		overflow: hidden;
		resize: none;
	}

	.statement:hover,
	.statement:focus {
		border-color: var(--border);
		outline: none;
	}

	.remove {
		padding: 0 6px;
		color: var(--muted);
		font-size: 18px;
		line-height: 1;
	}

	.remove:hover {
		color: #b91c1c;
	}

	.answer-row {
		display: flex;
		flex-wrap: wrap;
		align-items: baseline;
		gap: 6px;
		padding-left: 4px;
	}

	.answer {
		padding: 0 8px;
		border-radius: 999px;
		font-size: 12px;
		font-weight: 600;
	}

	.is-true {
		background: #dcfce7;
		color: #166534;
	}

	.is-false {
		background: #fee2e2;
		color: #991b1b;
	}

	.evidence {
		color: var(--muted);
		font-size: 12px;
		font-style: italic;
	}

	.toggle {
		display: flex;
		align-items: center;
		gap: 6px;
		margin-bottom: 8px;
		font-size: 13px;
	}

	.muted {
		color: var(--muted);
		font-size: 14px;
	}

	.small {
		font-size: 12px;
	}

	.notice {
		margin-bottom: 8px;
		padding: 6px 8px;
		border-radius: 6px;
		background: #fef9c3;
		font-size: 13px;
	}

	.error {
		color: #b91c1c;
		font-size: 14px;
	}

	.export-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin-bottom: 4px;
	}

	.secondary {
		padding: 6px 10px;
		border: 1px solid var(--control-border);
		border-radius: 6px;
		font-size: 13px;
		font-weight: 600;
	}

	.secondary:hover {
		border-color: var(--green);
	}

	.generate {
		width: 100%;
		margin-top: 12px;
		padding: 8px 12px;
		border-radius: 8px;
		background: var(--green);
		color: #ffffff;
		font-weight: 600;
	}

	.generate:hover {
		background: var(--green-hover);
	}

	.generate:disabled {
		cursor: wait;
		opacity: 0.7;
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
