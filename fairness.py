def demographic_parity(df, target, sensitive, positive_label):
    groups = df[sensitive].dropna().unique()
    rates = {}

    for group in groups:
        group_data = df[df[sensitive] == group]
        total = len(group_data)
        positive = len(group_data[group_data[target] == positive_label])

        rate = (positive / total) * 100 if total else 0
        rates[str(group)] = round(rate, 2)

    max_rate = max(rates.values())
    min_rate = min(rates.values())

    bias_gap = round(abs(max_rate - min_rate), 2)
    fairness_score = round(100 - bias_gap, 2)

    return rates, bias_gap, fairness_score
