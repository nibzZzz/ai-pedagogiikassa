<!-- Koodiblokki -->
<script lang="ts">
	import { api } from "#lib/conf/generalConf.ts";
	import type { CEFRLevel } from "#lib/util/types.ts";
	import type { components } from "../api/schema";

	let {
		onSubmit,
		disabled = false,
		disclaimer = null,
	}: {
		onSubmit: (
			request: components["schemas"]["GenerateTextPackageRequest"],
		) => void;
		disabled?: boolean;
		disclaimer?: string | null;
	} = $props();

	let enteredText = $state("");
	let selectedLevel = $state<
		components["schemas"]["GenerateTextRequest"]["target_level"][]
	>(["A1"]);
	let evaluationResult = $state<CEFRLevel | null>(null);
	let loadingEvaluation = $state(false);

	function handleSubmit(event: SubmitEvent) {
		event.preventDefault();

		if (disabled || !enteredText.trim()) return;

		onSubmit({ text: enteredText, target_levels: selectedLevel });
	}

	// Function evaluates CEFR level of the entered text via an external API call
	async function evaluateLevel(text: string) {
		loadingEvaluation = true;
		const { data, response } = await api.POST("/evaluate", {
			body: { text },
		});
		const respText = data?.evaluated_text ?? "Arviointi epäonnistui.";

		evaluationResult =
			response.status === 200 ? (respText as CEFRLevel) : null;
		loadingEvaluation = false;
	}
</script>

<!-- Itse formi kokonaisuudessaan -->
<form class="material-form" onsubmit={handleSubmit}>
	<fieldset class="level-fieldset">
		<legend>Oppilaan kielitaso</legend>

		<div class="level-grid">
			<label class="level-option">
				<input
					type="checkbox"
					name="level"
					value="A1"
					checked
					bind:group={selectedLevel}
				/>
				<span class="level-text">A1</span>
				<div class="hide">
					<p class="hide_title">A1 - Alkeiskielitaito</p>
					<p>Ymmärtää hyvin yksinkertaisia sanoja ja ilmauksia.</p>
					<p>
						Kykenee suppeaan viestintään kaikkein tutuimmissa
						tilanteissa.
					</p>
				</div>
			</label>

			<label class="level-option">
				<input
					type="checkbox"
					name="level"
					value="A2"
					bind:group={selectedLevel}
				/>
				<span class="level-text">A2</span>
				<div class="hide">
					<p class="hide_title">A2 - Peruskielitaito</p>
					<p>Osaa käyttää tavallisimpia ilmauksia.</p>
					<p>Kykenee välittömään sosiaaliseen kanssakäymiseen.</p>
				</div>
			</label>

			<label class="level-option">
				<input
					type="checkbox"
					name="level"
					value="B1"
					bind:group={selectedLevel}
				/>
				<span class="level-text">B1</span>
				<div class="hide">
					<p class="hide_title">B1 - Sujuva peruskielitaito</p>
					<p>Pystyy käyttämään kieltä selviytyäkseen arkielämässä.</p>
					<p>Ymmärtää pääasiat selkeästä puheesta ja tekstistä.</p>
				</div>
			</label>

			<label class="level-option">
				<input
					type="checkbox"
					name="level"
					value="B2"
					bind:group={selectedLevel}
				/>
				<span class="level-text">B2</span>
				<div class="hide">
					<p class="hide_title">B2 - Itsenäinen kielitaito</p>
					<p>Selviytyy monipuolisista vuorovaikutustilanteista.</p>
					<p>Osaa käyttää kieltä melko sujuvasti.</p>
				</div>
			</label>

			<!--
			<label class="level-option">
				<input
					type="checkbox"
					name="level"
					value="C1"
					bind:group={selectedLevel}
				/>
				<span class="level-text">C1</span>
				<div class="hide">
					<p class="hide_title">C1 - Taitavan kielenkäyttäjän kielitaito</p>
					<p>Selviytyy monissa vaativissa kielenkäyttötilanteissa.</p>
					<p>Ymmärtää tekstejä yksityiskohtaisesti ja osaa käyttää kieltä sujuvasti.</p>
				</div>
			</label>
			
			<label class="level-option">
				<input
					type="checkbox"
					name="level"
					value="C2"
					bind:group={selectedLevel}
				/>
				<span class="level-text">C2</span>
				<div class="hide">
					<p class="hide_title">C2 - Äidinkieltä vastaava kielitaito</p>
					<p>Hallitsee kielen erittäin monipuolisesti.</p>
					<p>Pystyy ilmaisemaan itseään tarkasti, luontevasti ja vaivattomasti.</p>
				</div>
			</label>
			-->
		</div>
	</fieldset>

	<div class="text-field">
		<label for="material">
			Oppimateriaalin teksti
			{#if evaluationResult !== null}
				<span class="text-(--green)">
					(Arvioitu kielitaso: {evaluationResult})
				</span>
			{/if}
			<span> </span>
		</label>
		<textarea
			bind:value={enteredText}
			id="material"
			name="material"
			maxlength="15000"
			placeholder="Liitä oppimateriaali tähän."
			oninput={() => (evaluationResult = null)}></textarea>
	</div>

	{#if disclaimer}
		<p class="disclaimer" role="note">{disclaimer}</p>
	{/if}

	<button type="submit" class="adapt-button" {disabled}>
		Luo eriytetty materiaali
	</button>
	<button
		class="bg-[#768894] text-white rounded-md py-3 hover:bg-[#5a6b7a] font-semibold disabled:cursor-wait disabled:opacity-70"
		onclick={(e: MouseEvent) => {
			e.preventDefault();
			evaluateLevel(enteredText);
		}}
		disabled={loadingEvaluation}
	>
		Arvioi lähtömateriaalin kielitaso
	</button>
</form>

<!-- Tyyliblokki -->
<style>
	.material-form {
		display: flex;
		flex-direction: column;
		gap: 24px;
	}

	.level-fieldset {
		min-width: 0;
		margin: 0;
		padding: 0;
		border: 0;
	}

	.level-fieldset legend {
		margin-bottom: 12px;
		padding: 0;
		color: #374151;
		font-size: 14px;
		font-weight: 600;
	}

	.level-grid {
		display: grid;
		grid-template-columns: repeat(4, minmax(0, 1fr));
		gap: 12px;
	}

	.level-option {
		position: relative;
		cursor: pointer;
	}

	.level-option input {
		position: absolute;
		width: 1px;
		height: 1px;
		margin: 0;
		opacity: 0;
	}

	.level-option span {
		min-height: 44px;
		display: flex;
		align-items: center;
		justify-content: center;
		border: 1px solid var(--control-border);
		border-radius: 8px;
		background: #ffffff;
		color: #374151;
		font-size: 14px;
		font-weight: 600;
	}

	.level-option input:checked + span {
		border-color: var(--green);
		background: var(--green);
		color: #ffffff;
	}

	.level-option:hover span {
		border-color: var(--green);
	}

	.level-option input:focus-visible + span {
		outline: 3px solid #86efac;
		outline-offset: 3px;
	}

	.hide {
		display: none;
		position: absolute;
		bottom: 100%;
		left: 50%;
		transform: translateY(-5px);
		background: white;
		color: #374151;
		border: 1px solid #374151;
		padding: 6px 10px;
		z-index: 10;
		white-space: nowrap;
		border-radius: 12px;
	}

	.hide_title {
		color: black;
		font-weight: 600;
	}

	.level-text:hover + .hide {
		display: block;
		font-size: small;
	}

	.text-field {
		display: flex;
		flex-direction: column;
		gap: 20px;
	}

	.text-field label {
		color: #374151;
		font-size: 14px;
		font-weight: 600;
	}

	textarea {
		display: block;
		width: 100%;
		min-height: 240px;
		padding: 16px;
		border: 1px solid var(--border);
		border-radius: 12px;
		background: var(--surface);
		color: var(--text);
		font-size: 15px;
		line-height: 24px;
		resize: vertical;
	}

	textarea::placeholder {
		color: #9ca3af;
		opacity: 1;
	}

	textarea:focus {
		border-color: var(--green);
		box-shadow: none;
	}

	.disclaimer {
		margin: 0;
		color: #374151;
		font-size: 14px;
		line-height: 1.4;
	}

	.adapt-button {
		width: 100%;
		min-height: 48px;
		padding: 12px 18px;
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 8px;
		border: 0;
		border-radius: 8px;
		background: var(--green);
		color: #ffffff;
		font-size: 16px;
		font-weight: 600;
	}

	.adapt-button:hover {
		background: var(--green-hover);
	}

	.adapt-button:disabled {
		cursor: wait;
		opacity: 0.7;
	}

	@media (max-width: 1100px) {
		.level-grid {
			gap: 8px;
		}
	}

	@media (max-width: 400px) {
		.level-grid {
			gap: 6px;
		}

		.adapt-button {
			font-size: 14px;
		}
	}
</style>
