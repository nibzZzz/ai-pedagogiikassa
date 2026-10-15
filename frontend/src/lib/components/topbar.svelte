<script lang="ts">
    let { onOpenInstructions }: { onOpenInstructions: () => void } = $props();
</script>

<header class="topbar">
    <ul>
        <li class="brand">
            <span class="brand-name">TÄHÄN PROTOTYYPIN NIMI</span>
            <span class="brand-label">OPETTAJAN TYÖKALU</span>
        </li>
    </ul>
    <button type="button" onclick={onOpenInstructions}>Ohjeet</button>
</header>

<style>
    .topbar {
        min-height: 72px;
        padding: 16px 32px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 24px;
        border-bottom: 1px solid var(--border);
        background: #86efac;
    }

    .brand {
        display: flex;
        flex-direction: column;
        gap: 12px;
        color: var(--text);
        text-decoration: none;
    }

    .brand-name {
        font-size: 20px;
        font-weight: 700;
        line-height: 1.2;
    }

    .brand-label {
        color: var(--muted);
        font-size: 10px;
        font-weight: 500;
        letter-spacing: 0.04em;
    }

    button {
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 8px;
        padding: 8px 12px;
        border: 1px solid black;
        border-radius: 8px;
        background: transparent;
        color: var(--muted);
        font-size: 14px;
        font-weight: 500;
    }
</style>