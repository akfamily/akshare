---
tocdepth: 2
---

# 更新日志

本页记录 1.21.x 的更新，按版本号倒序排列，每个版本有固定锚点，如 `changelog.html#v1-21-1`。更早的版本见{doc}`历史更新日志 <changelog_archive>`，锚点名不变，如 `changelog_archive.html#v1-20-98`。接口改名记录见文末的{ref}`接口更名一览表 <changelog-rename>`。

## 1.21.x

(v1-21-9)=
### 1.21.9 fix: fix stock_zh_a_hist_sina fund price precision

1. 修复 `stock_zh_a_hist_sina` 不复权、前复权、后复权共用的价格处理把基金报价截成两位小数的问题：基金（ETF、LOF、REITs 等）保留三位小数，A 股仍保留两位；原先放在东财接口下的基金复权说明移到本接口文档（#7564，感谢 @WongTsunhei）
2. 深市基金代码范围补充 `sz18`（REITs、封闭式基金），与沪市 `sh5`、深市 `sz15`/`sz16`/`sz17` 一致按三位小数处理

(v1-21-8)=
### 1.21.8 fix: fix futures_roll_yield_bar silent error and positional columns

1. 修复 `futures_roll_yield_bar` 在 `type_method="date"` 时单日抓取失败被静默跳过的问题：现在用 `warnings.warn` 提示失败的日期并保留其他日期的数据，大商所拒绝访问时直接抛出错误
2. 修复 `stock_qsjy_em` 的“当月营业收入-同比增长”和“当月营业收入-环比增长”两列对调的问题：上游 `OI_YOY` 为同比、`OI_QOQ` 为环比，改为按字段名映射
3. 69 个模块中上游带字段名的 DataFrame 由按位置设置列名改为按字段名 `rename` 加显式选列，上游新增字段时不再错位或报长度不匹配；按位置设置列名的基线由 436 处降至 314 处

(v1-21-7)=
### 1.21.7 fix: fix stock, index and research interfaces

1. 修复 `stock_financial_report_sina` 的更新日期随本机时区变化的问题：时间戳原先按本机时区解析，在 UTC 等时区的服务器上部分报表会早一天；现在统一按北京时间转换（#7557，感谢 @WongTsunhei）
2. 修复 `research_yz_rv` 的 Yang-Zhang 波动率权重：原先用整段行情的日均样本数，后续行情会改变前几天的结果；现在按时间排序、按当天有效样本数逐日计算权重，开高低收或前收盘价无效的 K 线不参与计算，当日只有一个有效样本时返回 NaN（#7558，感谢 @WongTsunhei）
3. 修复 `stock_zh_kcb_spot_sina` 流通市值与总市值写反的问题：新浪返回的 `nmc` 为流通市值、`mktcap` 为总市值，改为按字段名取值，列名和顺序不变（#7559，感谢 @WongTsunhei）
4. 修复 `stock_zh_ab_comparison_em` 的 A 股与 B 股最新价、涨跌幅对调，以及沪市 B 股三位小数报价被放大十倍的问题：东财 `f2`、`f3` 对应 A 股，`f196`、`f197` 对应 B 股，改用 `fltt=2` 直接取小数，列名和顺序不变（#7560，感谢 @WongTsunhei）
5. 修复 `stock_zh_ah_spot_tx` 与 `stock_zh_ah_name_tx` 分页重复的问题：腾讯的 `reqPage` 从 1 开始，原先取第 0 页到最后一页会与末页重叠，现在两接口共用分页逻辑并校验总数与代码是否重复，数量不符时抛出 `DataParsingError`（#7561，感谢 @WongTsunhei）
6. 修复 `index_kq_fashion` 的五个子项指标代码：时尚平台拓展数、新产品销售额占比、企业合作占比、品牌传播费用原先都用了电商运行数的代码 `0201`，外商驻点数量变化与企业参展次数同用 `0302`，现按发布方的指标目录分别改为 `0202` 至 `0205` 和 `0303`（#7562，感谢 @WongTsunhei）
7. 修复 `stock_restricted_release_summary_em` 创业板筛选用了深市 A 股代码的问题：创业板改为 `399006`；同一接口改为按返回页数取完所有分页，页缺失或条数与上游不符时抛出 `DataParsingError`，并补充说明指数列沿用“沪深300指数”列名、实际为所选市场指数（#7563，感谢 @WongTsunhei）

(v1-21-6)=
### 1.21.6 fix: fix fund_private_fund_info_amac page range

1. 修复 `fund_private_fund_info_amac` 默认只取到第 2000 页的问题：基金业协会私募基金公示已超过 2500 页（实测 2529 页、252882 条），原先 `end_page` 默认 `"2000"` 会漏掉后面的记录，`start_page` 大于 2000 时也取不到末页；现在 `end_page` 默认 `None`，按接口返回的总页数取到最后一页，显式指定起止页码时仍包含首尾两页，结束页码超出末页只返回已有数据，空结果保留列名（#7556，感谢 @WongTsunhei）

(v1-21-5)=
### 1.21.5 docs: add llms-full.txt and domestic MCP client configs

1. 新增 `llms-full.txt`（发布在 https://akshare.akfamily.xyz/llms-full.txt），列出全部接口的描述、参数、输出列、调用示例、限流标记与同类接口，供 AI 助手在不运行 Python 时直接查参数；由 `scripts/build_registry.py` 从接口注册表生成，写入模式与 `--check` 校验一并覆盖，`llms.txt` 同步加上入口说明
2. `docs/mcp.md` 补充 Cherry Studio、Trae、通义灵码、CodeBuddy 四个国内 AI 客户端的 MCP 接入配置（含阿里云 PyPI 镜像），`llms.txt` 的 MCP 一节同步列出这些客户端

(v1-21-4)=
### 1.21.4 fix: fix futures_fee_9qihuo and SGE benchmark dates

1. 修复 futures_fee_9qihuo 的“手续费标准-开仓-万分之”“手续费标准-平昨-万分之”“手续费标准-平今-万分之”三列全部为空的问题：九期网把按成交额收取的手续费写法由“0.5/万分之 (4元)”改为“0.5‱ (7.4元)”，现同时识别两种写法，0.5‱ 返回 0.00005；按手金额列改为从括号中取出元数（如 7.4），只按手收取的合约仍为 20 这样的元数（#7555）
2. 修复 spot_golden_benchmark_sge、spot_silver_benchmark_sge 交易日期早一天的问题：上金所以北京时间零点的毫秒时间戳表示交易日，原代码按 UTC 取日期，周一的价格会落在周日；改为转换到北京时间后再取日期，接口文档的数据示例同步更新（#7553，感谢 @iskhakovzak）

(v1-21-3)=
### 1.21.3 fix: fix macro_china_consumer_confidence and news timezone

1. 修复 macro_china_consumer_confidence 消费者预期指数误取消费者满意指数导致整列预期指数被覆盖的问题（#7552，感谢 @WongTsunhei）
2. 修复 stock_news_global_futu、stock_news_global_ths 发布时间按运行机器本地时区解析导致跨时区显示不一致的问题，统一按北京时间（UTC+8）显示；接口文档补充时区说明（#7551，感谢 @WongTsunhei）
3. 补充期货交易时间表中的聚乙烯、聚氯乙烯、聚丙烯月均价期货和葵花籽油期货，并说明周五夜盘与节前夜盘安排（#7550，感谢 @yangodds）

(v1-21-2)=
### 1.21.2 fix: fix stock_individual_spot_xq timezone

1. 修复 stock_individual_spot_xq 的“时间”和“发行日期”按运行机器本地时区格式化导致跨时区结果不一致、发行日期可能相差一天的问题，改为固定按北京时间（UTC+8）显示；接口文档补充时区说明（#7549，感谢 @yuanshane76-lang）

(v1-21-1)=
### 1.21.1 feat: add futures_rule_change_cec interface

1. 新增 futures_rule_change_cec 接口，来自 CEC 中国期货交易所公告，逐合约返回保证金、涨跌停板、手续费、日内开仓限额的变更前后数值，覆盖上期所、上期能源、大商所、郑商所、广期所、中金所，数据自 2026-10-12 起（#7548，感谢 @yangodds）
2. 加固 futures_rule_change_cec 字段解析：上游 CSV 缺少必要字段时抛出 DataParsingError，未映射的参数或单位通过 warnings.warn 提示并保留原始值；补充 CEC 数据来源、CC BY 4.0 许可和每周更新说明

(changelog-rename)=
## 接口更名一览表

| AKShare 版本 | 旧接口名称                                  | 新接口名称                                  | 修改日期 |
| ------------ | ------------------------------------------- | ------------------------------------------- | -------- |
| 1.20.64      | stock_hk_daily_sina                         | stock_hk_hist_sina                          | 20261115 |
| 1.20.64      | stock_us_daily_sina                         | stock_us_hist_sina                          | 20261115 |
| 1.20.64      | stock_zh_a_daily_sina                       | stock_zh_a_hist_sina                        | 20261115 |
| 1.20.64      | stock_zh_a_cdr_daily_sina                   | stock_zh_a_cdr_hist_sina                    | 20261115 |
| 1.20.64      | stock_zh_b_daily_sina                       | stock_zh_b_hist_sina                        | 20261115 |
| 1.20.64      | stock_zh_kcb_daily_sina                     | stock_zh_kcb_hist_sina                      | 20261115 |
| 1.20.48      | bank_fjcf_table_detail                      | alternative_bank_penalty_nfra               | 20261114 |
| 1.20.48      | currency_convert                            | fx_convert_currencyscoop                    | 20261114 |
| 1.20.48      | currency_currencies                         | fx_currencies_currencyscoop                 | 20261114 |
| 1.20.48      | currency_history                            | fx_hist_currencyscoop                       | 20261114 |
| 1.20.48      | currency_latest                             | fx_latest_currencyscoop                     | 20261114 |
| 1.20.48      | currency_time_series                        | fx_time_series_currencyscoop                | 20261114 |
| 1.20.48      | high_freq_sp500                             | index_us_sp500_min                          | 20261114 |
| 1.20.48      | index_ai_cx                                 | macro_china_ai_cx                           | 20261114 |
| 1.20.48      | index_awpr_cx                               | macro_china_awpr_cx                         | 20261114 |
| 1.20.48      | index_bei_cx                                | macro_china_bei_cx                          | 20261114 |
| 1.20.48      | index_cci_cx                                | macro_china_cci_cx                          | 20261114 |
| 1.20.48      | index_ci_cx                                 | macro_china_ci_cx                           | 20261114 |
| 1.20.48      | index_li_cx                                 | macro_china_li_cx                           | 20261114 |
| 1.20.48      | index_neaw_cx                               | macro_china_neaw_cx                         | 20261114 |
| 1.20.48      | index_neei_cx                               | macro_china_neei_cx                         | 20261114 |
| 1.20.48      | index_nei_cx                                | macro_china_nei_cx                          | 20261114 |
| 1.20.48      | index_pmi_com_cx                            | macro_china_pmi_composite_cx                | 20261114 |
| 1.20.48      | index_pmi_man_cx                            | macro_china_pmi_manufacturing_cx            | 20261114 |
| 1.20.48      | index_pmi_ser_cx                            | macro_china_pmi_services_cx                 | 20261114 |
| 1.20.48      | index_qli_cx                                | macro_china_qli_cx                          | 20261114 |
| 1.20.48      | index_ti_cx                                 | macro_china_ti_cx                           | 20261114 |
| 1.20.48      | indicator_rv_input_futures_sina             | research_rv_input_futures_sina              | 20261114 |
| 1.20.48      | indicator_rv_input_stock_em                 | research_rv_input_stock_em                  | 20261114 |
| 1.20.48      | indicator_yz_rv                             | research_yz_rv                              | 20261114 |
| 1.20.48      | macro_china_au_report                       | spot_sge_report_js                          | 20261114 |
| 1.20.48      | macro_china_hibor                           | interest_rate_hibor_js                      | 20261114 |
| 1.20.48      | macro_china_lpr                             | interest_rate_lpr_em                        | 20261114 |
| 1.20.48      | macro_china_market_margin_sh                | stock_margin_sse_js                         | 20261114 |
| 1.20.48      | macro_china_market_margin_sz                | stock_margin_szse_js                        | 20261114 |
| 1.20.48      | macro_china_shibor                          | interest_rate_shibor_js                     | 20261114 |
| 1.20.48      | macro_china_swap_rate                       | interest_rate_swap_cm                       | 20261114 |
| 1.20.48      | macro_global_sox_index                      | index_us_sox_em                             | 20261114 |
| 1.20.48      | macro_gold_etf_holding                      | fund_gold_etf_holding_js                    | 20261114 |
| 1.20.48      | macro_silver_etf_holding                    | fund_silver_etf_holding_js                  | 20261114 |
| 1.20.48      | macro_usa_cftc_commodity_commercial_holding | futures_cftc_commodity_commercial_holding_js | 20261114 |
| 1.20.48      | macro_usa_cftc_commodity_noncommercial_holding | futures_cftc_commodity_noncommercial_holding_js | 20261114 |
| 1.20.48      | macro_usa_cftc_currency_commercial_holding  | futures_cftc_currency_commercial_holding_js | 20261114 |
| 1.20.48      | macro_usa_cftc_currency_noncommercial_holding | futures_cftc_currency_noncommercial_holding_js | 20261114 |
| 1.20.48      | macro_usa_cme_metal_volume                  | futures_cme_metal_volume_js                 | 20261114 |
| 1.20.48      | migration_area_baidu                        | alternative_migration_area_baidu            | 20261114 |
| 1.20.48      | migration_scale_baidu                       | alternative_migration_scale_baidu           | 20261114 |
| 1.20.48      | nlp_answer                                  | alternative_nlp_answer                      | 20261114 |
| 1.20.48      | qdii_a_index_jsl                            | fund_qdii_a_index_jsl                       | 20261114 |
| 1.20.48      | qdii_e_commodity_jsl                        | fund_qdii_e_commodity_jsl                   | 20261114 |
| 1.20.48      | qdii_e_index_jsl                            | fund_qdii_e_index_jsl                       | 20261114 |
| 1.20.46      | bond_zh_hs_daily                            | bond_zh_hs_daily_sina                       | 20261114 |
| 1.20.46      | futures_foreign_detail                      | futures_foreign_detail_sina                 | 20261114 |
| 1.20.46      | futures_foreign_hist                        | futures_foreign_hist_sina                   | 20261114 |
| 1.20.46      | stock_hk_daily                              | stock_hk_daily_sina                         | 20261114 |
| 1.20.46      | stock_hk_hist                               | stock_hk_hist_em                            | 20261114 |
| 1.20.46      | stock_hk_spot                               | stock_hk_spot_sina                          | 20261114 |
| 1.20.46      | stock_us_daily                              | stock_us_daily_sina                         | 20261114 |
| 1.20.46      | stock_us_hist                               | stock_us_hist_em                            | 20261114 |
| 1.20.46      | stock_us_spot                               | stock_us_spot_sina                          | 20261114 |
| 1.20.46      | stock_zh_a_cdr_daily                        | stock_zh_a_cdr_daily_sina                   | 20261114 |
| 1.20.46      | stock_zh_a_daily                            | stock_zh_a_daily_sina                       | 20261114 |
| 1.20.46      | stock_zh_a_hist                             | stock_zh_a_hist_em                          | 20261114 |
| 1.20.46      | stock_zh_a_minute                           | stock_zh_a_hist_min_sina                    | 20261114 |
| 1.20.46      | stock_zh_a_spot                             | stock_zh_a_spot_sina                        | 20261114 |
| 1.20.46      | stock_zh_ah_daily                           | stock_zh_ah_daily_tx                        | 20261114 |
| 1.20.46      | stock_zh_ah_name                            | stock_zh_ah_name_tx                         | 20261114 |
| 1.20.46      | stock_zh_ah_spot                            | stock_zh_ah_spot_tx                         | 20261114 |
| 1.20.46      | stock_zh_b_daily                            | stock_zh_b_daily_sina                       | 20261114 |
| 1.20.46      | stock_zh_b_minute                           | stock_zh_b_hist_min_sina                    | 20261114 |
| 1.20.46      | stock_zh_b_spot                             | stock_zh_b_spot_sina                        | 20261114 |
| 1.20.46      | stock_zh_kcb_daily                          | stock_zh_kcb_daily_sina                     | 20261114 |
| 1.20.46      | stock_zh_kcb_spot                           | stock_zh_kcb_spot_sina                      | 20261114 |
| 1.20.45      | air_city_table                              | alternative_air_city_table_zhenqi           | 20261114 |
| 1.20.45      | air_quality_hebei                           | alternative_air_quality_hebei               | 20261114 |
| 1.20.45      | air_quality_hist                            | alternative_air_quality_hist_zhenqi         | 20261114 |
| 1.20.45      | air_quality_rank                            | alternative_air_quality_rank_zhenqi         | 20261114 |
| 1.20.45      | air_quality_watch_point                     | alternative_air_quality_watch_point_zhenqi  | 20261114 |
| 1.20.45      | amac_aoin_info                              | fund_aoin_info_amac                         | 20261114 |
| 1.20.45      | amac_fund_abs                               | fund_abs_amac                               | 20261114 |
| 1.20.45      | amac_fund_account_info                      | fund_account_info_amac                      | 20261114 |
| 1.20.45      | amac_fund_info                              | fund_private_fund_info_amac                 | 20261114 |
| 1.20.45      | amac_fund_sub_info                          | fund_private_sub_fund_info_amac             | 20261114 |
| 1.20.45      | amac_futures_info                           | fund_futures_info_amac                      | 20261114 |
| 1.20.45      | amac_manager_cancelled_info                 | fund_manager_cancelled_info_amac            | 20261114 |
| 1.20.45      | amac_manager_classify_info                  | fund_manager_classify_info_amac             | 20261114 |
| 1.20.45      | amac_manager_info                           | fund_manager_info_amac                      | 20261114 |
| 1.20.45      | amac_member_info                            | fund_member_info_amac                       | 20261114 |
| 1.20.45      | amac_member_sub_info                        | fund_member_sub_info_amac                   | 20261114 |
| 1.20.45      | amac_person_bond_org_list                   | fund_person_bond_org_list_amac              | 20261114 |
| 1.20.45      | amac_person_fund_org_list                   | fund_person_fund_org_list_amac              | 20261114 |
| 1.20.45      | amac_securities_info                        | fund_securities_info_amac                   | 20261114 |
| 1.20.45      | article_epu_index                           | research_epu_index                          | 20261114 |
| 1.20.45      | article_ff_crr                              | research_ff_crr                             | 20261114 |
| 1.20.45      | article_rlab_rv                             | research_rv_rlab                            | 20261114 |
| 1.20.45      | car_market_cate_cpca                        | alternative_car_market_cate_cpca            | 20261114 |
| 1.20.45      | car_market_country_cpca                     | alternative_car_market_country_cpca         | 20261114 |
| 1.20.45      | car_market_fuel_cpca                        | alternative_car_market_fuel_cpca            | 20261114 |
| 1.20.45      | car_market_man_rank_cpca                    | alternative_car_market_man_rank_cpca        | 20261114 |
| 1.20.45      | car_market_segment_cpca                     | alternative_car_market_segment_cpca         | 20261114 |
| 1.20.45      | car_market_total_cpca                       | alternative_car_market_total_cpca           | 20261114 |
| 1.20.45      | drewry_wci_index                            | index_wci_drewry                            | 20261114 |
| 1.20.45      | forbes_rank                                 | alternative_rank_forbes                     | 20261114 |
| 1.20.45      | fortune_rank                                | alternative_rank_fortune                    | 20261114 |
| 1.20.45      | fred_md                                     | research_fred_md                            | 20261114 |
| 1.20.45      | fred_qd                                     | research_fred_qd                            | 20261114 |
| 1.20.45      | futures_zh_minute_sina                      | futures_zh_min_sina                         | 20261114 |
| 1.20.45      | game_hot_rank_taptap                        | alternative_game_hot_rank_taptap            | 20261114 |
| 1.20.45      | hf_sp_500                                   | high_freq_sp500                             | 20261114 |
| 1.20.45      | hurun_rank                                  | alternative_rank_hurun                      | 20261114 |
| 1.20.45      | index_bloomberg_billionaires_hist           | alternative_billionaires_hist_bloomberg     | 20261114 |
| 1.20.45      | index_hog_spot_price                        | futures_hog_spot_price                      | 20261114 |
| 1.20.45      | index_us_stock_sina                         | index_us_daily_sina                         | 20261114 |
| 1.20.45      | macro_cnbs                                  | macro_china_leverage_nifd                   | 20261114 |
| 1.20.45      | macro_rmb_deposit                           | macro_china_rmb_deposit_ths                 | 20261114 |
| 1.20.45      | macro_rmb_loan                              | macro_china_rmb_loan_ths                    | 20261114 |
| 1.20.45      | macro_stock_finance                         | macro_china_stock_financing_ths             | 20261114 |
| 1.20.45      | match_main_contract                         | futures_main_contract_sina                  | 20261114 |
| 1.20.45      | movie_boxoffice_cinema_daily                | alternative_movie_boxoffice_cinema_daily_yien | 20261114 |
| 1.20.45      | movie_boxoffice_daily                       | alternative_movie_boxoffice_daily_yien      | 20261114 |
| 1.20.45      | movie_boxoffice_monthly                     | alternative_movie_boxoffice_monthly_yien    | 20261114 |
| 1.20.45      | movie_boxoffice_realtime                    | alternative_movie_boxoffice_realtime_yien   | 20261114 |
| 1.20.45      | movie_boxoffice_yearly                      | alternative_movie_boxoffice_yearly_yien     | 20261114 |
| 1.20.45      | movie_boxoffice_yearly_first_week           | alternative_movie_boxoffice_yearly_first_week_yien | 20261114 |
| 1.20.45      | news_cctv                                   | alternative_news_cctv                       | 20261114 |
| 1.20.45      | option_finance_minute_sina                  | option_finance_min_sina                     | 20261114 |
| 1.20.45      | option_minute_em                            | option_min_em                               | 20261114 |
| 1.20.45      | option_sse_minute_sina                      | option_sse_min_sina                         | 20261114 |
| 1.20.45      | rate_interbank                              | interest_rate_interbank_em                  | 20261114 |
| 1.20.45      | repo_rate_hist                              | interest_rate_repo_hist_cm                  | 20261114 |
| 1.20.45      | repo_rate_query                             | interest_rate_repo_query_cm                 | 20261114 |
| 1.20.45      | rv_from_futures_zh_minute_sina              | indicator_rv_input_futures_sina             | 20261114 |
| 1.20.45      | rv_from_stock_zh_a_hist_min_em              | indicator_rv_input_stock_em                 | 20261114 |
| 1.20.45      | spot_goods                                  | index_commodity_price_sina                  | 20261114 |
| 1.20.45      | stock_concept_fund_flow_hist                | stock_fund_flow_concept_hist_em             | 20261114 |
| 1.20.45      | stock_fund_flow_big_deal                    | stock_fund_flow_big_deal_ths                | 20261114 |
| 1.20.45      | stock_fund_flow_concept                     | stock_fund_flow_concept_ths                 | 20261114 |
| 1.20.45      | stock_fund_flow_individual                  | stock_fund_flow_individual_ths              | 20261114 |
| 1.20.45      | stock_fund_flow_industry                    | stock_fund_flow_industry_ths                | 20261114 |
| 1.20.45      | stock_individual_fund_flow                  | stock_fund_flow_individual_hist_em          | 20261114 |
| 1.20.45      | stock_individual_fund_flow_rank             | stock_fund_flow_individual_rank_em          | 20261114 |
| 1.20.45      | stock_js_weibo_nlp_time                     | alternative_weibo_stock_time_js             | 20261114 |
| 1.20.45      | stock_js_weibo_report                       | alternative_weibo_stock_report_js           | 20261114 |
| 1.20.45      | stock_main_fund_flow                        | stock_fund_flow_main_em                     | 20261114 |
| 1.20.45      | stock_market_fund_flow                      | stock_fund_flow_market_em                   | 20261114 |
| 1.20.45      | stock_sector_fund_flow_hist                 | stock_fund_flow_sector_hist_em              | 20261114 |
| 1.20.45      | stock_sector_fund_flow_rank                 | stock_fund_flow_sector_rank_em              | 20261114 |
| 1.20.45      | stock_sector_fund_flow_summary              | stock_fund_flow_sector_summary_em           | 20261114 |
| 1.20.45      | sunrise_daily                               | alternative_sunrise_daily_tad               | 20261114 |
| 1.20.45      | sunrise_monthly                             | alternative_sunrise_monthly_tad             | 20261114 |
| 1.20.45      | sw_index_first_info                         | index_first_info_sw                         | 20261114 |
| 1.20.45      | sw_index_second_info                        | index_second_info_sw                        | 20261114 |
| 1.20.45      | sw_index_third_cons                         | index_third_cons_sw                         | 20261114 |
| 1.20.45      | sw_index_third_info                         | index_third_info_sw                         | 20261114 |
| 1.20.45      | tool_trade_date_hist_sina                   | calendar_trade_date_hist_sina               | 20261114 |
| 1.20.45      | volatility_yz_rv                            | indicator_yz_rv                             | 20261114 |
| 1.20.44      | bond_cov_comparison                         | bond_cb_comparison_em                       | 20261114 |
| 1.20.44      | bond_cov_issue_cninfo                       | bond_cb_issue_cninfo                        | 20261114 |
| 1.20.44      | bond_cov_stock_issue_cninfo                 | bond_cb_conversion_cninfo                   | 20261114 |
| 1.20.44      | bond_zh_cov                                 | bond_cb_list_em                             | 20261114 |
| 1.20.44      | bond_zh_cov_info                            | bond_cb_info_em                             | 20261114 |
| 1.20.44      | bond_zh_cov_info_ths                        | bond_cb_list_ths                            | 20261114 |
| 1.20.44      | bond_zh_cov_value_analysis                  | bond_cb_value_analysis_em                   | 20261114 |
| 1.20.44      | bond_zh_hs_cov_daily                        | bond_cb_daily_sina                          | 20261114 |
| 1.20.44      | bond_zh_hs_cov_min                          | bond_cb_hist_min_em                         | 20261114 |
| 1.20.44      | bond_zh_hs_cov_pre_min                      | bond_cb_pre_min_em                          | 20261114 |
| 1.20.44      | bond_zh_hs_cov_spot                         | bond_cb_realtime_sina                       | 20261114 |
| 1.20.44      | bond_zh_hs_spot                             | bond_zh_hs_realtime_sina                    | 20261114 |
| 1.20.44      | crypto_js_spot                              | crypto_realtime_js                          | 20261114 |
| 1.20.44      | currency_boc_safe                           | fx_central_parity_safe                      | 20261114 |
| 1.20.44      | currency_boc_sina                           | fx_boc_rate_sina                            | 20261114 |
| 1.20.44      | currency_pair_map                           | fx_pair_map_investing                       | 20261114 |
| 1.20.44      | forex_hist_em                               | fx_hist_em                                  | 20261114 |
| 1.20.44      | forex_spot_em                               | fx_realtime_em                              | 20261114 |
| 1.20.44      | futures_comm_info                           | futures_fee_9qihuo                          | 20261114 |
| 1.20.44      | futures_comm_js                             | futures_fee_js                              | 20261114 |
| 1.20.44      | futures_dce_position_rank                   | futures_position_rank_dce                   | 20261114 |
| 1.20.44      | futures_dce_position_rank_other             | futures_position_rank_other_dce             | 20261114 |
| 1.20.44      | futures_fees_info                           | futures_fee_ctp                             | 20261114 |
| 1.20.44      | futures_foreign_commodity_realtime          | futures_foreign_realtime_sina               | 20261114 |
| 1.20.44      | futures_gfex_position_rank                  | futures_position_rank_gfex                  | 20261114 |
| 1.20.44      | futures_gfex_warehouse_receipt              | futures_warehouse_receipt_gfex              | 20261114 |
| 1.20.44      | futures_global_spot_em                      | futures_global_realtime_em                  | 20261114 |
| 1.20.44      | futures_rule                                | futures_trading_rule_gtja                   | 20261114 |
| 1.20.44      | futures_shfe_warehouse_receipt              | futures_warehouse_receipt_shfe              | 20261114 |
| 1.20.44      | futures_zh_realtime                         | futures_zh_realtime_sina                    | 20261114 |
| 1.20.44      | futures_zh_spot                             | futures_zh_contract_realtime_sina           | 20261114 |
| 1.20.44      | index_csindex_all                           | index_all_csindex                           | 20261114 |
| 1.20.44      | index_realtime_fund_sw                      | index_spot_fund_sw                          | 20261114 |
| 1.20.44      | index_realtime_sw                           | index_spot_sw                               | 20261114 |
| 1.20.44      | index_zh_a_hist                             | index_zh_hist_em                            | 20261114 |
| 1.20.44      | index_zh_a_hist_min_em                      | index_zh_hist_min_em                        | 20261114 |
| 1.20.44      | macro_fx_sentiment                          | fx_sentiment_js                             | 20261114 |
| 1.20.44      | option_cffex_hs300_spot_sina                | option_cffex_hs300_realtime_sina            | 20261114 |
| 1.20.44      | option_cffex_sz50_spot_sina                 | option_cffex_sz50_realtime_sina             | 20261114 |
| 1.20.44      | option_cffex_zz1000_spot_sina               | option_cffex_zz1000_realtime_sina           | 20261114 |
| 1.20.44      | option_comm_info                            | option_fee_9qihuo                           | 20261114 |
| 1.20.44      | option_comm_symbol                          | option_fee_symbol_9qihuo                    | 20261114 |
| 1.20.44      | option_current_em                           | option_realtime_em                          | 20261114 |
| 1.20.44      | option_finance_sse_underlying               | option_finance_underlying_sse               | 20261114 |
| 1.20.44      | option_sse_spot_price_sina                  | option_sse_realtime_sina                    | 20261114 |
| 1.20.44      | option_sse_underlying_spot_price_sina       | option_sse_underlying_realtime_sina         | 20261114 |
| 1.20.44      | qdii_e_comm_jsl                             | qdii_e_commodity_jsl                        | 20261114 |
| 1.20.44      | reits_hist_em                               | fund_reits_hist_em                          | 20261114 |
| 1.20.44      | reits_hist_min_em                           | fund_reits_hist_min_em                      | 20261114 |
| 1.20.44      | reits_realtime_em                           | fund_reits_spot_em                          | 20261114 |
| 1.20.44      | spot_quotations_sge                         | spot_realtime_sge                           | 20261114 |
| 1.20.44      | stock_hk_index_daily_em                     | index_hk_daily_em                           | 20261114 |
| 1.20.44      | stock_hk_index_daily_sina                   | index_hk_daily_sina                         | 20261114 |
| 1.20.44      | stock_hk_index_spot_em                      | index_hk_spot_em                            | 20261114 |
| 1.20.44      | stock_hk_index_spot_sina                    | index_hk_spot_sina                          | 20261114 |
| 1.20.44      | stock_sse_deal_daily                        | stock_deal_daily_sse                        | 20261114 |
| 1.20.44      | stock_sse_summary                           | stock_summary_sse                           | 20261114 |
| 1.20.44      | stock_szse_area_summary                     | stock_area_summary_szse                     | 20261114 |
| 1.20.44      | stock_szse_sector_summary                   | stock_sector_summary_szse                   | 20261114 |
| 1.20.44      | stock_szse_summary                          | stock_summary_szse                          | 20261114 |
| 1.20.44      | stock_zh_a_tick_tx_js                       | stock_zh_a_tick_tx                          | 20261114 |
| 1.20.44      | stock_zh_index_daily                        | index_zh_daily_sina                         | 20261114 |
| 1.20.44      | stock_zh_index_daily_em                     | index_zh_daily_em                           | 20261114 |
| 1.20.44      | stock_zh_index_daily_tx                     | index_zh_daily_tx                           | 20261114 |
| 1.20.44      | stock_zh_index_hist_csindex                 | index_hist_csindex                          | 20261114 |
| 1.20.44      | stock_zh_index_spot_em                      | index_zh_spot_em                            | 20261114 |
| 1.20.44      | stock_zh_index_spot_sina                    | index_zh_spot_sina                          | 20261114 |
| 1.20.44      | stock_zh_index_value_csindex                | index_value_csindex                         | 20261114 |
| 1.20.42      | macro_australia_cpi_quarterly               | macro_australia_cpi_qoq                     | 20261113 |
| 1.20.42      | macro_australia_cpi_yearly                  | macro_australia_cpi_yoy                     | 20261113 |
| 1.20.42      | macro_australia_ppi_quarterly               | macro_australia_ppi_qoq                     | 20261113 |
| 1.20.42      | macro_australia_retail_rate_monthly         | macro_australia_retail_sales_mom            | 20261113 |
| 1.20.42      | macro_canada_core_cpi_monthly               | macro_canada_core_cpi_mom                   | 20261113 |
| 1.20.42      | macro_canada_core_cpi_yearly                | macro_canada_core_cpi_yoy                   | 20261113 |
| 1.20.42      | macro_canada_cpi_monthly                    | macro_canada_cpi_mom                        | 20261113 |
| 1.20.42      | macro_canada_cpi_yearly                     | macro_canada_cpi_yoy                        | 20261113 |
| 1.20.42      | macro_canada_gdp_monthly                    | macro_canada_gdp_mom                        | 20261113 |
| 1.20.42      | macro_canada_retail_rate_monthly            | macro_canada_retail_sales_mom               | 20261113 |
| 1.20.42      | macro_germany_cpi_monthly                   | macro_germany_cpi_mom                       | 20261113 |
| 1.20.42      | macro_germany_cpi_yearly                    | macro_germany_cpi_yoy                       | 20261113 |
| 1.20.42      | macro_germany_retail_sale_monthly           | macro_germany_retail_sales_mom              | 20261113 |
| 1.20.42      | macro_germany_retail_sale_yearly            | macro_germany_retail_sales_yoy              | 20261113 |
| 1.20.42      | macro_japan_core_cpi_yearly                 | macro_japan_core_cpi_yoy                    | 20261113 |
| 1.20.42      | macro_japan_cpi_yearly                      | macro_japan_cpi_yoy                         | 20261113 |
| 1.20.42      | macro_swiss_cpi_yearly                      | macro_swiss_cpi_yoy                         | 20261113 |
| 1.20.42      | macro_swiss_gbd_yearly                      | macro_swiss_gdp_yoy                         | 20261113 |
| 1.20.42      | macro_swiss_gdp_quarterly                   | macro_swiss_gdp_qoq                         | 20261113 |
| 1.20.42      | macro_uk_core_cpi_monthly                   | macro_uk_core_cpi_mom                       | 20261113 |
| 1.20.42      | macro_uk_core_cpi_yearly                    | macro_uk_core_cpi_yoy                       | 20261113 |
| 1.20.42      | macro_uk_cpi_monthly                        | macro_uk_cpi_mom                            | 20261113 |
| 1.20.42      | macro_uk_cpi_yearly                         | macro_uk_cpi_yoy                            | 20261113 |
| 1.20.42      | macro_uk_gdp_quarterly                      | macro_uk_gdp_qoq                            | 20261113 |
| 1.20.42      | macro_uk_gdp_yearly                         | macro_uk_gdp_yoy                            | 20261113 |
| 1.20.42      | macro_uk_halifax_monthly                    | macro_uk_halifax_mom                        | 20261113 |
| 1.20.42      | macro_uk_halifax_yearly                     | macro_uk_halifax_yoy                        | 20261113 |
| 1.20.42      | macro_uk_retail_monthly                     | macro_uk_retail_sales_mom                   | 20261113 |
| 1.20.42      | macro_uk_retail_yearly                      | macro_uk_retail_sales_yoy                   | 20261113 |
| 1.20.42      | macro_uk_rightmove_monthly                  | macro_uk_rightmove_mom                      | 20261113 |
| 1.20.42      | macro_uk_rightmove_yearly                   | macro_uk_rightmove_yoy                      | 20261113 |
| 1.20.42      | macro_china_hk_gbp                          | macro_china_hk_gdp                          | 20261113 |
| 1.20.42      | macro_china_hk_gbp_ratio                    | macro_china_hk_gdp_yoy                      | 20261113 |
| 1.20.42      | macro_china_hk_cpi_ratio                    | macro_china_hk_cpi_yoy                      | 20261113 |
| 1.20.42      | macro_china_hk_ppi                          | macro_china_hk_ppi_yoy                      | 20261113 |
| 1.20.42      | macro_china_hk_trade_diff_ratio             | macro_china_hk_trade_balance_yoy            | 20261113 |
| 1.20.42      | macro_china_hk_rate_of_unemployment         | macro_china_hk_unemployment_rate            | 20261113 |
| 1.20.42      | macro_china_hk_market_info                  | macro_china_hibor                           | 20261113 |
| 1.20.42      | macro_china_shibor_all                      | macro_china_shibor                          | 20261113 |
| 1.20.42      | macro_canada_new_house_rate                 | macro_canada_house_starts                   | 20261113 |
| 1.20.42      | macro_japan_head_indicator                  | macro_japan_leading_indicator               | 20261113 |
| 1.20.42      | macro_usa_phs                               | macro_usa_pending_home_sales_em             | 20261113 |
| 1.20.42      | macro_usa_crude_inner                       | macro_usa_crude_production                  | 20261113 |
| 1.20.42      | macro_euro_lme_stock                        | macro_lme_inventory                         | 20261113 |
| 1.20.42      | macro_cons_gold                             | macro_gold_etf_holding                      | 20261113 |
| 1.20.42      | macro_cons_silver                           | macro_silver_etf_holding                    | 20261113 |
| 1.20.42      | macro_usa_cftc_c_holding                    | macro_usa_cftc_commodity_noncommercial_holding | 20261113 |
| 1.20.42      | macro_usa_cftc_nc_holding                   | macro_usa_cftc_currency_noncommercial_holding | 20261113 |
| 1.20.42      | macro_usa_cftc_merchant_goods_holding       | macro_usa_cftc_commodity_commercial_holding | 20261113 |
| 1.20.42      | macro_usa_cftc_merchant_currency_holding    | macro_usa_cftc_currency_commercial_holding  | 20261113 |
| 1.20.42      | macro_usa_cme_merchant_goods_holding        | macro_usa_cme_metal_volume                  | 20261113 |
| 1.20.42      | macro_info_ws                               | macro_calendar_ws                           | 20261113 |
| 1.20.42      | macro_swiss_gbd_bank_rate                   | macro_swiss_bank_rate                       | 20261113 |
| 1.20.42      | macro_china_czsr                            | macro_china_fiscal_revenue                  | 20261113 |
| 1.20.42      | macro_china_gdzctz                          | macro_china_fixed_asset_investment          | 20261113 |
| 1.20.42      | macro_china_gyzjz                           | macro_china_industrial_value_added          | 20261113 |
| 1.20.42      | macro_china_hgjck                           | macro_china_customs_trade                   | 20261113 |
| 1.20.42      | macro_china_qyspjg                          | macro_china_cgpi                            | 20261113 |
| 1.20.42      | macro_china_shrzgm                          | macro_china_social_financing                | 20261113 |
| 1.20.42      | macro_china_wbck                            | macro_china_deposit                         | 20261113 |
| 1.20.42      | macro_china_whxd                            | macro_china_fx_loan                         | 20261113 |
| 1.20.42      | macro_china_xfzxx                           | macro_china_consumer_confidence             | 20261113 |
| 1.20.42      | macro_china_fx_gold                         | macro_china_fx_gold_em                      | 20261113 |
| 1.20.42      | macro_china_foreign_exchange_gold           | macro_china_fx_gold_sina                    | 20261113 |
| 1.20.42      | macro_china_money_supply                    | macro_china_money_supply_em                 | 20261113 |
| 1.20.42      | macro_china_supply_of_money                 | macro_china_money_supply_sina               | 20261113 |
| 1.20.41      | stock_financial_debt_new_ths                | stock_balance_sheet_ths                     | 20261113 |
| 1.20.41      | stock_financial_benefit_new_ths             | stock_profit_sheet_ths                      | 20261113 |
| 1.20.41      | stock_financial_cash_new_ths                | stock_cash_flow_sheet_ths                   | 20261113 |
| 1.20.41      | stock_financial_abstract_new_ths            | stock_financial_key_indicator_ths           | 20261113 |
| 1.20.41      | bond_buy_back_hist_em                       | bond_repo_hist_em                           | 20261113 |
| 1.20.41      | bond_sh_buy_back_em                         | bond_repo_sh_em                             | 20261113 |
| 1.20.41      | bond_sz_buy_back_em                         | bond_repo_sz_em                             | 20261113 |
| 1.20.41      | bond_china_close_return                     | bond_zh_close_yield_cm                      | 20261113 |
| 1.20.41      | bond_china_close_return_map                 | bond_zh_close_yield_map_cm                  | 20261113 |
| 1.20.41      | bond_zh_us_rate                             | bond_zh_us_yield_em                         | 20261113 |
| 1.20.41      | bond_treasure_issue_cninfo                  | bond_treasury_issue_cninfo                  | 20261113 |
| 1.20.41      | stock_rank_forecast_cninfo                  | stock_rating_forecast_cninfo                | 20261113 |
| 1.20.41      | stock_hold_change_cninfo                    | stock_share_change_all_cninfo               | 20261113 |
| 1.20.41      | stock_price_js                              | stock_target_price_js                       | 20261113 |
| 1.20.41      | fund_open_fund_daily_em                     | fund_open_nav_em                            | 20261113 |
| 1.20.41      | fund_etf_fund_daily_em                      | fund_exchange_nav_em                        | 20261113 |
| 1.20.41      | fund_etf_fund_info_em                       | fund_exchange_nav_hist_em                   | 20261113 |
| 1.20.41      | fund_graded_fund_daily_em                   | fund_graded_nav_em                          | 20261113 |
| 1.20.41      | fund_graded_fund_info_em                    | fund_graded_nav_hist_em                     | 20261113 |
| 1.20.41      | fund_financial_fund_info_em                 | fund_financial_nav_hist_em                  | 20261113 |
| 1.20.41      | fund_money_fund_daily_em                    | fund_money_yield_em                         | 20261113 |
| 1.20.41      | fund_money_fund_info_em                     | fund_money_yield_hist_em                    | 20261113 |
| 1.20.41      | stock_info_global_em                        | stock_news_global_em                        | 20261113 |
| 1.20.41      | stock_info_global_sina                      | stock_news_global_sina                      | 20261113 |
| 1.20.41      | stock_info_global_futu                      | stock_news_global_futu                      | 20261113 |
| 1.20.41      | stock_info_global_ths                       | stock_news_global_ths                       | 20261113 |
| 1.20.41      | stock_info_global_cls                       | stock_news_global_cls                       | 20261113 |
| 1.20.41      | stock_info_cjzc_em                          | stock_news_cjzc_em                          | 20261113 |
| 1.20.41      | news_report_time_baidu                      | stock_calendar_report_baidu                 | 20261113 |
| 1.20.41      | news_trade_notify_dividend_baidu            | stock_calendar_dividend_baidu               | 20261113 |
| 1.20.41      | news_trade_notify_suspend_baidu             | stock_calendar_suspend_baidu                | 20261113 |
| 1.20.41      | news_economic_baidu                         | macro_calendar_baidu                        | 20261113 |
| 1.20.41      | index_inner_quote_sugar_msweet              | index_inner_quota_sugar_msweet              | 20261113 |
| 1.20.41      | index_outer_quote_sugar_msweet              | index_outer_quota_sugar_msweet              | 20261113 |
| 1.20.31      | get_shfe_daily                              | futures_daily_shfe                          | 20261105 |
| 1.20.31      | get_dce_daily                               | futures_daily_dce                           | 20261105 |
| 1.20.31      | get_czce_daily                              | futures_daily_czce                          | 20261105 |
| 1.20.31      | get_cffex_daily                             | futures_daily_cffex                         | 20261105 |
| 1.20.31      | get_ine_daily                               | futures_daily_ine                           | 20261105 |
| 1.20.31      | get_gfex_daily                              | futures_daily_gfex                          | 20261105 |
| 1.20.31      | get_futures_daily                           | futures_daily                               | 20261105 |
| 1.20.31      | get_shfe_rank_table                         | futures_rank_table_shfe                     | 20261105 |
| 1.20.31      | get_dce_rank_table                          | futures_rank_table_dce                      | 20261105 |
| 1.20.31      | get_cffex_rank_table                        | futures_rank_table_cffex                    | 20261105 |
| 1.20.31      | get_rank_table_czce                         | futures_rank_table_czce                     | 20261105 |
| 1.20.31      | get_rank_sum                                | futures_rank_sum                            | 20261105 |
| 1.20.31      | get_rank_sum_daily                          | futures_rank_sum_daily                      | 20261105 |
| 1.20.31      | get_receipt                                 | futures_receipt                             | 20261105 |
| 1.20.31      | get_roll_yield                              | futures_roll_yield                          | 20261105 |
| 1.20.31      | get_roll_yield_bar                          | futures_roll_yield_bar                      | 20261105 |
| 1.20.31      | get_us_stock_name                           | stock_us_name_sina                          | 20261105 |
| 1.17.81      | get_czce_rank_table                         | get_rank_table_czce                         | 20251103 |
| 1.17.81      | futures_czce_warehouse_receipt              | futures_warehouse_receipt_czce              | 20251103 |
| 1.17.72      | futures_dce_warehouse_receipt               | futures_warehouse_receipt_dce               | 20251027 |
| 1.17.68      | option_gfex_vol_daily                       | option_vol_gfex                             | 20251017 |
| 1.17.68      | option_gfex_daily                           | option_hist_gfex                            | 20251017 |
| 1.17.68      | option_shfe_daily                           | option_hist_shfe                            | 20251017 |
| 1.17.68      | option_czce_daily                           | option_hist_czce                            | 20251017 |
| 1.17.68      | option_dce_daily                            | option_hist_dce                             | 20251017 |
| 1.17.68      | option_czce_hist                            | option_hist_yearly_czce                     | 20251017 |
| 1.16.29      | futures_global_em                           | futures_global_spot_em                      | 20250305 |
| 1.13.88      | index_cflp_volume                           | index_volume_cflp                           | 20240527 |
| 1.13.88      | index_cflp_price                            | index_price_cflp                            | 20240527 |
| 1.13.19      | car_gasgoo_sale_rank                        | car_sale_rank_gasgoo                        | 20240403 |
| 1.13.19      | car_energy_sale_cpca                        | car_market_fuel_cpca                        | 20240403 |
| 1.13.15      | car_market_cpca                             | car_market_total_cpca                       | 20240331 |
| 1.12.95      | futures_hog_rank                            | futures_hog_cost                            | 20240318 |
| 1.12.95      | futures_hog_info                            | futures_hog_core                            | 20240318 |
| 1.12.93      | get_bond_bank                               | bond_debt_nafmii                            | 20240316 |
| 1.12.91      | stock_telegraph_cls                         | stock_info_global_cls                       | 20240313 |
| 1.12.11      | stock_zh_index_spot                         | stock_zh_index_spot_sina                    | 20240104 |
| 1.11.64      | futures_sgx_daily                           | futures_settlement_price_sgx                | 20231108 |
| 1.11.61      | fund_manager                                | fund_manager_em                             | 20231105 |
| 1.11.41      | weibo_index                                 | index_weibo_sina                            | 20231020 |
| 1.11.39      | option_300etf_min_qvix                      | index_option_300etf_min_qvix                | 20231019 |
| 1.11.39      | option_300etf_qvix                          | index_option_300etf_qvix                    | 20231019 |
| 1.11.39      | option_50etf_min_qvix                       | index_option_50etf_min_qvix                 | 20231019 |
| 1.11.39      | option_50etf_qvix                           | index_option_50etf_qvix                     | 20231019 |
| 1.10.50      | car_cpca_energy_sale                        | car_energy_sale_cpca                        | 20230710 |
| 1.10.36      | stock_em_sy_hy_list                         | stock_sy_hy_em                              | 20230624 |
| 1.10.36      | stock_em_sy_list                            | stock_sy_em                                 | 20230624 |
| 1.10.36      | stock_em_sy_jz_list                         | stock_sy_jz_em                              | 20230624 |
| 1.10.36      | stock_em_sy_yq_list                         | stock_sy_yq_em                              | 20230624 |
| 1.10.36      | stock_em_sy_profile                         | stock_sy_profile_em                         | 20230624 |
| 1.10.8       | futures_nh_volatility_index                 | futures_volatility_index_nh                 | 20230606 |
| 1.9.37       | stock_hk_eniu_indicator                     | stock_hk_indicator_eniu                     | 20230404 |
| 1.9.27       | fund_em_hk_rank                             | fund_hk_rank_em                             | 20230330 |
| 1.9.27       | fund_em_lcx_rank                            | fund_lcx_rank_em                            | 20230330 |
| 1.9.27       | fund_em_money_rank                          | fund_money_rank_em                          | 20230330 |
| 1.9.27       | fund_em_exchange_rank                       | fund_exchange_rank_em                       | 20230330 |
| 1.9.7        | stock_profit_forecast                       | stock_profit_forecast_em                    | 20230330 |
| 1.8.38       | macro_cons_silver_amount                    | macro_cons_silver                           | 20221227 |
| 1.8.38       | macro_cons_silver_change                    | macro_cons_silver                           | 20221227 |
| 1.8.38       | macro_cons_silver_volume                    | macro_cons_silver                           | 20221227 |
| 1.8.38       | macro_cons_gold_amount                      | macro_cons_gold                             | 20221227 |
| 1.8.38       | macro_cons_gold_change                      | macro_cons_gold                             | 20221227 |
| 1.8.38       | macro_cons_gold_volume                      | macro_cons_gold                             | 20221227 |
| 1.8.23       | stock_restricted_shares                     | stock_restricted_release_queue_sina         | 20221122 |
| 1.8.3        | stock_em_qbzf                               | stock_qbzf_em                               | 20221122 |
| 1.8.3        | stock_em_pg                                 | stock_pg_em                                 | 20221122 |
| 1.7.99       | stock_sina_lhb_jgmx                         | stock_lhb_jgmx_sina                         | 20221119 |
| 1.7.99       | stock_sina_lhb_jgzz                         | stock_lhb_jgzz_sina                         | 20221119 |
| 1.7.99       | stock_sina_lhb_yytj                         | stock_lhb_yytj_sina                         | 20221119 |
| 1.7.99       | stock_sina_lhb_ggtj                         | stock_lhb_ggtj_sina                         | 20221119 |
| 1.7.99       | stock_sina_lhb_detail_daily                 | stock_lhb_detail_daily_sina                 | 20221119 |
| 1.7.82       | index_analysis_sw                           | index_analysis_daily_sw                     | 20220921 |
| 1.7.27       | stock_em_qsjy                               | stock_qsjy_em                               | 20220921 |
| 1.7.23       | futures_pig_info                            | futures_hog_info                            | 20220916 |
| 1.7.23       | futures_pig_rank                            | futures_hog_rank                            | 20220916 |
| 1.6.86       | stock_em_gpzy_distribute_statistics_company | stock_gpzy_distribute_statistics_company_em | 20220811 |
| 1.6.86       | stock_em_gpzy_distribute_statistics_bank    | stock_gpzy_distribute_statistics_bank_em    | 20220811 |
| 1.5.94       | bond_conv_adj_logs_jsl                      | bond_cb_adj_logs_jsl                        | 20220524 |
| 1.5.94       | bond_cov_jsl                                | bond_cb_jsl                                 | 20220524 |
| 1.5.53       | stock_em_xjll                               | stock_xjll_em                               | 20220501 |
| 1.5.53       | stock_em_lrb                                | stock_lrb_em                                | 20220501 |
| 1.5.53       | stock_em_zcfz                               | stock_zcfz_em                               | 20220501 |
| 1.5.52       | stock_em_ggcg                               | stock_ggcg_em                               | 20220501 |
| 1.5.48       | futures_nh_price_index                      | futures_price_index_nh                      | 20220428 |
| 1.5.48       | futures_nh_index_symbol_table               | futures_index_symbol_table_nh               | 20220428 |
| 1.5.48       | futures_nh_return_index                     | futures_return_index_nh                     | 20220428 |
| 1.5.46       | stock_em_yzxdr                              | stock_yzxdr_em                              | 20220427 |
| 1.5.34       | stock_em_gpzy_industry_data                 | stock_gpzy_industry_data_em                 | 20220420 |
| 1.5.26       | stock_em_comment                            | stock_comment_em                            | 20220415 |
| 1.5.25       | stock_em_analyst_detail                     | stock_analyst_detail_em                     | 20220415 |
| 1.5.25       | stock_em_analyst_rank                       | stock_analyst_rank_em                       | 20220415 |
| 1.5.18       | fund_em_open_fund_rank                      | fund_open_fund_rank_em                      | 20220414 |
| 1.5.12       | stock_em_gpzy_pledge_ratio_detail           | stock_gpzy_pledge_ratio_detail_em           | 20220410 |
| 1.5.10       | stock_em_gpzy_pledge_ratio                  | stock_gpzy_pledge_ratio_em                  | 20220410 |
| 1.5.10       | stock_em_gpzy_profile                       | stock_gpzy_profile_em                       | 20220410 |
| 1.4.88       | fund_em_new_found                           | fund_new_found_em                           | 20220323 |
| 1.4.86       | fund_em_aum_hist                            | fund_aum_hist_em                            | 20220322 |
| 1.4.86       | fund_em_aum_trend                           | fund_aum_trend_em                           | 20220322 |
| 1.4.86       | fund_em_aum                                 | fund_aum_em                                 | 20220322 |
