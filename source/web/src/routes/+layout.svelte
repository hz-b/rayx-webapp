<script lang="ts">
	import favicon from '#lib/assets/favicon.svg';
	import type { LayoutProps } from './$types';

	let { children }: LayoutProps = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

<style>
	:root {
		/* HZB-Color Theme - Light*/
		--color-third-option: #172940;
		--color-primary: #08477B;			/* HZB-Blue */
		--color-secondary: #0F82E1;
		--color-backdrop: #F2F2F2;
		--color-text-on-black: #fff;
		--color-text-on-white: #000;
		--color-label-backdrop: #333;
		--color-label-backdrop-hover: #616161;
		--color-input-field-color: #DBDBDB;
		--color-input-field-hover: #F7F7F7;
		--color-input-field-focus: #fff;
		--defect: #defec8;

		/* Text */
		--average-text-size: 1rem;
		--average-settings-label-size: 1.2rem;
	}

    :global(body) {
		margin: 0;
        font-family: "Roboto", sans-serif;
        font-size: 16px;
        font-weight: 400;
        line-height: 1.5;
        color: inherit;
        background: none;
        -webkit-font-smoothing: antialiased;
    }

    :global(h1),
    :global(h2),
    :global(h3),
    :global(h4),
    :global(h5),
    :global(h6) {
        font-size: inherit;
		color: var(--color-text-on-black);
		margin: 0;
    }

	:global(h1){
		font-size: 2.5rem;
		font-weight: bold;
	}

    :global(h2) {
		font-size: 1.5rem;
	}
    :global(h3) {
		font-size: 1.25rem;
	}
    :global(h4) {
		font-size: 1rem;
	}
    :global(h5) {
		font-size: 0.75rem;
	}
    :global(h6) {
		font-size: 0.5rem;
	}

    :global(p),
    :global(span),
    :global(label) {
        font: inherit;
		color: var(--color-text-on-black);
		font-size: var(--average-text-size);
		margin: 0;
    }

    /* Links: no decoration, inherit color */
    :global(.link-no-decoration) {
        color: inherit;
        text-decoration: none;
		color: var(--color-text-on-black);
		font-size: var(--average-text-size);
    }

    :global(.link-no-decoration:hover),
    :global(.link-no-decoration:focus) {
        text-decoration: none;
    }

</style>

{@render children()}
