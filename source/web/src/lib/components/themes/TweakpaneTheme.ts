import type { Theme } from "svelte-tweakpane-ui";
import { HZBColorThemeLight } from "./Colors";

export const settingsTheme: Theme = {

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
