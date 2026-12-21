### Linux の NEW AGENT が既定のまま起動できる

Telemetry が Computer use を使えないと返す環境（WSL ではない Linux など）では、Computer use を Off に固定し、理由をボタンに表示します。これまでは Control が既定になり、cua-driver が見つからず起動に失敗していました。
