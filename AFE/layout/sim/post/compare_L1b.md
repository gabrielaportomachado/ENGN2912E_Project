# compare.py L1b: AFE/layout/sim/post against AFE/layout/baseline

| check | corner | value | baseline | post-layout | change | limit | result |
|---|---|---|---|---|---|---|---|
| adc_codes | ff-40 | code_offset_lsb | -36.1 | -16.3 | +19.8 | |change| <= 15 | FAIL |
| adc_codes | ff-40 | inl_lo_lsb | 0.27801 | 0.39424 | +0.1162 | <= 1.2 | PASS |
| adc_codes | ff-40 | inl_code_lo_lsb | 0.6218 | 0.14158 | -0.4802 | <= 1.5 | PASS |
| adc_codes | ff-40 | top_2v15_lsb | 2.9759 | 2.8895 | -0.08642 | change <= +1.5 | PASS |
| adc_codes | ff-40 | top_2v10_lsb | 2.0037 | 1.8555 | -0.1482 |  |  |
| adc_codes | ff-40 | alpha | 0.98048 | 0.97255 | -0.00793 | |change| <= 0.02 | PASS |
| adc_codes | ff-40 | gain_err_pct | -0.018341 | -0.028279 | -0.009938 | -0.5 .. 0.5 | PASS |
| adc_codes | ff-40 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ff-40 | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ff-40 | first_conv_dlsb | 0.24041 | 0.29944 | +0.05903 |  |  |
| adc_codes | ff85 | code_offset_lsb | -40.1 | -17.9 | +22.2 | |change| <= 15 | FAIL |
| adc_codes | ff85 | inl_lo_lsb | 1.5656 | 1.0154 | -0.5502 | <= 3.1 | PASS |
| adc_codes | ff85 | inl_code_lo_lsb | 1.0697 | 0.34103 | -0.7287 | <= 3 | PASS |
| adc_codes | ff85 | top_2v15_lsb | 4.427 | 3.7946 | -0.6324 | change <= +1.5 | PASS |
| adc_codes | ff85 | top_2v10_lsb | 3.5135 | 3.4385 | -0.07507 |  |  |
| adc_codes | ff85 | alpha | 0.9801 | 0.97297 | -0.007127 | |change| <= 0.02 | PASS |
| adc_codes | ff85 | gain_err_pct | -0.10831 | -0.080163 | +0.02814 | -0.5 .. 0.5 | PASS |
| adc_codes | ff85 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ff85 | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ff85 | first_conv_dlsb | 0.023873 | 0.036318 | +0.01245 |  |  |
| adc_codes | ss-40 | code_offset_lsb | -22 | -11 | +11 | |change| <= 15 | PASS |
| adc_codes | ss-40 | inl_lo_lsb | 0.15968 | 0.50909 | +0.3494 | <= 1 | PASS |
| adc_codes | ss-40 | inl_code_lo_lsb | 0.31894 | 0.31894 | +0 | <= 1.5 | PASS |
| adc_codes | ss-40 | top_2v15_lsb | 0.13177 | -0.12931 | -0.2611 | change <= +1.5 | PASS |
| adc_codes | ss-40 | top_2v10_lsb | 0.011686 | -0.23062 | -0.2423 |  |  |
| adc_codes | ss-40 | alpha | 0.98191 | 0.97561 | -0.006305 | |change| <= 0.02 | PASS |
| adc_codes | ss-40 | gain_err_pct | -0.0021655 | -0.056082 | -0.05392 | -0.5 .. 0.5 | PASS |
| adc_codes | ss-40 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ss-40 | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ss-40 | first_conv_dlsb | 0.31163 | 0.34083 | +0.0292 |  |  |
| adc_codes | ss125 | code_offset_lsb | -26.4 | -13.1 | +13.3 | |change| <= 15 | PASS |
| adc_codes | ss125 | inl_lo_lsb | 0.13219 | 0.62708 | +0.4949 | <= 1.2 | PASS |
| adc_codes | ss125 | inl_code_lo_lsb | 0.25051 | 0.41894 | +0.1684 | <= 1.5 | PASS |
| adc_codes | ss125 | top_2v15_lsb | 1.5782 | 1.6385 | +0.06029 | change <= +1.5 | PASS |
| adc_codes | ss125 | top_2v10_lsb | 0.87123 | 0.37273 | -0.4985 |  |  |
| adc_codes | ss125 | alpha | 0.98166 | 0.97603 | -0.005624 | |change| <= 0.02 | PASS |
| adc_codes | ss125 | gain_err_pct | -0.0082461 | -0.031132 | -0.02289 | -0.5 .. 0.5 | PASS |
| adc_codes | ss125 | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ss125 | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | ss125 | first_conv_dlsb | 0.062637 | 0.12447 | +0.06184 |  |  |
| adc_codes | typ | code_offset_lsb | -30.2 | -14.2 | +16 | |change| <= 15 | FAIL |
| adc_codes | typ | inl_lo_lsb | 0.11853 | 0.28279 | +0.1643 | <= 1 | PASS |
| adc_codes | typ | inl_code_lo_lsb | 0.51894 | 0 | -0.5189 | <= 1.5 | PASS |
| adc_codes | typ | top_2v15_lsb | 2.063 | 1.9868 | -0.07617 | change <= +1.5 | PASS |
| adc_codes | typ | top_2v10_lsb | 1.1851 | 1.1027 | -0.08243 |  |  |
| adc_codes | typ | alpha | 0.98121 | 0.97455 | -0.006661 | |change| <= 0.02 | PASS |
| adc_codes | typ | gain_err_pct | -0.0079357 | -0.0094192 | -0.001484 | -0.5 .. 0.5 | PASS |
| adc_codes | typ | unresolved | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | typ | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_codes | typ | first_conv_dlsb | 0.35929 | 0.41402 | +0.05474 |  |  |
| adc_steps | ff85 | step_1536_lsb | -1.0796 | -0.26152 | +0.818 | |x| <= 2 | PASS |
| adc_steps | ff85 | step_2048_lsb | 1.5454 | -0.33845 | -1.884 | |x| <= 2.5 | PASS |
| adc_steps | ff85 | step_2112_lsb | 0.17043 | -0.33845 | -0.5089 | |x| <= 0.5 | PASS |
| adc_steps | ss-40 | step_1536_lsb | -1.0796 | -0.32072 | +0.7589 | |x| <= 2 | PASS |
| adc_steps | ss-40 | step_2048_lsb | 0.42043 | -0.15405 | -0.5745 | |x| <= 2 | PASS |
| adc_steps | ss-40 | step_2112_lsb | 0.17043 | -0.32072 | -0.4911 | |x| <= 0.5 | PASS |
| adc_steps | typ | step_1536_lsb | -1.0796 | -0.11632 | +0.9632 | |x| <= 2 | PASS |
| adc_steps | typ | step_2048_lsb | 1.2954 | -0.11632 | -1.412 | |x| <= 2 | PASS |
| adc_steps | typ | step_2112_lsb | 0.045432 | -0.31632 | -0.3618 | |x| <= 0.5 | PASS |
| adc_timing | ff-40 | settle_worst_lsb | 0.098028 | 0.15465 | +0.05662 | <= 0.5 | PASS |
| adc_timing | ff-40 | late | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | ff-40 | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | ff-40 | td_max_ns | 0.94645 | 1.4184 | +0.4719 |  |  |
| adc_timing | ff-40 | settle_trial1_lsb | 0.0058649 | 0.00021971 | -0.005645 |  |  |
| adc_timing | ff-40 | settle_trial2_lsb | 0.098028 | 0.15465 | +0.05662 |  |  |
| adc_timing | ff-40 | settle_top_lsb | 1.4548 | 1.2288 | -0.2261 | change <= +0.5 | PASS |
| adc_timing | ss-40x | settle_worst_lsb | 0.64952 | 0.12845 | -0.5211 | <= 1 | PASS |
| adc_timing | ss-40x | late | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | ss-40x | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | ss-40x | td_max_ns | 1.5485 | 2.2113 | +0.6628 |  |  |
| adc_timing | ss-40x | settle_trial1_lsb | 0.64952 | 0.00022972 | -0.6493 |  |  |
| adc_timing | ss-40x | settle_trial2_lsb | 0.42611 | 0.12845 | -0.2977 |  |  |
| adc_timing | ss-40x | settle_top_lsb | 0.74646 | 0.048748 | -0.6977 | change <= +0.5 | PASS |
| adc_timing | ss125 | settle_worst_lsb | 0.11297 | 0.12884 | +0.01586 | <= 0.5 | PASS |
| adc_timing | ss125 | late | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | ss125 | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | ss125 | td_max_ns | 2.643 | 3.7746 | +1.132 |  |  |
| adc_timing | ss125 | settle_trial1_lsb | 0.0013209 | 0.00051132 | -0.0008095 |  |  |
| adc_timing | ss125 | settle_trial2_lsb | 0.11297 | 0.12884 | +0.01586 |  |  |
| adc_timing | ss125 | settle_top_lsb | 0.279 | 0.21383 | -0.06517 | change <= +0.5 | PASS |
| adc_timing | typ | settle_worst_lsb | 0.073943 | 0.1277 | +0.05375 | <= 0.5 | PASS |
| adc_timing | typ | late | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | typ | failed | 0 | 0 | +0 | <= 0 | PASS |
| adc_timing | typ | td_max_ns | 1.5331 | 2.1494 | +0.6164 |  |  |
| adc_timing | typ | settle_trial1_lsb | 0.0012661 | 0.00028691 | -0.0009791 |  |  |
| adc_timing | typ | settle_trial2_lsb | 0.073943 | 0.1277 | +0.05375 |  |  |
| adc_timing | typ | settle_top_lsb | 0.65249 | 0.57429 | -0.0782 | change <= +0.5 | PASS |
| adc_overlap | ff-40 | dt_max_lsb | 0.0041409 | 0.004439 | +0.0002981 | <= 0.2 | PASS |
| adc_overlap | ff-40 | dcode_max | 0 | 0 | +0 | <= 1 | PASS |
| adc_overlap | typ | dt_max_lsb | 0.0036841 | 0.0022571 | -0.001427 | <= 0.2 | PASS |
| adc_overlap | typ | dcode_max | 0 | 0 | +0 | <= 1 | PASS |

RESULT compare L1b: FAIL  (66 PASS, 0 WARN, 3 FAIL, 0 missing)
