     <script lang="ts">
    import { ExternalLink} from "@lucide/svelte";


</script>

<div class='disclaimer'>
    <h3>Disclaimer</h3>
    <p>RAYX uses <a href="https://henke.lbl.gov/optical_constants/" target="_blank"><ExternalLink size=1rem/> Henke tables</a> to calculate the reflectivity.</p>
</div>

<style>
    .disclaimer :global(*) {
        color: var(--color-text-on-white);
    }

    .disclaimer {
        background: var(--color-input-field-color);
        padding: 0.5rem;
    }
</style>
