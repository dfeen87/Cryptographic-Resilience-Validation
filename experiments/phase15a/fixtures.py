"""Immutable Phase 14 witness extracts and reference digests for clean-room CI verification."""

DECLARED_PHASE11_SHA256 = {
    "RESULTS.json": "889a628c3ba2fd7a28b3b4adb52009215ddf2a69ddaf176b54dbcbe23fdedffb",
    "EXTENSIONS.json": "7e7b5bddbf98074e92e97c864b2c631591fe048a70b6e3b9bfe321a9b9940c23",
    "DUAL.json": "633d23d71f14702e68c35a6632f494d18f2d6a970c193a032e5d8b5ce3d12300",
    "REGTEST.json": "0270eea2da70904422c97e13a17a7a9c02ff9a2b30defdcce4d6dba58642c620",
}

DECLARED_PHASE14_SHA256 = {
    "PHASE14_COMPUTATIONAL_QUALIFICATION_RESULTS.json": "97a361f2187bc96e2003ea057cb82a8586790a3e2be73d1118cbd3f001af8ef3",
    "PHASE14_RAW_RECORDS.json": "cc2e7212c47e640eab8faae77a83967d9a528dc8b0dee8c2998e5fe5189d4a3f",
    "phase14_common.py": "3af15d21f9756ef9987b31d28b2b17c5c343e3ff7ac1f4ac785915aa21c64510",
    "campaign_a_containment.py": "06869add5c8d5bb4d0316999c06bd193670f601416163f0a55699c14c17a75ae",
    "campaign_b_quotient.py": "16620803e0b1b27380631b7c78e232eddb771972a7ee892b0e4b192b572bd2e5",
    "campaign_c_verification.py": "093b38b8d69a92a9dda1b8f966e1c60454f1238a367a7c1fcf0e1d28ef49368e",
    "campaign_d_quorums.py": "1baae5c66b75dbb162d46a7da8a035f7925ac77ff4fc88c8ce637833d79882cf",
    "campaign_e_maintenance.py": "515a85371524c4e5436f2e93abfbd4cdf072c0c8e5a9a4889422b95ad0878557",
    "campaign_f_reactive.py": "0325ba62ab479ecedf80a64d77d5b3ff5a19bdfd24a3f04c17ad9a5e5ffa15de",
    "campaign_g_optimization.py": "b6c8f219fdb82822f7eb5d09e9ea6d1a3ba8ab8d2c7d67a6c131c8d07a77c7cd",
    "campaign_h_entropy.py": "073b7c909176928daeedf458a5680c8d3cb5a7ff7730156264c6db4d6b9f29fa",
    "test_phase14.py": "5cc52583c40c90fb1c0bd9aca6e0ba66b4e99448c31a8998f9a38200b7da56c3",
    "run_phase14_qualification.py": "628dc42c72ab26bdd56a234208bb9a89ca13127431497b1a3f0f67b26dd326d9",
    "requirements_phase14.txt": "f291907863724b8b5608b66d4f4c02ec846fca225720c7769211c18e344e7a9a",
}

EXTRACTED_RAW_RECORDS = {
    "campaign_a_records": {
        "non_nested_cap_matroid_violation": {
            "tokens": [0, 1, 2],
            "windows": {"0": [0], "1": [1], "2": [2]},
            "window_caps": [{"times": [0, 1], "max_captures": 1}, {"times": [1, 2], "max_captures": 1}],
            "exchange_failure_pair": {"I": [1], "J": [0, 2]},
        },
        "u1a_false_positive_witnesses": [
            {"idx": 2, "rows": [[0, 1], [0, 1], [1, 1], [0, 0]], "windows": [[0], [0, 1, 2], [1], [1, 2]], "capacities": [2, 2, 2], "route_pairs": [[2, 0], [3, 2]], "TB": []},
            {"idx": 3, "rows": [[0, 0, 1, 0], [0, 1, 0, 1], [1, 0, 1, 0], [1, 0, 0, 0], [1, 0, 0, 0]], "windows": [[0, 1], [0, 1, 2], [0, 1], [], [2]], "capacities": [1, 2, 1], "route_pairs": [[4, 1], [3, 1], [3, 0]], "TB": []},
            {"idx": 5, "rows": [[1, 0, 1, 1], [0, 1, 1, 1], [0, 1, 0, 0], [0, 1, 1, 0], [1, 1, 1, 1]], "windows": [[2], [1], [0], [2], []], "capacities": [1, 2, 2], "route_pairs": [[4, 0], [3, 2], [0, 0]], "TB": [2]},
            {"idx": 14, "rows": [[0, 0, 0], [1, 0, 1], [0, 1, 0]], "windows": [[0, 1], [2], [2]], "capacities": [2, 1, 2], "route_pairs": [[0, 2], [2, 1], [2, 0]], "TB": [1]},
            {"idx": 33, "rows": [[0, 1, 0], [0, 0, 1], [1, 1, 1]], "windows": [[1], [0, 2], [2]], "capacities": [1, 2, 2], "route_pairs": [[0, 1], [1, 2], [2, 0]], "TB": []},
        ],
    },
    "campaign_c_records": {
        "partial_match_collapse_witnesses": [
            {"rows": [[1, 0, 0], [1, 0, 1], [1, 1, 1], [0, 1, 0]], "adj": [[], [], [0], [0]], "route": [0, 1], "K": 2, "binary_prob": {"numerator": 1, "denominator": 2}, "partial_count_prob": {"numerator": 3, "denominator": 4}, "partial_mask_prob": {"numerator": 1, "denominator": 1}},
            {"rows": [[0, 1, 0], [0, 1, 1], [1, 0, 1], [0, 1, 1]], "adj": [[], [0], [], []], "route": [0, 1, 2], "K": 2, "binary_prob": {"numerator": 1, "denominator": 2}, "partial_count_prob": {"numerator": 3, "denominator": 4}, "partial_mask_prob": {"numerator": 1, "denominator": 1}},
            {"rows": [[1, 0, 0], [1, 1, 1], [1, 0, 0], [0, 1, 0]], "adj": [[0], [0], [0], [0]], "route": [1, 2, 3], "K": 2, "binary_prob": {"numerator": 1, "denominator": 2}, "partial_count_prob": {"numerator": 3, "denominator": 4}, "partial_mask_prob": {"numerator": 1, "denominator": 1}},
            {"rows": [[0, 0, 1], [0, 1, 0], [1, 1, 1], [1, 0, 0]], "adj": [[], [], [0], []], "route": [1, 2, 3], "K": 2, "binary_prob": {"numerator": 1, "denominator": 2}, "partial_count_prob": {"numerator": 3, "denominator": 4}, "partial_mask_prob": {"numerator": 1, "denominator": 1}},
            {"rows": [[0, 0, 1], [1, 1, 0], [1, 0, 1], [0, 1, 1]], "adj": [[], [], [], []], "route": [0, 1, 2], "K": 3, "binary_prob": {"numerator": 3, "denominator": 8}, "partial_count_prob": {"numerator": 3, "denominator": 4}, "partial_mask_prob": {"numerator": 1, "denominator": 1}},
        ],
        "explicit_partial_match_interleaving_witness": {
            "worlds": [[0, 0, 0, 0], [0, 0, 0, 1], [1, 0, 0, 2], [0, 0, 1, 0], [0, 1, 2, 0]],
            "weights": [1, 1, 1, 1, 1],
            "cap_budget": 1,
            "route": [2, 3],
            "K": 2,
        },
    },
    "campaign_g_records": {
        "open_regime_m3_b1_async_vs_sync_witnesses": [
            {"m": 3, "b": 1, "q": 4, "loads": [1, 1, 1], "domain_prices": [[5, 1], [2], [2]], "sync_optimal": 10, "async_optimal": 9},
            {"m": 3, "b": 1, "q": 4, "loads": [1, 1, 1], "domain_prices": [[1], [2], [5, 1]], "sync_optimal": 8, "async_optimal": 7},
            {"m": 3, "b": 1, "q": 4, "loads": [1, 1, 1], "domain_prices": [[1, 50], [2], [1]], "sync_optimal": 8, "async_optimal": 7},
            {"m": 3, "b": 1, "q": 4, "loads": [1, 1, 1, 1], "domain_prices": [[2], [10], [5, 5]], "sync_optimal": 51, "async_optimal": 46},
            {"m": 3, "b": 1, "q": 4, "loads": [1, 1, 1, 1], "domain_prices": [[5], [1], [50, 5]], "sync_optimal": 33, "async_optimal": 28},
        ],
    },
}
