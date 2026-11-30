"""
Small FastAPI stand-in for the trace API during frontend development.

Run from the repository root with:
    uv run python source/web/tests/dummy_server.py
"""

from math import cos, sin, radians

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Annotated
from source.api.scripts.Materials import MATERIALS
from source.api.scripts.rml import set_value_in_rml
from source.api.scripts.math_methods import (
    generate_energy_beamlines,
    get_electric_field_vector,
)
import numpy as np
import pandas as pd

app = FastAPI(title="Dummy RAYX API")

EnergyEV = Annotated[float, Field(ge=0, le=1000)]


class GraphSettings(BaseModel):
    eV: tuple[EnergyEV, EnergyEV]


class MirrorSettings(BaseModel):
    angle: float = Field(ge=-360, le=360)
    material: str = ""
    density: float = Field(default=-1, ge=-1, le=100)
    roughness: float = Field(default=1, ge=0, le=1)
    linearPol_0: float = Field(default=0, ge=-1, le=1)
    linearPol_45: float = Field(default=0, ge=-1, le=1)
    circularPol: float = Field(default=0, ge=-1, le=1)


class TraceRequest(BaseModel):
    graphSettings: GraphSettings
    mirrorSettings: MirrorSettings


class TraceResponse(BaseModel):
    message: str
    dataX: list[float]
    dataY: list[float]
    material: str
    density: float
    angle: float


# The frontend dev server runs on a separate port. Keep this permissive for
# local development; narrow the allowed origins if this server is deployed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return "Hello from the dummy"


@app.get("/health")
def health() -> dict[str, str]:
    """Simple liveness check."""
    return {"status": "ok"}


@app.post("/api/reflectivity", response_model=TraceResponse)
def trace(request: TraceRequest) -> TraceResponse:
    """Return a deterministic mock reflectivity curve for the submitted settings."""

    # Create a list of all the beamlines
    beamlines = []
    incoming_rays = []
    outgoing = []
    incoming_efields = []
    outgoing_efields = []

    # Get the absolute path of the rml-file
    path = "./example_beamlines/reflectivity.rml"

    # Change and store params depending on POST request
    angle = request.mirrorSettings.angle
    material = request.mirrorSettings.material

    # TODO: Flag for illegal materials here

    density = request.mirrorSettings.density

    if density < -1:
        density = MATERIALS[material]

    roughness = request.mirrorSettings.roughness

    angle_rad = radians(request.mirrorSettings.angle)

    direction = {
        "x": cos(angle_rad),
        "y": 0.0,
        "z": sin(angle_rad),
    }

    linearPol_0 = request.mirrorSettings.linearPol_0
    linearPol_45 = request.mirrorSettings.linearPol_45
    circularPol = request.mirrorSettings.circularPol

    # Overwrite the values in the rml file
    set_value_in_rml(path, "worldXdirection", direction)
    set_value_in_rml(path, "grazingIncAngle", angle)
    set_value_in_rml(path, "elementSubstrate", material)
    set_value_in_rml(path, "densitySubstrate", density)
    set_value_in_rml(path, "roughnessSubstrate", roughness)
    set_value_in_rml(path, "linearPol_0", linearPol_0)
    set_value_in_rml(path, "linearPol_45", linearPol_45)
    set_value_in_rml(path, "circularPol", circularPol)

    beamlines = generate_energy_beamlines(
        path,
        min_e=int(request.graphSettings.eV[0]),
        max_e=int(request.graphSettings.eV[1]),
    )

    # Dataframe to hold the electric field strength (eV) for each element as well as the reflectivity used to plot the reflectivity curve
    columns = ["eV", "reflectivity"]
    electric_fields = pd.DataFrame(columns=columns)

    # Loop through the generated beamlines and trace each
    for beamline in beamlines:
        # Trace beamline using RAYX depending on the index
        # beamline = beamlines[beamlines.index(beamline)]
        traced_beamline = beamline.trace()

        # Create a pandas dataframe for the traced beamline
        columns = [
            "direction_x",
            "direction_y",
            "direction_z",
            "electric_field_x",
            "electric_field_y",
            "electric_field_z",
            "energy",
            "event_type",
            "last_element_id",
            "order",
            "path_length",
            "position_x",
            "position_y",
            "position_z",
            "ray_id",
            "source_id",
        ]

        df = pd.DataFrame({col: getattr(traced_beamline, col) for col in columns})

        last_element = df["last_element_id"]

        # region Reflectivity Calculations
        electric_field_source = 0
        electric_field_mirror = 0

        # Get the electric field strength for the source
        # Get Ein
        for source in range(len(beamline.sources)):
            mask = last_element == source
            Ein = get_electric_field_vector(df[mask])  # Ein: complex [Ex,Ey,Ez]
            print("=" * 50)
            print("EIN: ", Ein)
            electric_field_source = Ein
            incoming_rays.append(float(np.real(np.vdot(Ein, Ein))))
            incoming_efields.append(
                {
                    "ex": complex(Ein[0]),
                    "ey": complex(Ein[1]),
                    "ez": complex(Ein[2]),
                }
            )

            # Get Eout
            if len(beamline.elements) < 1:
                print("No elements in beamline")
            else:
                mask = last_element == len(beamline.sources)
                Eout = get_electric_field_vector(df[mask])  # Eout: complex [Ex,Ey,Ez]
                print("EOUT: ", Eout)
                electric_field_mirror = Eout
                outgoing.append(float(np.real(np.vdot(Eout, Eout))))
                outgoing_efields.append(
                    {
                        "ex": complex(Eout[0]),
                        "ey": complex(Eout[1]),
                        "ez": complex(Eout[2]),
                    }
                )

            # Supervisor's formula
            Ein_intensity = np.real(
                np.vdot(electric_field_source, electric_field_source)
            )
            Eout_intensity = np.real(
                np.vdot(electric_field_mirror, electric_field_mirror)
            )
            reflectivity = (
                float(Eout_intensity / Ein_intensity) if Ein_intensity != 0 else 0.0
            )
            print("R:", Eout_intensity, "/", Ein_intensity, "=", reflectivity)

            # Add the electric field strength and reflectivity to the dataframe
            electric_fields = pd.concat(
                [
                    electric_fields,
                    pd.DataFrame(
                        [
                            {
                                "eV": beamline.sources[0].energy,
                                "reflectivity": reflectivity,
                            }
                        ]
                    ),
                ],
                ignore_index=True,
            )

    electric_fields = electric_fields.sort_values("eV")

    return TraceResponse(
        message="Dummy trace generated.",
        dataX=electric_fields["eV"],
        dataY=electric_fields["reflectivity"],
        material=request.mirrorSettings.material or "Unknown",
        density=request.mirrorSettings.density,
        angle=request.mirrorSettings.angle,
    )
