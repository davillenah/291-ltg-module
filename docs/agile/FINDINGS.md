# Findings

Internal technical findings. External facts with sources go to `knowledge/research.json` instead.

## FND-001 Escape-lighting criteria of the source are recalled, not read
The antipanic criteria of EPC-291 (0.5 lx minimum, ratio 40, as "recalled from EN 1838") are typical values with
confidence 0.5. `shared/escape_lighting.size_grid` takes them as arguments; the `emergency-lighting` module must read
them from the project inputs and mark them `pending review` until a person confirms them against the standard of the project.

## FND-002 Interpolation of the utilisation table differs from the teaching article
Between reflectance columns the source weights by inverse distance; the article averages four cells, and the source
README records about 0.92 against the article's 0.96. `shared/utilisation.lookup` keeps the source behaviour and takes
the power and the match tolerance as arguments. It is a method choice of the module, to confirm with the lighting expert.

## FND-003 Source verifies with the installed luminaires, not with the exercise count
The closing exercise of the teaching article verifies with 5 luminaires although its own 3 x 2 grid holds 6. The source
(and `lumen_method.average_lux`) uses the installed count, which gives 395.5 lx instead of 329.6 lx. Kept on purpose.

## FND-004 Published envelopes must not carry wording
A name written in a language inside a published value made the envelope differ between the Spanish and the English run.
The catalogue and the room summaries are published without names; the golden rule "a translation never changes a value"
now also holds for the whole envelope (`tests/integration/test_lighting_pipeline.py`).

## FND-005 The source mixes data kinds in one folder
`epc_lighting/data/` held quotes of teaching articles next to typical values; only `rules/` and `standards/` were
norms. They go to three places: `knowledge/standards/` (published standards, with page), `library/memory/` (anything
else, private) and the inputs of each project (every design value).

## FND-006 A rule of AEA 90364-7-771 is shared with the electrical discipline
The lighting-outlet rules (stairs, fans, wet-location control, density in stores) were in the electrical engine of
EPC-291. They are stored here as reference data; any calculation that depends on them reaches the electrical harness only
through the communication contract.
