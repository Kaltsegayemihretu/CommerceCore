# CommerceCore

CommerceCore runs a small shop in memory. A shopper buys two mugs, the warehouse reserves them, a payment is captured, and staff later authorize a return. The receipt, stock alert, shipment, customer inbox, ledger and audit trail make every step observable. Each run starts with the same stock, customers and order numbers.

## Run the shop

From the CommerceCore directory, use Python 3.11 and Git. Running the backend needs only Python. Install pytest to run the checks.

```sh
python main.py
python main.py catalog
python main.py checkout
python main.py ship
python main.py report
python main.py refund
python main.py cancel
python -m pip install -r requirements.txt
python -m pytest -q
```

The example prints JSON in integer cents. The two mugs cost 4,000 cents before discount. Ada's member discount is 400 cents and tax is 180 cents. The resulting charge is 3,780 cents. A shipment has a tracking reference, an approved refund writes a separate payment entry, and a sales report can be reconciled with the original charge. Use normal Python functions against one `Store` to carry state between operations. See [workflows](docs/WORKFLOWS.md) and [architecture](docs/ARCHITECTURE.md).

## Explore the Git history

```sh
git tag --sort=refname
git log --oneline --decorate --first-parent
git diff 01-baseline 02-notification-disconnect
```

The ten numbered tags form one linear history. `01-baseline` is the healthy reference. `02-notification-disconnect` still takes payment, but its checkout path omits the buyer's confirmation. Later tags retain earlier changes. Their pytest suites expose the missing integrations. The untagged `main` handoff restores those integrations and includes the complete demonstration kit.

To explore a tagged checkout while keeping the guide open on `main`, use a sibling worktree.

```sh
git worktree add --detach ../commercecore-baseline 01-baseline
```

On `main`, open [the presenter guide](demo/DEMO_GUIDE.md), [scenario index](demo/SCENARIOS.md), [expected findings](demo/EXPECTED_FINDINGS.md), [observed RepoTrace results](demo/MEASURED_RESULTS.md) and [pytest results](demo/TEST_RESULTS.md). All comparisons read Git objects and leave your checkout in place.

```sh
python demo/validate_scenarios.py
python demo/validate_scenarios.py --quick
python demo/measure_repotrace.py --repotrace-root /path/to/repotrace
```

The full validator starts the application at each tag, checks business outcomes, and runs each tagged pytest suite. It succeeds when the passing and failing tests match the recorded history. The quick check reads only Git and the explicit Python call graph. The measurement command runs the actual RepoTrace change engine. From the RepoTrace directory, an individual comparison looks like this.

```sh
python -m repotrace change samples/commercecore --base 01-baseline --head 02-notification-disconnect
```
