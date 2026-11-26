<!-- Koodiblokki -->
<script lang="ts">
	import { api, isOpenQuestionLevel } from '#lib/conf/generalConf.ts';
	import type { CEFRLevel } from '#lib/util/types.ts';
	import {
		copyStudentVersion,
		printStudentVersion,
		QUESTION_TYPE_LABELS,
		type ExerciseSet,
		type OpenQuestionExercise,
		type TrueFalseExercise
	} from '#lib/util/exerciseExport.ts';

	let { readingLvl, modifiedText, imageUrl = null, first = false }: { readingLvl: string; modifiedText: string; imageUrl?: string | null; first?: boolean; } = $props();

	let text = $derived(modifiedText);

	// A levels: true/false statements. B levels: open questions (cause-effect, inference, viewpoint).
	let isOpenLevel = $derived(isOpenQuestionLevel(readingLvl));

	let exercises = $state<TrueFalseExercise[]>([]);
	let openQuestions = $state<OpenQuestionExercise[]>([]);
	let exercisesSourceText = $state<string | null>(null);
	let generating = $state(false);
	let errorMessage = $state<string | null>(null);
	let showAnswers = $state(true);
	let copyNote = $state<string | null>(null);

	let exerciseSet = $derived<ExerciseSet>(
		isOpenLevel ? { kind: 'open', items: openQuestions } : { kind: 'true_false', items: exercises }
	);
	let hasExercises = $derived(exerciseSet.items.length > 0);
	let stale = $derived(exercisesSourceText !== null && exercisesSourceText !== text);

	async function requestExercises(sentText: string) {
		if (isOpenQuestionLevel(readingLvl)) {
			const { data, error } = await api.POST('/generate-open-questions', {
				body: { text: sentText, level: readingLvl, count: 5 }
			});
			if (error || !data) throw new Error('Backend palautti virheen.');
			openQuestions = data.open_questions;
		} else {
			const { data, error } = await api.POST('/generate-exercises', {
				body: { text: sentText, level: readingLvl as CEFRLevel, count: 6 }
			});
			if (error || !data) throw new Error('Backend palautti virheen.');
			exercises = data.true_false;
		}
	}

	async function generateExercises() {
		generating = true;
		errorMessage = null;
		const sentText = text;
		try {
			await requestExercises(sentText);
			exercisesSourceText = sentText;
		} catch {
			errorMessage = 'Tehtävien luonti epäonnistui. Yritä uudelleen.';
		} finally {
			generating = false;
		}
	}

	async function copy() {
		try {
			await copyStudentVersion(text, exerciseSet);
			copyNote = 'Oppilaan versio kopioitu leikepöydälle.';
		} catch {
			copyNote = 'Kopiointi epäonnistui.';
		}
		setTimeout(() => (copyNote = null), 4000);
	}
</script>

<!-- Template vastaukselle-->
<div class="print-page">
	{#if imageUrl}
		<div class="print-image">
        	<img src={imageUrl} alt="Tekstiin liittyvä tekoälyn luoma kuva" />
    	</div>
	{/if}
	<article class:print-first={first} class="level-material">
		<div class="material-header">
			<h3>{readingLvl}-taso</h3>
		</div>

		<div class="material-layout">
			<div class={['material-text', hasExercises && 'fill']}>
				<h4>Eriytetty teksti</h4>
				<textarea
					class="text-editor"
					value={text}
					oninput={(e) => (text = e.currentTarget.value)}
					aria-label="Eriytetty teksti (muokattavissa)"
				></textarea>
			</div>

			<aside class="material-questions">
				<h4>{isOpenLevel ? 'Avoimet kysymykset' : 'Oikein vai väärin?'}</h4>

				{#if !hasExercises}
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

					{#if isOpenLevel}
					<ol>
						{#each openQuestions as q, i (q)}
							<li>
								<div class="statement-row">
									<textarea
										class="statement"
										rows="1"
										bind:value={q.question}
										aria-label={`Kysymys ${i + 1}`}
									></textarea>
									<button
										type="button"
										class="remove"
										title="Poista kysymys"
										aria-label={`Poista kysymys ${i + 1}`}
										onclick={() => openQuestions.splice(i, 1)}>×</button
									>
								</div>
								{#if showAnswers}
									<div class="answer-row">
										<span class="answer question-type">{QUESTION_TYPE_LABELS[q.question_type]}</span>
										<span class="model-answer">Mallivastaus: {q.model_answer}</span>
										<span class="evidence">Tekstissä: ”{q.evidence}”</span>
									</div>
								{/if}
							</li>
						{/each}
					</ol>
				{:else}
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
				{/if}

				<div class="export-actions">
					<button type="button" class="secondary" onclick={copy}>Kopioi oppilaan versio</button>
					<button
						type="button"
						class="secondary"
						onclick={() => printStudentVersion(text, exerciseSet)}>Tulosta oppilaan versio</button
					>
				</div>
				<p class="muted small">
					Oppilaan versiossa on teksti ja {isOpenLevel ? 'kysymykset vastausviivoineen' : 'väitteet'}
					ilman vastauksia ja tasoa.
				</p>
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
						: hasExercises
							? 'Luo tehtävät uudelleen'
							: 'Luo tehtävät'}
				</button>
			</aside>
		</div>
	</article>
</div>

<!-- Tyyliiblokki -->
<style>

	textarea {
		field-sizing: content;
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

	.material-text.fill {
		display: flex;
		flex-direction: column;
	}

	.material-text.fill .text-editor {
		flex: 1;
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

	.question-type {
		background: #e0e7ff;
		color: #3730a3;
	}

	.model-answer {
		font-size: 13px;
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

	/* Kuva piilotetaan normaalissa näkymässä */
	.print-image {
    	display: none;
	}

	@media print {
    	.print-page {
        	display: block;
        	break-inside: avoid;
        	page-break-inside: avoid;
    	}

    	.print-page:not(:first-child) {
        	break-before: page;
        	page-break-before: always;
    	}

    	.level-material {
        	break-before: auto !important;
        	page-break-before: auto !important;
        	margin-bottom: 0;
        	border: none;
        	border-radius: 0;
        	overflow: visible;
    	}

    	.print-image {
        	display: block;
        	width: min(100%, 250px);
        	aspect-ratio: 1;
        	margin: 0 auto 24px;
        	overflow: hidden;
        	break-after: avoid;
        	page-break-after: avoid;
    	}

    	.print-image img {
        	display: block;
        	width: 100%;
        	height: 100%;
        	object-fit: contain;
    	}

		/* Piilota painikkeet */
    	button,
    	.generate,
    	.export-actions,
    	.toggle,
    	.remove {
        	display: none !important;
    	}

		.answer {
    		display: inline-block !important;
    		border: none;
    		print-color-adjust: exact;
    		-webkit-print-color-adjust: exact;
		}

    	/* Piilota tehtävien luontiin liittyvät ylimääräiset ilmoitukset */
    	.muted,
    	.notice,
    	.error {
        	display: none !important;
    	}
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
