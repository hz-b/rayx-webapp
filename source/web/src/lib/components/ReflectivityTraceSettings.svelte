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
    import {type Theme } from 'svelte-tweakpane-ui';
    import { HZBColorThemeLight } from './Colors';
    import MATERIALS from '#lib/Materials.json';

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

    const settingsTheme: Theme = {

        // Overall appearance
        baseBackgroundColor: 'transparent',
        baseShadowColor: 'transparent',
        baseFontFamily: 'Roboto, sans-serif',
        baseBorderRadius: '8px',

        // Control shape and layout
        bladeBorderRadius: '5px',
        bladeHorizontalPadding: '8px',
        bladeValueWidth: '50%',

        // Headers and spacing
        containerHorizontalPadding: '8px',
        containerVerticalPadding: '8px',
        containerUnitSize: '28px',
        containerUnitSpacing: '8px',

        // Labels
        labelForegroundColor: '#475569',

        // Inputs
        inputBackgroundColor: HZBColorThemeLight.input_field_color,
        inputBackgroundColorHover: HZBColorThemeLight.input_field_hover,
        inputBackgroundColorFocus: HZBColorThemeLight.input_field_focus,
        inputBackgroundColorActive: HZBColorThemeLight.input_field_focus,
        inputForegroundColor: HZBColorThemeLight.text_on_white,

        // Slider tracks
        grooveForegroundColor: HZBColorThemeLight.primary,

        // Buttons
        buttonBackgroundColor: HZBColorThemeLight.primary,
        buttonBackgroundColorHover: HZBColorThemeLight.secondary,
        buttonBackgroundColorFocus: HZBColorThemeLight.secondary,
        buttonBackgroundColorActive: HZBColorThemeLight.third_option,
        buttonForegroundColor: HZBColorThemeLight.text_on_black
    };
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
        <span class="unit">nm</span> <!-- put the roughness unit here -->
    </div>

    <!-- TODO: Below Polaritation Features not implemented yet into server methods. Does nothing currently -->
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

    <Pane position="inline" theme={settingsTheme}>
        <Button
            title={sending ? 'Sending…' : 'Trace'}
            disabled={sending}
            on:click={trace}
        />
    </Pane>

    <p role="status" class:error={failed}>{message}</p>
</div>

<style>
    .trace-settings {
        width: 100%;
        min-width: 0;
        overflow: hidden;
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
