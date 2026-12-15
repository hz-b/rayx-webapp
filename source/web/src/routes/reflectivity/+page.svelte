<script lang="ts">
    import ContentWindow from "#lib/components/ui/ContentWindow.svelte";
    import Header from "#lib/components/ui/Header.svelte";
    import ReflectivityTraceSettings from "#lib/components/forms/ReflectivityTraceSettings.svelte";
    import ReflectivityGraph from "#lib/components/ui/ReflectivityGraph.svelte";
    import DisclaimerTable from "#lib/components/ui/DisclaimerTable.svelte";

    let traceResult = $state<{
        dataX: number[];
        dataY: number[];
        material: string;
        density: number;
        angle: number;
    } | null>(null);
</script>

<Header/>
<main>
    <ContentWindow title="Settings" width={35} expandable>
        <ReflectivityTraceSettings
            endpoint="http://localhost:8000/api/reflectivity"
            onTrace={(result) => (traceResult = result)}
        />
        <DisclaimerTable />
    </ContentWindow>
    <ContentWindow title="Graph Viewer" width={65}>
        <ReflectivityGraph
            dataX={traceResult?.dataX}
            dataY={traceResult?.dataY}
            material={traceResult?.material}
            angle={traceResult?.angle}
            density={traceResult?.density}
        />
    </ContentWindow>
</main>

<style>
    main{
        margin: 2rem;
        flex-flow: row;
        display: flex;
        height: 80vh;
    }

    @media (max-width: 1000px){
        main{
            flex-flow: column;
            height: 100%;
        }
    }
</style>
