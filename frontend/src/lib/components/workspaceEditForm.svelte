<!-- Koodiblokki -->
<script lang="ts">
	let instruction = $state("");

	function handleSubmit(event: SubmitEvent) {
		event.preventDefault();
		instruction = "";
	}

</script>
<!-- Itse formi kokonaisuudessaan -->
<form class="material-form" onsubmit={handleSubmit}>
    <fieldset class="level-fieldset">
        <legend>Muokattavan materiaalin kielitaso</legend>

        <div class="level-grid">
            <label class="level-option">
                <input
					type="checkbox"
                    name="level"
                    value="A1"
                    checked
                >
                <span>A1</span>
            </label>

            <label class="level-option">
                <input 
					type="checkbox" 
					name="level" 
					value="A2"
				>
                <span>A2</span>
            </label>

            <label class="level-option">
                <input 
					type="checkbox" 
					name="level" 
					value="B1"
				>
                <span>B1</span>
            </label>

            <label class="level-option">
                <input 
					type="checkbox" 
					name="level" 
					value="B2"
				>
                <span>B2</span>
            </label>

			<label class="level-option">
				<input
				    type="checkbox"
					name="level"
					value="C1"
				>
				<span>C1</span>
			</label>
        </div>
    </fieldset>

    <div class="text-field">
        <textarea
		    bind:value={instruction}
            id="second-material"
            name="second-material"
            class="smalltextarea"
            maxlength="15000"
            placeholder="Kirjoita muokkauskäsky tähän."
        ></textarea>
    </div>

    <button type="submit" class="adapt-button">
        Luo uusi eriytetty materiaali
    </button>
</form>

<!-- tyyliblokki -->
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
		grid-template-columns: repeat(5, 1fr);
		gap: 8px;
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
		min-height: 38px;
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

    .text-field {
        display: flex;
        flex-direction: column;
        gap: 20px;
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

    .smalltextarea {
        min-height: 100px;
    }

    textarea::placeholder {
        color: #9ca3af;
        opacity: 1;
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

 </style>
