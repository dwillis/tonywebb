# Match Index Comparison Results

## Files Loaded

| File | Unique (matchup, page, date, content_type) rows |
|------|---------------------------------------------------|
| claude-opus-5.6 | 1144 |
| claude-sonnet-5.6 | 3674 |
| deepseek-v4-pro | 2078 |
| deepseek-v4-pro_cloud_1895 | 2040 |
| deepseekv4pro_reconciled | 2335 |
| gemini_glm | 1952 |
| gemma4_26b_reconciled | 2338 |
| glm52_cleaned | 1884 |
| glm52_reconciled | 1964 |
| kimi-k2.6 | 2306 |
| minimax3_cleaned | 1841 |
| minimaxm3_reconciled | 1997 |
| mistral-large-3-675b-cloud | 2396 |
| mistral_large_3_cleaned | 2134 |
| nemotron_3_super_cleaned | 1763 |
| qwen3.5_397b-cloud | 2206 |
| qwen3.5_397b-cloud_cleaned | 1947 |
| qwen3.5_397b-cloud_fixed | 2192 |
| qwen3.5_cloud | 2173 |
| qwen35_9b_reconciled | 2392 |
| qwen36_35b_reconciled | 2221 |
| reconciled_glm | 1930 |
| sonnet46_reconciled | 2010 |

- **Union across all files:** 13,584
- **Intersection across all files:** 87

---

## Pairwise Shared (matchup, page, date, content_type) Counts

|  | claude-opus-5.6 | claude-sonnet-5.6 | deepseek-v4-pro | deepseek-v4-pro_cloud_1895 | deepseekv4pro_reconciled | gemini_glm | gemma4_26b_reconciled | glm52_cleaned | glm52_reconciled | kimi-k2.6 | minimax3_cleaned | minimaxm3_reconciled | mistral-large-3-675b-cloud | mistral_large_3_cleaned | nemotron_3_super_cleaned | qwen3.5_397b-cloud | qwen3.5_397b-cloud_cleaned | qwen3.5_397b-cloud_fixed | qwen3.5_cloud | qwen35_9b_reconciled | qwen36_35b_reconciled | reconciled_glm | sonnet46_reconciled |
| -- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| **claude-opus-5.6** | 1144 | 859 | 330 | 376 | 472 | 372 | 388 | 374 | 409 | 315 | 370 | 430 | 326 | 345 | 291 | 286 | 346 | 324 | 302 | 314 | 353 | 411 | 394 |
| **claude-sonnet-5.6** | 859 | 3674 | 801 | 948 | 1098 | 1003 | 954 | 884 | 1021 | 774 | 866 | 994 | 789 | 789 | 690 | 676 | 795 | 693 | 659 | 718 | 865 | 974 | 988 |
| **deepseek-v4-pro** | 330 | 801 | 2078 | 922 | 1011 | 976 | 945 | 1108 | 957 | 1199 | 1109 | 931 | 1184 | 1090 | 965 | 1063 | 1144 | 1021 | 1091 | 782 | 900 | 952 | 949 |
| **deepseek-v4-pro_cloud_1895** | 376 | 948 | 922 | 2040 | 1585 | 1120 | 1135 | 1013 | 1195 | 889 | 1007 | 1143 | 933 | 1023 | 815 | 822 | 977 | 798 | 777 | 880 | 1024 | 1172 | 1180 |
| **deepseekv4pro_reconciled** | 472 | 1098 | 1011 | 1585 | 2335 | 1279 | 1371 | 1136 | 1447 | 981 | 1113 | 1418 | 1015 | 1132 | 907 | 908 | 1108 | 910 | 877 | 1037 | 1267 | 1428 | 1453 |
| **gemini_glm** | 372 | 1003 | 976 | 1120 | 1279 | 1952 | 1184 | 1179 | 1382 | 986 | 1110 | 1166 | 986 | 1096 | 937 | 889 | 1131 | 918 | 862 | 921 | 1102 | 1397 | 1307 |
| **gemma4_26b_reconciled** | 388 | 954 | 945 | 1135 | 1371 | 1184 | 2338 | 1071 | 1311 | 970 | 1017 | 1281 | 942 | 990 | 903 | 892 | 1065 | 866 | 848 | 1058 | 1249 | 1284 | 1398 |
| **glm52_cleaned** | 374 | 884 | 1108 | 1013 | 1136 | 1179 | 1071 | 1884 | 1193 | 1148 | 1281 | 1105 | 1108 | 1245 | 1032 | 1029 | 1263 | 1043 | 998 | 832 | 993 | 1176 | 1188 |
| **glm52_reconciled** | 409 | 1021 | 957 | 1195 | 1447 | 1382 | 1311 | 1193 | 1964 | 995 | 1081 | 1342 | 968 | 1089 | 901 | 875 | 1086 | 885 | 864 | 1015 | 1222 | 1560 | 1434 |
| **kimi-k2.6** | 315 | 774 | 1199 | 889 | 981 | 986 | 970 | 1148 | 995 | 2306 | 1086 | 962 | 1199 | 1102 | 972 | 1036 | 1160 | 1011 | 1082 | 829 | 917 | 981 | 959 |
| **minimax3_cleaned** | 370 | 866 | 1109 | 1007 | 1113 | 1110 | 1017 | 1281 | 1081 | 1086 | 1841 | 1138 | 1128 | 1263 | 1017 | 1029 | 1287 | 1069 | 1027 | 816 | 967 | 1052 | 1098 |
| **minimaxm3_reconciled** | 430 | 994 | 931 | 1143 | 1418 | 1166 | 1281 | 1105 | 1342 | 962 | 1138 | 1997 | 984 | 1029 | 864 | 850 | 1057 | 873 | 856 | 988 | 1163 | 1307 | 1367 |
| **mistral-large-3-675b-cloud** | 326 | 789 | 1184 | 933 | 1015 | 986 | 942 | 1108 | 968 | 1199 | 1128 | 984 | 2396 | 1336 | 943 | 1072 | 1216 | 1050 | 1157 | 794 | 901 | 955 | 959 |
| **mistral_large_3_cleaned** | 345 | 789 | 1090 | 1023 | 1132 | 1096 | 990 | 1245 | 1089 | 1102 | 1263 | 1029 | 1336 | 2134 | 1044 | 1105 | 1351 | 1121 | 1064 | 824 | 946 | 1067 | 1092 |
| **nemotron_3_super_cleaned** | 291 | 690 | 965 | 815 | 907 | 937 | 903 | 1032 | 901 | 972 | 1017 | 864 | 943 | 1044 | 1763 | 917 | 1128 | 915 | 857 | 818 | 853 | 887 | 905 |
| **qwen3.5_397b-cloud** | 286 | 676 | 1063 | 822 | 908 | 889 | 892 | 1029 | 875 | 1036 | 1029 | 850 | 1072 | 1105 | 917 | 2206 | 1177 | 1508 | 1328 | 697 | 837 | 845 | 891 |
| **qwen3.5_397b-cloud_cleaned** | 346 | 795 | 1144 | 977 | 1108 | 1131 | 1065 | 1263 | 1086 | 1160 | 1287 | 1057 | 1216 | 1351 | 1128 | 1177 | 1947 | 1210 | 1119 | 877 | 1012 | 1059 | 1102 |
| **qwen3.5_397b-cloud_fixed** | 324 | 693 | 1021 | 798 | 910 | 918 | 866 | 1043 | 885 | 1011 | 1069 | 873 | 1050 | 1121 | 915 | 1508 | 1210 | 2192 | 1343 | 713 | 845 | 855 | 914 |
| **qwen3.5_cloud** | 302 | 659 | 1091 | 777 | 877 | 862 | 848 | 998 | 864 | 1082 | 1027 | 856 | 1157 | 1064 | 857 | 1328 | 1119 | 1343 | 2173 | 687 | 819 | 826 | 901 |
| **qwen35_9b_reconciled** | 314 | 718 | 782 | 880 | 1037 | 921 | 1058 | 832 | 1015 | 829 | 816 | 988 | 794 | 824 | 818 | 697 | 877 | 713 | 687 | 2392 | 1044 | 990 | 991 |
| **qwen36_35b_reconciled** | 353 | 865 | 900 | 1024 | 1267 | 1102 | 1249 | 993 | 1222 | 917 | 967 | 1163 | 901 | 946 | 853 | 837 | 1012 | 845 | 819 | 1044 | 2221 | 1214 | 1230 |
| **reconciled_glm** | 411 | 974 | 952 | 1172 | 1428 | 1397 | 1284 | 1176 | 1560 | 981 | 1052 | 1307 | 955 | 1067 | 887 | 845 | 1059 | 855 | 826 | 990 | 1214 | 1930 | 1408 |
| **sonnet46_reconciled** | 394 | 988 | 949 | 1180 | 1453 | 1307 | 1398 | 1188 | 1434 | 959 | 1098 | 1367 | 959 | 1092 | 905 | 891 | 1102 | 914 | 901 | 991 | 1230 | 1408 | 2010 |

---

## Pairwise Jaccard Similarity (|A∩B| / |A∪B|)

|  | claude-opus-5.6 | claude-sonnet-5.6 | deepseek-v4-pro | deepseek-v4-pro_cloud_1895 | deepseekv4pro_reconciled | gemini_glm | gemma4_26b_reconciled | glm52_cleaned | glm52_reconciled | kimi-k2.6 | minimax3_cleaned | minimaxm3_reconciled | mistral-large-3-675b-cloud | mistral_large_3_cleaned | nemotron_3_super_cleaned | qwen3.5_397b-cloud | qwen3.5_397b-cloud_cleaned | qwen3.5_397b-cloud_fixed | qwen3.5_cloud | qwen35_9b_reconciled | qwen36_35b_reconciled | reconciled_glm | sonnet46_reconciled |
| -- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| **claude-opus-5.6** | 1.000 | 0.217 | 0.114 | 0.134 | 0.157 | 0.137 | 0.125 | 0.141 | 0.152 | 0.100 | 0.141 | 0.159 | 0.101 | 0.118 | 0.111 | 0.093 | 0.126 | 0.108 | 0.100 | 0.097 | 0.117 | 0.154 | 0.143 |
| **claude-sonnet-5.6** | 0.217 | 1.000 | 0.162 | 0.199 | 0.224 | 0.217 | 0.189 | 0.189 | 0.221 | 0.149 | 0.186 | 0.213 | 0.149 | 0.157 | 0.145 | 0.130 | 0.165 | 0.134 | 0.127 | 0.134 | 0.172 | 0.210 | 0.210 |
| **deepseek-v4-pro** | 0.114 | 0.162 | 1.000 | 0.288 | 0.297 | 0.320 | 0.272 | 0.388 | 0.310 | 0.376 | 0.395 | 0.296 | 0.360 | 0.349 | 0.336 | 0.330 | 0.397 | 0.314 | 0.345 | 0.212 | 0.265 | 0.312 | 0.302 |
| **deepseek-v4-pro_cloud_1895** | 0.134 | 0.199 | 0.288 | 1.000 | 0.568 | 0.390 | 0.350 | 0.348 | 0.425 | 0.257 | 0.350 | 0.395 | 0.266 | 0.325 | 0.273 | 0.240 | 0.325 | 0.232 | 0.226 | 0.248 | 0.316 | 0.419 | 0.411 |
| **deepseekv4pro_reconciled** | 0.157 | 0.224 | 0.297 | 0.568 | 1.000 | 0.425 | 0.415 | 0.368 | 0.507 | 0.268 | 0.363 | 0.487 | 0.273 | 0.339 | 0.284 | 0.250 | 0.349 | 0.252 | 0.242 | 0.281 | 0.385 | 0.503 | 0.502 |
| **gemini_glm** | 0.137 | 0.217 | 0.320 | 0.390 | 0.425 | 1.000 | 0.381 | 0.444 | 0.545 | 0.301 | 0.414 | 0.419 | 0.293 | 0.367 | 0.337 | 0.272 | 0.409 | 0.285 | 0.264 | 0.269 | 0.359 | 0.562 | 0.492 |
| **gemma4_26b_reconciled** | 0.125 | 0.189 | 0.272 | 0.350 | 0.415 | 0.381 | 1.000 | 0.340 | 0.438 | 0.264 | 0.322 | 0.419 | 0.248 | 0.284 | 0.282 | 0.244 | 0.331 | 0.236 | 0.232 | 0.288 | 0.377 | 0.430 | 0.474 |
| **glm52_cleaned** | 0.141 | 0.189 | 0.388 | 0.348 | 0.368 | 0.444 | 0.340 | 1.000 | 0.449 | 0.377 | 0.524 | 0.398 | 0.349 | 0.449 | 0.395 | 0.336 | 0.492 | 0.344 | 0.326 | 0.242 | 0.319 | 0.446 | 0.439 |
| **glm52_reconciled** | 0.152 | 0.221 | 0.310 | 0.425 | 0.507 | 0.545 | 0.438 | 0.449 | 1.000 | 0.304 | 0.397 | 0.512 | 0.285 | 0.362 | 0.319 | 0.266 | 0.384 | 0.271 | 0.264 | 0.304 | 0.412 | 0.668 | 0.565 |
| **kimi-k2.6** | 0.100 | 0.149 | 0.376 | 0.257 | 0.268 | 0.301 | 0.264 | 0.377 | 0.304 | 1.000 | 0.355 | 0.288 | 0.342 | 0.330 | 0.314 | 0.298 | 0.375 | 0.290 | 0.319 | 0.214 | 0.254 | 0.301 | 0.286 |
| **minimax3_cleaned** | 0.141 | 0.186 | 0.395 | 0.350 | 0.363 | 0.414 | 0.322 | 0.524 | 0.397 | 0.355 | 1.000 | 0.421 | 0.363 | 0.466 | 0.393 | 0.341 | 0.515 | 0.361 | 0.344 | 0.239 | 0.312 | 0.387 | 0.399 |
| **minimaxm3_reconciled** | 0.159 | 0.213 | 0.296 | 0.395 | 0.487 | 0.419 | 0.419 | 0.398 | 0.512 | 0.288 | 0.421 | 1.000 | 0.289 | 0.332 | 0.298 | 0.254 | 0.366 | 0.263 | 0.258 | 0.291 | 0.381 | 0.499 | 0.518 |
| **mistral-large-3-675b-cloud** | 0.101 | 0.149 | 0.360 | 0.266 | 0.273 | 0.293 | 0.248 | 0.349 | 0.285 | 0.342 | 0.363 | 0.289 | 1.000 | 0.418 | 0.293 | 0.304 | 0.389 | 0.297 | 0.339 | 0.199 | 0.242 | 0.283 | 0.278 |
| **mistral_large_3_cleaned** | 0.118 | 0.157 | 0.349 | 0.325 | 0.339 | 0.367 | 0.284 | 0.449 | 0.362 | 0.330 | 0.466 | 0.332 | 0.418 | 1.000 | 0.366 | 0.342 | 0.495 | 0.350 | 0.328 | 0.223 | 0.278 | 0.356 | 0.358 |
| **nemotron_3_super_cleaned** | 0.111 | 0.145 | 0.336 | 0.273 | 0.284 | 0.337 | 0.282 | 0.395 | 0.319 | 0.314 | 0.393 | 0.298 | 0.293 | 0.366 | 1.000 | 0.300 | 0.437 | 0.301 | 0.278 | 0.245 | 0.272 | 0.316 | 0.316 |
| **qwen3.5_397b-cloud** | 0.093 | 0.130 | 0.330 | 0.240 | 0.250 | 0.272 | 0.244 | 0.336 | 0.266 | 0.298 | 0.341 | 0.254 | 0.304 | 0.342 | 0.300 | 1.000 | 0.395 | 0.522 | 0.435 | 0.179 | 0.233 | 0.257 | 0.268 |
| **qwen3.5_397b-cloud_cleaned** | 0.126 | 0.165 | 0.397 | 0.325 | 0.349 | 0.409 | 0.331 | 0.492 | 0.384 | 0.375 | 0.515 | 0.366 | 0.389 | 0.495 | 0.437 | 0.395 | 1.000 | 0.413 | 0.373 | 0.253 | 0.321 | 0.376 | 0.386 |
| **qwen3.5_397b-cloud_fixed** | 0.108 | 0.134 | 0.314 | 0.232 | 0.252 | 0.285 | 0.236 | 0.344 | 0.271 | 0.290 | 0.361 | 0.263 | 0.297 | 0.350 | 0.301 | 0.522 | 0.413 | 1.000 | 0.444 | 0.184 | 0.237 | 0.262 | 0.278 |
| **qwen3.5_cloud** | 0.100 | 0.127 | 0.345 | 0.226 | 0.242 | 0.264 | 0.232 | 0.326 | 0.264 | 0.319 | 0.344 | 0.258 | 0.339 | 0.328 | 0.278 | 0.435 | 0.373 | 0.444 | 1.000 | 0.177 | 0.229 | 0.252 | 0.275 |
| **qwen35_9b_reconciled** | 0.097 | 0.134 | 0.212 | 0.248 | 0.281 | 0.269 | 0.288 | 0.242 | 0.304 | 0.214 | 0.239 | 0.291 | 0.199 | 0.223 | 0.245 | 0.179 | 0.253 | 0.184 | 0.177 | 1.000 | 0.293 | 0.297 | 0.291 |
| **qwen36_35b_reconciled** | 0.117 | 0.172 | 0.265 | 0.316 | 0.385 | 0.359 | 0.377 | 0.319 | 0.412 | 0.254 | 0.312 | 0.381 | 0.242 | 0.278 | 0.272 | 0.233 | 0.321 | 0.237 | 0.229 | 0.293 | 1.000 | 0.413 | 0.410 |
| **reconciled_glm** | 0.154 | 0.210 | 0.312 | 0.419 | 0.503 | 0.562 | 0.430 | 0.446 | 0.668 | 0.301 | 0.387 | 0.499 | 0.283 | 0.356 | 0.316 | 0.257 | 0.376 | 0.262 | 0.252 | 0.297 | 0.413 | 1.000 | 0.556 |
| **sonnet46_reconciled** | 0.143 | 0.210 | 0.302 | 0.411 | 0.502 | 0.492 | 0.474 | 0.439 | 0.565 | 0.286 | 0.399 | 0.518 | 0.278 | 0.358 | 0.316 | 0.268 | 0.386 | 0.278 | 0.275 | 0.291 | 0.410 | 0.556 | 1.000 |

---

## Pair Disagreements

Rows present in one file but not the other:

| Pair | Only in A | Only in B |
|------|----------:|----------:|
| claude-opus-5.6 vs claude-sonnet-5.6 | 285 | 2815 |
| claude-opus-5.6 vs deepseek-v4-pro | 814 | 1748 |
| claude-opus-5.6 vs deepseek-v4-pro_cloud_1895 | 768 | 1664 |
| claude-opus-5.6 vs deepseekv4pro_reconciled | 672 | 1863 |
| claude-opus-5.6 vs gemini_glm | 772 | 1580 |
| claude-opus-5.6 vs gemma4_26b_reconciled | 756 | 1950 |
| claude-opus-5.6 vs glm52_cleaned | 770 | 1510 |
| claude-opus-5.6 vs glm52_reconciled | 735 | 1555 |
| claude-opus-5.6 vs kimi-k2.6 | 829 | 1991 |
| claude-opus-5.6 vs minimax3_cleaned | 774 | 1471 |
| claude-opus-5.6 vs minimaxm3_reconciled | 714 | 1567 |
| claude-opus-5.6 vs mistral-large-3-675b-cloud | 818 | 2070 |
| claude-opus-5.6 vs mistral_large_3_cleaned | 799 | 1789 |
| claude-opus-5.6 vs nemotron_3_super_cleaned | 853 | 1472 |
| claude-opus-5.6 vs qwen3.5_397b-cloud | 858 | 1920 |
| claude-opus-5.6 vs qwen3.5_397b-cloud_cleaned | 798 | 1601 |
| claude-opus-5.6 vs qwen3.5_397b-cloud_fixed | 820 | 1868 |
| claude-opus-5.6 vs qwen3.5_cloud | 842 | 1871 |
| claude-opus-5.6 vs qwen35_9b_reconciled | 830 | 2078 |
| claude-opus-5.6 vs qwen36_35b_reconciled | 791 | 1868 |
| claude-opus-5.6 vs reconciled_glm | 733 | 1519 |
| claude-opus-5.6 vs sonnet46_reconciled | 750 | 1616 |
| claude-sonnet-5.6 vs deepseek-v4-pro | 2873 | 1277 |
| claude-sonnet-5.6 vs deepseek-v4-pro_cloud_1895 | 2726 | 1092 |
| claude-sonnet-5.6 vs deepseekv4pro_reconciled | 2576 | 1237 |
| claude-sonnet-5.6 vs gemini_glm | 2671 | 949 |
| claude-sonnet-5.6 vs gemma4_26b_reconciled | 2720 | 1384 |
| claude-sonnet-5.6 vs glm52_cleaned | 2790 | 1000 |
| claude-sonnet-5.6 vs glm52_reconciled | 2653 | 943 |
| claude-sonnet-5.6 vs kimi-k2.6 | 2900 | 1532 |
| claude-sonnet-5.6 vs minimax3_cleaned | 2808 | 975 |
| claude-sonnet-5.6 vs minimaxm3_reconciled | 2680 | 1003 |
| claude-sonnet-5.6 vs mistral-large-3-675b-cloud | 2885 | 1607 |
| claude-sonnet-5.6 vs mistral_large_3_cleaned | 2885 | 1345 |
| claude-sonnet-5.6 vs nemotron_3_super_cleaned | 2984 | 1073 |
| claude-sonnet-5.6 vs qwen3.5_397b-cloud | 2998 | 1530 |
| claude-sonnet-5.6 vs qwen3.5_397b-cloud_cleaned | 2879 | 1152 |
| claude-sonnet-5.6 vs qwen3.5_397b-cloud_fixed | 2981 | 1499 |
| claude-sonnet-5.6 vs qwen3.5_cloud | 3015 | 1514 |
| claude-sonnet-5.6 vs qwen35_9b_reconciled | 2956 | 1674 |
| claude-sonnet-5.6 vs qwen36_35b_reconciled | 2809 | 1356 |
| claude-sonnet-5.6 vs reconciled_glm | 2700 | 956 |
| claude-sonnet-5.6 vs sonnet46_reconciled | 2686 | 1022 |
| deepseek-v4-pro vs deepseek-v4-pro_cloud_1895 | 1156 | 1118 |
| deepseek-v4-pro vs deepseekv4pro_reconciled | 1067 | 1324 |
| deepseek-v4-pro vs gemini_glm | 1102 | 976 |
| deepseek-v4-pro vs gemma4_26b_reconciled | 1133 | 1393 |
| deepseek-v4-pro vs glm52_cleaned | 970 | 776 |
| deepseek-v4-pro vs glm52_reconciled | 1121 | 1007 |
| deepseek-v4-pro vs kimi-k2.6 | 879 | 1107 |
| deepseek-v4-pro vs minimax3_cleaned | 969 | 732 |
| deepseek-v4-pro vs minimaxm3_reconciled | 1147 | 1066 |
| deepseek-v4-pro vs mistral-large-3-675b-cloud | 894 | 1212 |
| deepseek-v4-pro vs mistral_large_3_cleaned | 988 | 1044 |
| deepseek-v4-pro vs nemotron_3_super_cleaned | 1113 | 798 |
| deepseek-v4-pro vs qwen3.5_397b-cloud | 1015 | 1143 |
| deepseek-v4-pro vs qwen3.5_397b-cloud_cleaned | 934 | 803 |
| deepseek-v4-pro vs qwen3.5_397b-cloud_fixed | 1057 | 1171 |
| deepseek-v4-pro vs qwen3.5_cloud | 987 | 1082 |
| deepseek-v4-pro vs qwen35_9b_reconciled | 1296 | 1610 |
| deepseek-v4-pro vs qwen36_35b_reconciled | 1178 | 1321 |
| deepseek-v4-pro vs reconciled_glm | 1126 | 978 |
| deepseek-v4-pro vs sonnet46_reconciled | 1129 | 1061 |
| deepseek-v4-pro_cloud_1895 vs deepseekv4pro_reconciled | 455 | 750 |
| deepseek-v4-pro_cloud_1895 vs gemini_glm | 920 | 832 |
| deepseek-v4-pro_cloud_1895 vs gemma4_26b_reconciled | 905 | 1203 |
| deepseek-v4-pro_cloud_1895 vs glm52_cleaned | 1027 | 871 |
| deepseek-v4-pro_cloud_1895 vs glm52_reconciled | 845 | 769 |
| deepseek-v4-pro_cloud_1895 vs kimi-k2.6 | 1151 | 1417 |
| deepseek-v4-pro_cloud_1895 vs minimax3_cleaned | 1033 | 834 |
| deepseek-v4-pro_cloud_1895 vs minimaxm3_reconciled | 897 | 854 |
| deepseek-v4-pro_cloud_1895 vs mistral-large-3-675b-cloud | 1107 | 1463 |
| deepseek-v4-pro_cloud_1895 vs mistral_large_3_cleaned | 1017 | 1111 |
| deepseek-v4-pro_cloud_1895 vs nemotron_3_super_cleaned | 1225 | 948 |
| deepseek-v4-pro_cloud_1895 vs qwen3.5_397b-cloud | 1218 | 1384 |
| deepseek-v4-pro_cloud_1895 vs qwen3.5_397b-cloud_cleaned | 1063 | 970 |
| deepseek-v4-pro_cloud_1895 vs qwen3.5_397b-cloud_fixed | 1242 | 1394 |
| deepseek-v4-pro_cloud_1895 vs qwen3.5_cloud | 1263 | 1396 |
| deepseek-v4-pro_cloud_1895 vs qwen35_9b_reconciled | 1160 | 1512 |
| deepseek-v4-pro_cloud_1895 vs qwen36_35b_reconciled | 1016 | 1197 |
| deepseek-v4-pro_cloud_1895 vs reconciled_glm | 868 | 758 |
| deepseek-v4-pro_cloud_1895 vs sonnet46_reconciled | 860 | 830 |
| deepseekv4pro_reconciled vs gemini_glm | 1056 | 673 |
| deepseekv4pro_reconciled vs gemma4_26b_reconciled | 964 | 967 |
| deepseekv4pro_reconciled vs glm52_cleaned | 1199 | 748 |
| deepseekv4pro_reconciled vs glm52_reconciled | 888 | 517 |
| deepseekv4pro_reconciled vs kimi-k2.6 | 1354 | 1325 |
| deepseekv4pro_reconciled vs minimax3_cleaned | 1222 | 728 |
| deepseekv4pro_reconciled vs minimaxm3_reconciled | 917 | 579 |
| deepseekv4pro_reconciled vs mistral-large-3-675b-cloud | 1320 | 1381 |
| deepseekv4pro_reconciled vs mistral_large_3_cleaned | 1203 | 1002 |
| deepseekv4pro_reconciled vs nemotron_3_super_cleaned | 1428 | 856 |
| deepseekv4pro_reconciled vs qwen3.5_397b-cloud | 1427 | 1298 |
| deepseekv4pro_reconciled vs qwen3.5_397b-cloud_cleaned | 1227 | 839 |
| deepseekv4pro_reconciled vs qwen3.5_397b-cloud_fixed | 1425 | 1282 |
| deepseekv4pro_reconciled vs qwen3.5_cloud | 1458 | 1296 |
| deepseekv4pro_reconciled vs qwen35_9b_reconciled | 1298 | 1355 |
| deepseekv4pro_reconciled vs qwen36_35b_reconciled | 1068 | 954 |
| deepseekv4pro_reconciled vs reconciled_glm | 907 | 502 |
| deepseekv4pro_reconciled vs sonnet46_reconciled | 882 | 557 |
| gemini_glm vs gemma4_26b_reconciled | 768 | 1154 |
| gemini_glm vs glm52_cleaned | 773 | 705 |
| gemini_glm vs glm52_reconciled | 570 | 582 |
| gemini_glm vs kimi-k2.6 | 966 | 1320 |
| gemini_glm vs minimax3_cleaned | 842 | 731 |
| gemini_glm vs minimaxm3_reconciled | 786 | 831 |
| gemini_glm vs mistral-large-3-675b-cloud | 966 | 1410 |
| gemini_glm vs mistral_large_3_cleaned | 856 | 1038 |
| gemini_glm vs nemotron_3_super_cleaned | 1015 | 826 |
| gemini_glm vs qwen3.5_397b-cloud | 1063 | 1317 |
| gemini_glm vs qwen3.5_397b-cloud_cleaned | 821 | 816 |
| gemini_glm vs qwen3.5_397b-cloud_fixed | 1034 | 1274 |
| gemini_glm vs qwen3.5_cloud | 1090 | 1311 |
| gemini_glm vs qwen35_9b_reconciled | 1031 | 1471 |
| gemini_glm vs qwen36_35b_reconciled | 850 | 1119 |
| gemini_glm vs reconciled_glm | 555 | 533 |
| gemini_glm vs sonnet46_reconciled | 645 | 703 |
| gemma4_26b_reconciled vs glm52_cleaned | 1267 | 813 |
| gemma4_26b_reconciled vs glm52_reconciled | 1027 | 653 |
| gemma4_26b_reconciled vs kimi-k2.6 | 1368 | 1336 |
| gemma4_26b_reconciled vs minimax3_cleaned | 1321 | 824 |
| gemma4_26b_reconciled vs minimaxm3_reconciled | 1057 | 716 |
| gemma4_26b_reconciled vs mistral-large-3-675b-cloud | 1396 | 1454 |
| gemma4_26b_reconciled vs mistral_large_3_cleaned | 1348 | 1144 |
| gemma4_26b_reconciled vs nemotron_3_super_cleaned | 1435 | 860 |
| gemma4_26b_reconciled vs qwen3.5_397b-cloud | 1446 | 1314 |
| gemma4_26b_reconciled vs qwen3.5_397b-cloud_cleaned | 1273 | 882 |
| gemma4_26b_reconciled vs qwen3.5_397b-cloud_fixed | 1472 | 1326 |
| gemma4_26b_reconciled vs qwen3.5_cloud | 1490 | 1325 |
| gemma4_26b_reconciled vs qwen35_9b_reconciled | 1280 | 1334 |
| gemma4_26b_reconciled vs qwen36_35b_reconciled | 1089 | 972 |
| gemma4_26b_reconciled vs reconciled_glm | 1054 | 646 |
| gemma4_26b_reconciled vs sonnet46_reconciled | 940 | 612 |
| glm52_cleaned vs glm52_reconciled | 691 | 771 |
| glm52_cleaned vs kimi-k2.6 | 736 | 1158 |
| glm52_cleaned vs minimax3_cleaned | 603 | 560 |
| glm52_cleaned vs minimaxm3_reconciled | 779 | 892 |
| glm52_cleaned vs mistral-large-3-675b-cloud | 776 | 1288 |
| glm52_cleaned vs mistral_large_3_cleaned | 639 | 889 |
| glm52_cleaned vs nemotron_3_super_cleaned | 852 | 731 |
| glm52_cleaned vs qwen3.5_397b-cloud | 855 | 1177 |
| glm52_cleaned vs qwen3.5_397b-cloud_cleaned | 621 | 684 |
| glm52_cleaned vs qwen3.5_397b-cloud_fixed | 841 | 1149 |
| glm52_cleaned vs qwen3.5_cloud | 886 | 1175 |
| glm52_cleaned vs qwen35_9b_reconciled | 1052 | 1560 |
| glm52_cleaned vs qwen36_35b_reconciled | 891 | 1228 |
| glm52_cleaned vs reconciled_glm | 708 | 754 |
| glm52_cleaned vs sonnet46_reconciled | 696 | 822 |
| glm52_reconciled vs kimi-k2.6 | 969 | 1311 |
| glm52_reconciled vs minimax3_cleaned | 883 | 760 |
| glm52_reconciled vs minimaxm3_reconciled | 622 | 655 |
| glm52_reconciled vs mistral-large-3-675b-cloud | 996 | 1428 |
| glm52_reconciled vs mistral_large_3_cleaned | 875 | 1045 |
| glm52_reconciled vs nemotron_3_super_cleaned | 1063 | 862 |
| glm52_reconciled vs qwen3.5_397b-cloud | 1089 | 1331 |
| glm52_reconciled vs qwen3.5_397b-cloud_cleaned | 878 | 861 |
| glm52_reconciled vs qwen3.5_397b-cloud_fixed | 1079 | 1307 |
| glm52_reconciled vs qwen3.5_cloud | 1100 | 1309 |
| glm52_reconciled vs qwen35_9b_reconciled | 949 | 1377 |
| glm52_reconciled vs qwen36_35b_reconciled | 742 | 999 |
| glm52_reconciled vs reconciled_glm | 404 | 370 |
| glm52_reconciled vs sonnet46_reconciled | 530 | 576 |
| kimi-k2.6 vs minimax3_cleaned | 1220 | 755 |
| kimi-k2.6 vs minimaxm3_reconciled | 1344 | 1035 |
| kimi-k2.6 vs mistral-large-3-675b-cloud | 1107 | 1197 |
| kimi-k2.6 vs mistral_large_3_cleaned | 1204 | 1032 |
| kimi-k2.6 vs nemotron_3_super_cleaned | 1334 | 791 |
| kimi-k2.6 vs qwen3.5_397b-cloud | 1270 | 1170 |
| kimi-k2.6 vs qwen3.5_397b-cloud_cleaned | 1146 | 787 |
| kimi-k2.6 vs qwen3.5_397b-cloud_fixed | 1295 | 1181 |
| kimi-k2.6 vs qwen3.5_cloud | 1224 | 1091 |
| kimi-k2.6 vs qwen35_9b_reconciled | 1477 | 1563 |
| kimi-k2.6 vs qwen36_35b_reconciled | 1389 | 1304 |
| kimi-k2.6 vs reconciled_glm | 1325 | 949 |
| kimi-k2.6 vs sonnet46_reconciled | 1347 | 1051 |
| minimax3_cleaned vs minimaxm3_reconciled | 703 | 859 |
| minimax3_cleaned vs mistral-large-3-675b-cloud | 713 | 1268 |
| minimax3_cleaned vs mistral_large_3_cleaned | 578 | 871 |
| minimax3_cleaned vs nemotron_3_super_cleaned | 824 | 746 |
| minimax3_cleaned vs qwen3.5_397b-cloud | 812 | 1177 |
| minimax3_cleaned vs qwen3.5_397b-cloud_cleaned | 554 | 660 |
| minimax3_cleaned vs qwen3.5_397b-cloud_fixed | 772 | 1123 |
| minimax3_cleaned vs qwen3.5_cloud | 814 | 1146 |
| minimax3_cleaned vs qwen35_9b_reconciled | 1025 | 1576 |
| minimax3_cleaned vs qwen36_35b_reconciled | 874 | 1254 |
| minimax3_cleaned vs reconciled_glm | 789 | 878 |
| minimax3_cleaned vs sonnet46_reconciled | 743 | 912 |
| minimaxm3_reconciled vs mistral-large-3-675b-cloud | 1013 | 1412 |
| minimaxm3_reconciled vs mistral_large_3_cleaned | 968 | 1105 |
| minimaxm3_reconciled vs nemotron_3_super_cleaned | 1133 | 899 |
| minimaxm3_reconciled vs qwen3.5_397b-cloud | 1147 | 1356 |
| minimaxm3_reconciled vs qwen3.5_397b-cloud_cleaned | 940 | 890 |
| minimaxm3_reconciled vs qwen3.5_397b-cloud_fixed | 1124 | 1319 |
| minimaxm3_reconciled vs qwen3.5_cloud | 1141 | 1317 |
| minimaxm3_reconciled vs qwen35_9b_reconciled | 1009 | 1404 |
| minimaxm3_reconciled vs qwen36_35b_reconciled | 834 | 1058 |
| minimaxm3_reconciled vs reconciled_glm | 690 | 623 |
| minimaxm3_reconciled vs sonnet46_reconciled | 630 | 643 |
| mistral-large-3-675b-cloud vs mistral_large_3_cleaned | 1060 | 798 |
| mistral-large-3-675b-cloud vs nemotron_3_super_cleaned | 1453 | 820 |
| mistral-large-3-675b-cloud vs qwen3.5_397b-cloud | 1324 | 1134 |
| mistral-large-3-675b-cloud vs qwen3.5_397b-cloud_cleaned | 1180 | 731 |
| mistral-large-3-675b-cloud vs qwen3.5_397b-cloud_fixed | 1346 | 1142 |
| mistral-large-3-675b-cloud vs qwen3.5_cloud | 1239 | 1016 |
| mistral-large-3-675b-cloud vs qwen35_9b_reconciled | 1602 | 1598 |
| mistral-large-3-675b-cloud vs qwen36_35b_reconciled | 1495 | 1320 |
| mistral-large-3-675b-cloud vs reconciled_glm | 1441 | 975 |
| mistral-large-3-675b-cloud vs sonnet46_reconciled | 1437 | 1051 |
| mistral_large_3_cleaned vs nemotron_3_super_cleaned | 1090 | 719 |
| mistral_large_3_cleaned vs qwen3.5_397b-cloud | 1029 | 1101 |
| mistral_large_3_cleaned vs qwen3.5_397b-cloud_cleaned | 783 | 596 |
| mistral_large_3_cleaned vs qwen3.5_397b-cloud_fixed | 1013 | 1071 |
| mistral_large_3_cleaned vs qwen3.5_cloud | 1070 | 1109 |
| mistral_large_3_cleaned vs qwen35_9b_reconciled | 1310 | 1568 |
| mistral_large_3_cleaned vs qwen36_35b_reconciled | 1188 | 1275 |
| mistral_large_3_cleaned vs reconciled_glm | 1067 | 863 |
| mistral_large_3_cleaned vs sonnet46_reconciled | 1042 | 918 |
| nemotron_3_super_cleaned vs qwen3.5_397b-cloud | 846 | 1289 |
| nemotron_3_super_cleaned vs qwen3.5_397b-cloud_cleaned | 635 | 819 |
| nemotron_3_super_cleaned vs qwen3.5_397b-cloud_fixed | 848 | 1277 |
| nemotron_3_super_cleaned vs qwen3.5_cloud | 906 | 1316 |
| nemotron_3_super_cleaned vs qwen35_9b_reconciled | 945 | 1574 |
| nemotron_3_super_cleaned vs qwen36_35b_reconciled | 910 | 1368 |
| nemotron_3_super_cleaned vs reconciled_glm | 876 | 1043 |
| nemotron_3_super_cleaned vs sonnet46_reconciled | 858 | 1105 |
| qwen3.5_397b-cloud vs qwen3.5_397b-cloud_cleaned | 1029 | 770 |
| qwen3.5_397b-cloud vs qwen3.5_397b-cloud_fixed | 698 | 684 |
| qwen3.5_397b-cloud vs qwen3.5_cloud | 878 | 845 |
| qwen3.5_397b-cloud vs qwen35_9b_reconciled | 1509 | 1695 |
| qwen3.5_397b-cloud vs qwen36_35b_reconciled | 1369 | 1384 |
| qwen3.5_397b-cloud vs reconciled_glm | 1361 | 1085 |
| qwen3.5_397b-cloud vs sonnet46_reconciled | 1315 | 1119 |
| qwen3.5_397b-cloud_cleaned vs qwen3.5_397b-cloud_fixed | 737 | 982 |
| qwen3.5_397b-cloud_cleaned vs qwen3.5_cloud | 828 | 1054 |
| qwen3.5_397b-cloud_cleaned vs qwen35_9b_reconciled | 1070 | 1515 |
| qwen3.5_397b-cloud_cleaned vs qwen36_35b_reconciled | 935 | 1209 |
| qwen3.5_397b-cloud_cleaned vs reconciled_glm | 888 | 871 |
| qwen3.5_397b-cloud_cleaned vs sonnet46_reconciled | 845 | 908 |
| qwen3.5_397b-cloud_fixed vs qwen3.5_cloud | 849 | 830 |
| qwen3.5_397b-cloud_fixed vs qwen35_9b_reconciled | 1479 | 1679 |
| qwen3.5_397b-cloud_fixed vs qwen36_35b_reconciled | 1347 | 1376 |
| qwen3.5_397b-cloud_fixed vs reconciled_glm | 1337 | 1075 |
| qwen3.5_397b-cloud_fixed vs sonnet46_reconciled | 1278 | 1096 |
| qwen3.5_cloud vs qwen35_9b_reconciled | 1486 | 1705 |
| qwen3.5_cloud vs qwen36_35b_reconciled | 1354 | 1402 |
| qwen3.5_cloud vs reconciled_glm | 1347 | 1104 |
| qwen3.5_cloud vs sonnet46_reconciled | 1272 | 1109 |
| qwen35_9b_reconciled vs qwen36_35b_reconciled | 1348 | 1177 |
| qwen35_9b_reconciled vs reconciled_glm | 1402 | 940 |
| qwen35_9b_reconciled vs sonnet46_reconciled | 1401 | 1019 |
| qwen36_35b_reconciled vs reconciled_glm | 1007 | 716 |
| qwen36_35b_reconciled vs sonnet46_reconciled | 991 | 780 |
| reconciled_glm vs sonnet46_reconciled | 522 | 602 |

---

## Agreement Distribution

How many of the 23 files agree on each unique (matchup, page, date, content_type) key:

| Files agreeing | Count of keys |
|---------------:|--------------:|
| 1 / 23 | 7680 |
| 2 / 23 | 1934 |
| 3 / 23 | 941 |
| 4 / 23 | 419 |
| 5 / 23 | 311 |
| 6 / 23 | 243 |
| 7 / 23 | 243 |
| 8 / 23 | 180 |
| 9 / 23 | 123 |
| 10 / 23 | 163 |
| 11 / 23 | 146 |
| 12 / 23 | 73 |
| 13 / 23 | 74 |
| 14 / 23 | 60 |
| 15 / 23 | 55 |
| 16 / 23 | 55 |
| 17 / 23 | 72 |
| 18 / 23 | 93 |
| 19 / 23 | 119 |
| 20 / 23 | 138 |
| 21 / 23 | 180 |
| 22 / 23 | 195 |
| 23 / 23 | 87 |
