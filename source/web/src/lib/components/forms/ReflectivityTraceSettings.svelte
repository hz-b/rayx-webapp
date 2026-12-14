<!--
@component
Displays the main settings for the reflectivity curve.
-->

<script lang="ts">
    import Pane from 'svelte-tweakpane-ui/Pane.svelte';
    import IntervalSlider from 'svelte-tweakpane-ui/IntervalSlider.svelte';
    import Slider from 'svelte-tweakpane-ui/Slider.svelte';
    import Stepper from 'svelte-tweakpane-ui/Stepper.svelte';
    import Checkbox from 'svelte-tweakpane-ui/Checkbox.svelte';
    import Text from 'svelte-tweakpane-ui/Text.svelte';
    import Button from 'svelte-tweakpane-ui/Button.svelte';
    import MATERIALS from '#lib/Materials.json';
    import { createCsvFile, createJsonFile, createTsvFile, type TraceMetadata } from '../file_handling/FileHandler';
    import { settingsTheme } from '#lib/components/themes/TweakpaneTheme.ts';

    type TraceResult = {
        dataX: number[];
        dataY: number[];
        material: string;
        density: number;
        angle: number;
    };

    type MaterialSymbol = keyof typeof MATERIALS;

    let {
        endpoint = '/api/trace',
        onTrace
    }: {
        endpoint?: string;
        onTrace?: (result: TraceResult) => void;
    } = $props();

    // Graph Settings
    let energy = $state<[number, number]>([30, 100]);
    let steps: number = $state(100);

    // Mirror Settings
    let mirror = $state({
        angle: 0.01,
        material: 'Au',
        density: getMaterialDensity("Au"),
        roughness: 1,
        linearPol_0: 0,
        linearPol_45: 0,
        CircularPol: 0
    });

    let autoUpdateDensity: boolean = $state(true)

    let sending = $state(false);
    let message = $state('');
    let failed = $state(false);
    let traceResult = $state<TraceResult | null>(null);
    let traceMetadata = $state<TraceMetadata | null>(null);
    let downloadFormat = $state<'json' | 'csv' | 'tsv'>('csv');

    function inRange(value: number, min: number, max: number) {
        return Number.isFinite(value) && value >= min && value <= max;
    }

    function isMaterialAllowed(material: string): boolean {
        return Object.hasOwn(MATERIALS, material.trim());
    }

    function getMaterialDensity(material: MaterialSymbol): number {
        return MATERIALS[material];
    }

    // TODO: Possible refactor candidate
    /**
     * Updates `mirror.density`
     * @param event Custom event with material string
     */
    function updateDensity(event: CustomEvent<{ value: string }>): void {
        if (autoUpdateDensity){
            const normalizedMaterial = event.detail.value.trim();
            if (isMaterialAllowed(normalizedMaterial)) {
                mirror.material = normalizedMaterial;
                mirror.density = getMaterialDensity(normalizedMaterial as MaterialSymbol);
            }
        }
    }

    /**
    * Send data to server to be traced
    */
    async function trace() {
        if (sending) return;

        message = '';
        failed = false;

        const valid =
            inRange(energy[0], 0, 1000) &&
            inRange(energy[1], 0, 1000) &&
            inRange(steps, 0, 10000) &&
            energy[0] <= energy[1] &&
            inRange(mirror.angle, -360, 360) &&
            inRange(mirror.density, -1, 100) &&
            inRange(mirror.roughness, 0, 1) &&
            inRange(mirror.linearPol_0, -1, 1) &&
            inRange(mirror.linearPol_45, -1, 1) &&
            inRange(mirror.CircularPol, -1, 1) &&
            isMaterialAllowed(mirror.material);

        if (!valid) {
            failed = true;
            message = isMaterialAllowed(mirror.material)
                ? 'Please enter valid numbers within the specified ranges.'
                : 'Please enter an allowed material symbol.';
            return;
        }

        const payload = {
            graphSettings: {
                eV: energy, // == [energy[0], energy[1]]
                steps,
            },
            mirrorSettings: {
                angle: mirror.angle,
                material: mirror.material.trim(),
                density: mirror.density,
                roughness: mirror.roughness,
                linearPol_0: mirror.linearPol_0,
                linearPol_45: mirror.linearPol_45,
                circularPol: mirror.CircularPol
            }
        };
        const submittedMetadata: TraceMetadata = payload;

        sending = true;

        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error(`Trace request failed (HTTP ${response.status}).`);
            }

            const result = (await response.json()) as TraceResult;
            traceResult = result;
            traceMetadata = submittedMetadata;
            onTrace?.(result);
            message = 'Trace complete.';
        } catch (error) {
            failed = true;
            message =
                error instanceof Error
                    ? error.message
                    : 'Unable to send the trace request.';
        } finally {
            sending = false;
        }
    }

    function downloadData(): void {
        if (!traceResult || !traceMetadata) return;

        const file = downloadFormat === 'json'
            ? createJsonFile(traceResult, traceMetadata)
            : downloadFormat === 'tsv'
              ? createTsvFile(traceResult, traceMetadata)
              : createCsvFile(traceResult, traceMetadata);
        const url = URL.createObjectURL(file);
        const link = document.createElement('a');
        link.href = url;
        link.download = file.name;
        link.click();
        URL.revokeObjectURL(url);
    }
</script>

<div class="trace-settings" aria-busy={sending}>
    <h3>Graph Settings</h3>
    <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <IntervalSlider
                    label="Energy"
                    bind:value={energy}
                    min={0}
                    max={1000}
                    step={1}
                />
            </Pane>
        </div>
        <span class="unit">eV</span>
    </div>
    <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <Stepper
                    label="Steps"
                    bind:value={steps}
                    min={0}
                    max={10000}
                    step={1}
                />
            </Pane>

        </div>
    <span class="unit"></span>
    </div>

    <h3>Mirror Settings</h3>
    <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <Slider
                    label="Angle"
                    bind:value={mirror.angle}
                    min={0.01}
                    max={90}
                    step={0.01}
                />
            </Pane>
        </div>
        <span class="unit">°</span>
    </div>

    <div class="row">
        <div
            class="field"
            class:invalid-material={!isMaterialAllowed(mirror.material) /* invalid material */}
        >
            <Pane position="inline" theme={settingsTheme}>
                <Text
                    label="Material"
                    bind:value={mirror.material}
                    on:change={updateDensity}
                />
            </Pane>
        </div>
        <span class="unit"></span>
    </div>

    <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <Stepper
                    label="Density"
                    bind:value={mirror.density}
                    min={0}
                    max={100}
                    step={0.01}
                />
            </Pane>
        </div>
        <span class="unit">g/cm³</span>
    </div>

        <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <Checkbox bind:value={autoUpdateDensity} label="Auto Update Density" />
            </Pane>
        </div>
        <span class="unit"></span>
    </div>

    <!--
    <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <Stepper
                    label="Roughness"
                    bind:value={mirror.roughness}
                    min={0}
                    max={1}
                    step={0.01}
                />
            </Pane>
        </div>
        <span class="unit">nm</span> put the roughness unit here
    </div>

    TODO: Below Polaritation Features not implemented yet into server methods. Does nothing currently
    <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <Stepper
                    label="s-Polarization"
                    bind:value={mirror.linearPol_0}
                    min={0}
                    max={1}
                    step={0.01}
                />
            </Pane>
        </div>
        <span class="unit"></span>
    </div>

    <div class="row">
        <div class="field">
            <Pane position="inline" theme={settingsTheme}>
                <Stepper
                    label="rp-polarization"
                    bind:value={mirror.linearPol_45}
                    min={0}
                    max={1}
                    step={0.01}
                />
            </Pane>
        </div>
        <span class="unit"></span>
    </div>

    <div class="row">
        <span class="unit"></span>
    </div>
    -->
    <Pane position="inline" theme={settingsTheme}>
        <Button
            title={sending ? 'Sending…' : 'Trace'}
            disabled={sending}
            on:click={trace}
        />
    </Pane>
    <div class="download-controls">
        <div class="download-button">
            <Pane position="inline" theme={settingsTheme}>
                <Button
                    title="Download Data"
                    disabled={!traceResult || !traceMetadata}
                    on:click={downloadData}
                />
            </Pane>
        </div>
        <select id="download-format" bind:value={downloadFormat}>
            <option value="json">.json</option>
            <option value="csv">.csv</option>
            <option value="tsv">.tsv</option>
        </select>
    </div>
    <hr/>
    <p role="status" class:error={failed}>{message}</p>
</div>

<style>
    .trace-settings {
        width: 100%;
        min-width: 0;
        overflow: hidden;
    }

    .download-controls {
        display: flex;
        align-items: center;
        gap: 0;
        margin-top: 0.75rem;
        padding-right: 8px;     /* That the File Format is correctly alligned */
    }

    .download-button {
        flex: 1;
        min-width: 0;
        display: flex;
        align-items: center;
    }

    .download-button > :global(div) {
        width: 100%;
        align-self: center;
    }

    .download-button :global(.tp-btnv) {
        width: 100%;
        height: 28px;
    }

    .download-button :global(.tp-btnv_t) {
        width: 100%;
        height: 28px;
        border-radius: 5px 0 0 5px;
    }

    .download-button :global(.tp-btnv button) {
        display: flex;
        align-items: center;
        justify-content: center;
        height: 28px;
        border-radius: 5px 0 0 5px;
    }

    .download-controls select {
        box-sizing: border-box;
        height: 28px;
        padding: 0 0.5rem;
        text-align: center;
        border: 0;
        border-radius: 0 5px 5px 0;
        background: #08477b;
        color: #fff;
        font: inherit;
        cursor: pointer;
    }

    .download-controls select:hover,
    .download-controls select:focus-visible {
        background: #0f82e1;
        outline: none;
    }

    /* Label */
    .trace-settings h3{
        font-size: var(--average-settings-label-size);
        color: var(--color-text-on-black);
        background: var(--color-label-backdrop);
        padding: 0.2rem;
    }

    /* Input Label and Input */
    .trace-settings :global(.tp-lblv_l),
    .trace-settings :global(input){
        font-size: var(--average-text-size);
    }

    .trace-settings :global(.tp-txtv_i) {
        border: 1px solid var(--color-input-field-color);
        border-radius: 0;
    }

    .trace-settings :global(.tp-btnv_t) {
        font-size: var(--average-text-size);
    }

    /* Field with a unit behind it */
    .row {
        display: flex;
        align-items: center;
    }

    .field {
        flex: 1;
        min-width: 0;
    }

    .field.invalid-material :global(.tp-txtv_i) {
        background: repeating-linear-gradient(
            45deg,
            var(--color-input-field-color),
            var(--color-input-field-color) 10px,
            #FDAFAF 10px,
            #FDAFAF 20px
        );
        border-color: #dc2626;
    }

    .unit {
        width: 3.5em;
        flex-shrink: 0;
        font-size: var(--average-text-size);
        color: var(--color-text-on-white);
    }

    p {
        margin: 0.75rem 0 0;
        font-size: 0.875rem;
    }

    p:empty {
        display: none;
    }

    .error {
        color: #dc2626;
    }
</style>
