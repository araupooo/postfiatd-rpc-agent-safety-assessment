# Postfiatd RPC agent-safety assessment pack

Pinned upstream postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`.

- `report.md` — inventory permalinks, policy model, findings.
- `checker/inventory.json` — script-extracted method/role/line table.
- `checker/policy_checker.py` — four policy cases.
- `evidence/` — unedited checker log + SHA256SUMS.

Reproduce: `bash run_all.sh`. CI: clean runner, same command.
Modelled vs source-derived labelled in report; not live-tested.
