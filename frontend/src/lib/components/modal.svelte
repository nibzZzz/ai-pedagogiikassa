<script lang="ts">
    let { closeInstructions }: { closeInstructions: () => void } = $props();
</script>

<div class="container">
    <div class="dialog">
        <h2 class="dialog_title">Käyttöohjeet</h2>
        <p class= "dialog_text">
            1. Valitse oppilaan suomen kielen kielitasoa vastaava kielitaso lomakkeesta painamalla kielitason nimeä.<br>
            2. Kirjoita tai liitä haluamasi materiaali lomakkeen tekstikenttään.<br>
            3. Paina "Luo eriytetty materiaali" nappia. <br>
            4. Tekoälyn luoma eriytetty materiaali näkyy näytössä oikealla puolella olevassa tekstikentässä. <br>
        </p>
        <button class="ohje_button" type="button" onclick={closeInstructions}>Sulje ohjeet</button>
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
		font-weight: bolder;
		align-items: center;
	}
</style>