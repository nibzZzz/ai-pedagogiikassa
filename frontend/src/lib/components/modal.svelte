<script lang="ts">
    let { closeInstructions }: { closeInstructions: () => void } = $props();
</script>

<div class="container">
    <div class="dialog">
        <h2 class="dialog_title">Käyttöohjeet</h2>
        <div class="dialog_body">
			<div class="ohje_rivi">
				<span class="number">1.</span>
				<span class="text">Valitse oppilaan suomen kielen kielitasoa vastaava kielitaso lomakkeesta klikkaamalla kielitason nimeä.</span>
			</div>
			<div class="ohje_rivi">
				<span class="number">2.</span>
				<span class="text">Kirjoita tai liitä haluamasi materiaali lomakkeen tekstikenttään.</span>
			</div>
			<div class="ohje_rivi">
				<span class="number"></span>
				<span class="text">Voit arvioida liittämäsi materiaalin kielitason painamalla "Arvioi lähtömateriaalin kielitaso" nappia.</span>
			</div>
			<div class="ohje_rivi">
				<span class="number">3.</span>
				<span class="text">Luodaksesi eriytetyn materiaalin paina "Luo eriytetty materiaali" nappia.</span>
			</div>
			<div class="ohje_rivi">
				<span class="number">4.</span>
				<span class="text">Tekoälyn luoma eriytetty materiaali näkyy näytössä oikealla puolella olevassa tekstikentässä.</span>
			</div>
			<div class="ohje_rivi">
				<span class="number">5.</span>
				<span class="text">Voit tulostaa tekoälyn luoman materiaalin tulostuspainikkeesta.</span>
			</div>
		</div>
        <button type="button" onclick={closeInstructions}>Sulje ohjeet</button>
    </div>
</div>


<style>
    .container {
  		position: fixed;
  		top: 0;
  		left: 0;
  		width: 100vw;
 		height: 100vh;
  		background-color: rgba(0, 0, 0, 0.5);
		display: flex;
  		justify-content: center;
  		align-items: center;
    }

	.dialog {
  		background: white;
  		padding: 30px;
  		border-radius: 8px;
  		max-width: 500px;
  		width: 100%;
		display: flex;
		flex-direction: column;
		justify-content: center;
		align-items: center;
    }

	.dialog_title {
		padding-bottom: 1rem;
		font-weight: bolder;
	}

	.dialog_body {
        display: flex;
        flex-direction: column;
        gap: 0.75rem;
        width: 100%;
        text-align: left;
        margin-bottom: 1rem;
    }

	.ohje_rivi {
        display: grid;
        grid-template-columns: 25px 1fr; /* Numerolle oma kiinteä tila, loput tekstille */
        gap: 8px;
        align-items: start;
    }

	.number {
        font-weight: 500;
    }

    .text {
        line-height: 1.4;
    }

	button {
		margin-top: 1rem;
		padding: 0.65rem 1rem;
		border: 0;
		border-radius: 0.35rem;
		background: var(--green);
		color: white;
		cursor: pointer;
	}
</style>