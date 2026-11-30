# Low Carbon Housing Coster

I spend my days pricing buildings, and I kept hitting the same wall. A client asks for a cheaper house, or a greener house, and nobody can see both numbers at once. Cost is in one spreadsheet, carbon is in another report nobody reads, and by the time the two meet, the design is already fixed.

So I built a small tool that prices a house two ways at the same time: cost in SGD, and embodied carbon in kgCO2e, side by side. Pick a design, see both numbers, see what a greener choice costs, and see what it saves.

## What it does

- **Prices three sample designs** for a small single-storey house, 90 sqm: conventional concrete, low-carbon hybrid, and timber and bamboo heavy.
- **Shows cost and carbon per sqm**, not just totals, so designs can be compared fairly.
- **Shows the tradeoff** against the conventional design: how much extra it costs, how much carbon it saves, and the extra cost per kgCO2e saved.
- **Recommends a design under a budget**: give it a budget in SGD, and it picks the lowest carbon design that fits. If none fits, it says so plainly.
- **Swaps one material for another**: take a design, swap OPC concrete for fly ash concrete, for example, and see the cost and carbon change straight away.

## The results

These are the real numbers from the sample data in this repo. All costs and designs are sample, not from a real project or a real client.

| Design | Cost SGD | Carbon kgCO2e | Cost per sqm | Carbon per sqm |
| --- | --- | --- | --- | --- |
| Conventional concrete | 31,620.00 | 32,480.00 | 351.33 | 360.89 |
| Low-carbon hybrid | 32,474.00 | 18,860.00 | 360.82 | 209.56 |
| Timber and bamboo heavy | 38,930.00 | 14,120.00 | 432.56 | 156.89 |

The hybrid is the story here. It costs SGD 854 more than the conventional house, about 3 percent, and saves 13,620 kgCO2e, about 42 percent. That is SGD 0.0627 of extra cost for each kgCO2e saved.

The timber and bamboo house saves more carbon, 18,360 kgCO2e, about 57 percent, but it costs SGD 7,310 more, about 23 percent. That is SGD 0.3981 per kgCO2e saved, about six times dearer per kg saved than the hybrid.

## The carbon data, honestly

This is the part I want to be clear about. The carbon factors in `data/materials.csv` are INDICATIVE, based on commonly published ranges, rounded for a demo. They are not certified product data, and they do not come from a specific database. I have not named a source because I did not use one.

A real project needs supplier-specific EPDs, Environmental Product Declarations, for the actual products being bought. Use this tool to compare options and to start a conversation, not to certify a building.

The same goes for the costs. They are sample SGD rates based on realistic Singapore construction patterns. They are not quotes, and they are not prices from a real project.

## Sample data

- `data/materials.csv` holds 18 materials across concrete, steel, frame, wall, plaster, floor, insulation, roof and paint. Each one has a unit, a sample cost per unit in SGD, an indicative carbon factor in kgCO2e per unit, and a short note on where it fits. Low-carbon options include fly ash concrete, recycled aggregate concrete, recycled steel, bamboo, timber, lime plaster and compressed earth block. Conventional options include OPC concrete, standard steel, fired clay brick and cement plaster.
- `data/designs.json` holds the three house designs, each as a list of quantities per material, for a 90 sqm single-storey house.

## How to run it

You need Python 3.10 or newer. There are no runtime dependencies, only the standard library.

Compare all three designs:

```bash
python -m coster compare
```

That prints the table above, plus the tradeoff lines. For the same totals as JSON:

```bash
python -m coster compare --json
```

Show one design in detail:

```bash
python -m coster show --design low-carbon-hybrid
```

List the materials library:

```bash
python -m coster list-materials
```

Recommend a design under a budget:

```bash
python -m coster recommend --budget 33000
```

That recommends the low-carbon hybrid, at SGD 32,474.00 and 18,860.00 kgCO2e, because it is the lowest carbon design that fits. Try a smaller budget and the answer changes:

```bash
python -m coster recommend --budget 32000
python -m coster recommend --budget 40000
```

At SGD 32,000 only the conventional house fits, so that is what it recommends, and it says so. At SGD 40,000 the timber and bamboo house fits, and it is the lowest carbon of the three.

Swap one material in a design:

```bash
python -m coster swap --design conventional --from concrete-opc --to concrete-flyash
```

That saves SGD 266.00 and 3,800.00 kgCO2e on the conventional house. Swaps only work inside the same group, concrete for concrete, wall for wall, and so on. A wall for a roof makes no sense, so the tool refuses it.

## Run the tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

36 tests, covering the materials library, the cost and carbon maths for all three designs, the tradeoff maths, the budget recommendation, the material swap, and the CLI.

## Scope, honestly

This is a demo coster for a portfolio, not a design tool for a real house. It prices materials only, not labour, preliminaries, or fees. It covers one small house, 90 sqm, with 18 sample materials. The carbon factors are indicative, the costs are sample, and the timber and bamboo design does not check structure, fire, or durability. Those checks belong to an engineer, on a real project, with real product data.

What is real here is the method: price cost and carbon together, in the same table, with the same quantities, so the tradeoff is visible before the design is fixed. That is the point. If a builder can see that a hybrid house saves 42 percent of the carbon for 3 percent more cost, the low-carbon choice stops being a guess.
