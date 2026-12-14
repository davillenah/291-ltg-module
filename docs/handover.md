# Design handover

This harness resolves the electrical design. Diagrams, plans, 3D and BIM models, and any CAD tool or MCP server belong
to an independent harness (`modeler3d-harness`), which receives one envelope of the communication contract.

```
python harness.py run ../00-projects/<project>/<language>/lighting
python harness.py handoff ../00-projects/<project>/<language>/lighting --profile <profile>
```

The result is `.lightingharness/build/handoff/<profile>.json` inside the project. The requested names are listed in
`handoffs/<profile>.json`; asking for something nobody publishes is an error.

## Profiles
`cad-bim` (`handoffs/cad-bim.json`): the luminaire positions and totals of interior, exterior and emergency lighting, for the
drawing and 3D harness. A project with invented data is never handed over.

## Limits
The file holds project data: it stays with the project and is never committed.
