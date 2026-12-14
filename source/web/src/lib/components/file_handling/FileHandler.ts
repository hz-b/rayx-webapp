export type ReflectivityData = {
    dataX: number[];
    dataY: number[];
};

export type TraceMetadata = {
    graphSettings: {
        eV: [number, number];
        steps: number;
    };
    mirrorSettings: {
        angle: number;
        material: string;
        density: number;
        roughness: number;
        linearPol_0: number;
        linearPol_45: number;
        circularPol: number;
    };
};

const headers = ['Photon Energy (eV)', 'Reflectivity'];

function csvRow(values: (string | number)[]): string {
    return values
        .map((value) => `"${String(value).replaceAll('"', '""')}"`)
        .join(',');
}

function tsvRow(values: (string | number)[]): string {
    return values
        .map((value) => String(value).replaceAll('\t', ' ').replaceAll('\r', ' ').replaceAll('\n', ' '))
        .join('\t');
}

function rows(data: ReflectivityData): [number, number][] {
    if (data.dataX.length !== data.dataY.length) {
        throw new Error('Energy and reflectivity data must have the same number of values.');
    }

    return data.dataX.map((energy, index) => [energy, data.dataY[index]]);
}

export function createJsonFile(data: ReflectivityData, metadata: TraceMetadata): File {
    const values = rows(data).map(([energy, reflectivity]) => ({
        'Photon Energy (eV)': energy,
        Reflectivity: reflectivity
    }));

    return new File([JSON.stringify({ metadata, data: values }, null, 2)], 'reflectivity.json', {
        type: 'application/json'
    });
}

export function createCsvFile(data: ReflectivityData, metadata: TraceMetadata): File {
    const metadataLines = [
        '# Graph Settings',
        csvRow(['# Energy Range (eV)', ...metadata.graphSettings.eV]),
        csvRow(['# Steps', metadata.graphSettings.steps]),
        '# Mirror Settings',
        ...Object.entries(metadata.mirrorSettings).map(([key, value]) => csvRow([`# ${key}`, value]))
    ];
    const content = [
        ...metadataLines,
        csvRow(headers),
        ...rows(data).map((row) => csvRow(row))
    ].join('\r\n');
    return new File([content], 'reflectivity.csv', { type: 'text/csv' });
}

export function createTsvFile(data: ReflectivityData, metadata: TraceMetadata): File {
    const metadataLines = [
        '# Graph Settings',
        tsvRow(['# Energy Range (eV)', ...metadata.graphSettings.eV]),
        tsvRow(['# Steps', metadata.graphSettings.steps]),
        '# Mirror Settings',
        ...Object.entries(metadata.mirrorSettings).map(([key, value]) => tsvRow([`# ${key}`, value]))
    ];
    const content = [
        ...metadataLines,
        tsvRow(headers),
        ...rows(data).map((row) => tsvRow(row))
    ].join('\r\n');
    return new File([content], 'reflectivity.tsv', { type: 'text/tab-separated-values' });
}
