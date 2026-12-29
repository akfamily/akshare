---
tocdepth: 2
---

# 历史更新日志

1.4.x～1.20.x 的更新记录，按版本号倒序排列。最新版本见{doc}`更新日志 <changelog>`，接口改名记录见{ref}`接口更名一览表 <changelog-rename>`。

## 1.20.x

(v1-20-99)=
### 1.20.99 fix: fix legu market activity, Sina KCB adjustment and 2027 trading calendar

1. 修复 stock_market_activity_legu：适配乐咕乐股市场活跃度页面改版，改为解析指标卡、上涨占比和更新时间，保持原有 12 行 item/value 输出（#7544，感谢 @yeyi-i）
2. 修复 stock_zh_kcb_hist_sina：改用 ffill_to_index 按生效日对齐流通股本和复权因子，非交易日变动在下一交易日生效，同时保留盘后成交量、成交额的缺失值，不再前向填充（#7545，感谢 @Simonchan25）
3. 补充 akshare/data/calendar.json 的 2027 年 243 个交易日，解决期货、期权相关接口在 2027 年把交易日误判为非交易日的问题（#7546，感谢 @yangodds）
4. 在 FAQ“已知数据问题”和 index_option_50etf_qvix 接口文档中说明上游 optbbs 日线文件更新停滞、末尾空行和日期重复的问题及检查方法（#7547，感谢 @Simonchan25）

(v1-20-98)=
### 1.20.98 fix: fix futures_roll_yield_bar and Sina minute adjustment interfaces

1. 修复 futures_roll_yield_bar 在行情为空或没有品种产生展期收益率时抛出 KeyError 的问题，改为返回带标准列名的空表
2. 修复 stock_zh_a_hist_min_sina、stock_zh_b_hist_min_sina 复权时按日线末尾截取导致日期错位的问题，改为按交易日匹配日线收盘价，缺少当日数据时保留空值

(v1-20-97)=
### 1.20.97 docs: update calendar_trade_date_hist_sina docs

1. 更新 calendar_trade_date_hist_sina 文档中的日期范围和数据示例，交易日历已覆盖至 2026-12-31

(v1-20-96)=
### 1.20.96 fix: fix futures_roll_yield interface

1. 修复 futures_roll_yield 传入多日行情时按整张表排序持仓量导致选错合约或取到其他日期收盘价的问题：df 带 date 列时先筛选指定交易日，当日缺少指定合约时返回空表；同时加固 symbol 为空且指定合约缺失时的处理

(v1-20-95)=
### 1.20.95 fix: fix THS technical rank and Sina ETF/LOF adjustment interfaces

1. 修复 stock_rank_cxg_ths、stock_rank_cxd_ths、stock_rank_lxsz_ths、stock_rank_lxxd_ths、stock_rank_cxfl_ths、stock_rank_cxsl_ths、stock_rank_xstp_ths、stock_rank_xxtp_ths、stock_rank_ljqs_ths、stock_rank_ljqd_ths 十个同花顺技术选股接口：请求地址去掉已失效的 `/free/1/` 路径，找不到表格时不再调用 exit() 终止进程，改为返回带标准列名的空表
2. 修复 stock_zh_a_hist_sina 对 ETF/LOF 的复权支持：复权因子按 d、s、u 解析，前复权价 = 价格 / s - u，后复权价 = (价格 + u) * s，qfq-factor、hfq-factor 返回 date、s、u 三列；复权因子为空时 qfq、hfq 返回不复权数据

(v1-20-94)=
### 1.20.94 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 在 start_date 大于 end_date 时因循环不执行而隐式返回 None 的问题：参数校验改为抛出 ValueError，并在无数据时返回空表，保证返回类型始终为 DataFrame

(v1-20-93)=
### 1.20.93 feat: add new zhenqi air quality interfaces

1. 新增 alternative_air_city_list_zhenqi（真气网城市列表，含拼音、省份及是否为 168 重点城市）、alternative_air_quality_point_zhenqi（全国监测点实时空气质量）、alternative_air_quality_realtime_zhenqi（全国城市实时空气质量）、alternative_air_quality_forecast_zhenqi（全国城市未来六天空气质量预报）四个接口，数据来自真气网新版站点
2. alternative_air_quality_watch_point_zhenqi 在监测点接口无数据时返回空表，不再因缺少 rows 键抛 KeyError

(v1-20-92)=
### 1.20.92 fix: read zhenqi encryption keys from the legacy history page

1. 真气网首页已改版为新版 Next.js 页面，不再内联加密密钥 `akb33`～`akb48`，导致 alternative_air_quality_hist_zhenqi 抛出 `DataParsingError`；现在改为优先从旧版 `/history` 页面读取密钥，取不到时再回退到首页，并补充离线测试

(v1-20-91)=
### 1.20.91 fix: guard remaining empty results and validate symbols in SSE and Baidu interfaces

1. 百度股市通估值接口（stock_zh_valuation_baidu、stock_hk_valuation_baidu、stock_us_valuation_baidu）在无效代码或无效指标导致上游不返回 chartInfo 时，不再抛 `KeyError` 或 `TypeError`，改为返回带 `date`、`value` 两列的空表
2. stock_info_sh_name_code、stock_info_sh_delist 传入不支持的 symbol 时抛出明确的 `InvalidParameterError`，上游 `result` 为空时返回带标准列名的空表
3. option_current_day_sse、stock_sgt_reference_exchange_rate_sse、stock_sgt_settlement_exchange_rate_sse、stock_summary_sse 在上游 `result` 为空时返回带标准列名的空表

(v1-20-90)=
### 1.20.90 fix: return empty DataFrames with standard columns when upstream result is empty

1. 东方财富数据中心接口在上游返回 `result` 为 `null` 或缺少 `result` 键时，不再抛 `TypeError: 'NoneType' object is not subscriptable`、`KeyError` 或 `ValueError: No objects to concatenate`，统一返回带标准列名的空表。涉及分页接口的 `pages`/`data` 取值和单次查询接口的 `data` 取值，覆盖 stock_dzjy_em、stock_lhb_em、stock_gdfx_em、stock_gpzy_em、stock_fund_hold、stock_yzxdr_em、stock_fhps_em、stock_gsrl_em、stock_restricted_em、stock_report_em、stock_comment_em、stock_profile_em、stock_zh_comparison_em、stock_analyst_em、stock_hold_control_em、stock_profit_forecast_em、stock_qsjy_em、stock_zdhtmx_em、stock_value_em、stock_sy_em、stock_account_em、stock_hsgt_em、stock_margin_em、stock_gddh_em、stock_gdzjc_em、stock_dxsyl_em、stock_ipo_declare、stock_ipo_review、stock_ipo_tutor、stock_register_em、stock_repurchase_em、stock_tfp_em、stock_zf_pg、stock_hk_comparison_em、stock_hk_dividend_payout_em 等
2. 东方财富宏观接口（macro_china、macro_australia、macro_canada、macro_china_hk、macro_germany、macro_japan、macro_swiss、macro_uk、macro_usa）在 `result` 为空时返回带标准列名的空表
3. 东方财富其他类目接口一并处理：bond_cb_info_em、bond_cb_value_analysis_em、bond_cb_list_em、bond_zh_us_yield_em、energy_oil_hist、index_sox_em、interest_rate_lpr_em、interest_rate_interbank_em、option_lhb_em、futures_comex_em、futures_inventory_em
4. stock_financial_us_report_em 与 stock_financial_us_analysis_indicator_em 对无效美股代码抛出明确的 `InvalidParameterError`，不再抛 `IndexError`；stock_financial_hk_report_em 对无效港股代码抛出 `APIError`；stock_analyst_rank_em 对上游返回 HTTP 204 空响应时返回空表
5. 新浪期权接口（option_finance_sina 的 option_sse_list_sina、option_sse_expire_day_sina、option_sse_min_sina，option_commodity_sina 的 option_commodity_contract_table_sina）在 `result` 为空时返回带标准列名的空表；bond_gb_zh_sina、bond_gb_us_sina、index_global_hist_sina、index_commodity_price_sina、option_commodity_contract_sina、option_commodity_contract_table_sina 和 interest_rate_interbank_em 传入不支持的参数时抛出明确的 `InvalidParameterError`
6. 上交所、深交所接口（option_daily_stats_sse、option_risk_indicator_sse、stock_margin_sse、stock_margin_detail_sse、stock_margin_ratio_pa、fund_etf_scale_sse、stock_summary_szse、stock_deal_daily_sse、stock_share_hold_change_sse、stock_share_hold_change_szse、stock_info_sz_change_name）在查询日期无数据时返回带标准列名的空表，不再抛 `KeyError` 或列数不匹配的 `ValueError`
7. stock_news_em 无搜索结果时返回带标准列名的空表

(v1-20-89)=
### 1.20.89 fix: research_yz_rv overnight return, empty-data pagination, futures invalid symbol and index_stock_cons overlap

1. **research_yz_rv 的隔夜收益修正后数值会变大。** 原先 `np.divide(data["Open"][1:], data["Close"][: len(data) - 1])` 因 pandas Series 按索引对齐，切片错位失效，实际算成了 `ln(O_t / C_t)`，导致隔夜波动率 `Vo` 恒等于 `Vc`、跳空没有进入 Yang-Zhang 估计；现在改用 `Close.shift(1)` 计算 `oi = ln(O_t / C_{t-1})`，与文档公式一致。同时不再原地修改调用方传入的 DataFrame，并移除进程级的 `warnings.filterwarnings("ignore")`（#7531，感谢 @amalsaidov）
2. fund_exchange_nav_hist_em 在查询范围内没有净值（`TotalCount=0` 或 `LSJZList` 为空）时不再因 `pd.concat` 空列表抛 `ValueError`，改为返回空表，列类型与有数据时一致；fund_money_yield_hist_em、fund_financial_nav_hist_em、fund_graded_nav_hist_em 三个同源接口一并处理（#7532，感谢 @chengzuopeng）
3. 其他上游返回空数据时会因 `pd.concat` 空列表报错的接口一并修复：stock_yjbb_em、stock_fund_flow_individual_rank_em、stock_fund_flow_sector_rank_em、stock_hsgt_hist_em、stock_hsgt_individual_em（含两个内部持股函数）、stock_esg_zd_sina、futures_spot_price_daily 以及 futures_inventory_99 的品种映射，无数据时返回带标准列名的空表
4. futures_zh_daily_sina 传入无效合约代码（如 `XX0`、空字符串或逗号分隔的多个合约）时抛出明确的 `ValueError` 提示检查合约代码，不再抛晦涩的 `KeyError`；响应格式异常时也给出同样的提示。docstring 的 `symbol` 说明改为单个合约，与文档一致；同模块的 futures_zh_min_sina 存在同样问题，一并处理并修正 docstring（#7530，感谢 @scar164）
5. index_stock_cons 发现新浪分页重叠时按品种代码去重（保留首次出现、不改变顺序），并通过 `warnings.warn` 提示该接口仍可能缺少部分成份股、完整名单请改用 `ak.index_stock_cons_csindex()`；同时改为按列名选取成份股三列，文档与 `interfaces.json` 同步更新
6. `docs/mcp.md` 与 `llms.txt` 同步 AKTools 0.1.15 的推荐信息说明（`recommendation` 字段与 `AKTOOLS_NOTICE_TEXT` / `AKTOOLS_NOTICE_URL` 环境变量）（#7534）
7. CI 的 macOS 测试矩阵只保留 Python 3.11 与 3.15，Ubuntu 与 Windows 仍覆盖 3.11～3.15 全量版本；仓库规则集的必需检查同步改为 `test (macos-latest, 3.15)`（#7535）

(v1-20-88)=
### 1.20.88 docs: sync stale category lists in llms.txt and search docs

1. `llms.txt` 的“Major Categories”一节同步为 1.20.48 合并后的 15 个类目：删去已并入其他类目的 `currency`（并入 `fx`）和 `indicator`（相关接口并入 `research` 与 `alternative`），补上原先漏掉的 `spot` 与 `energy`
2. `docs/search.md` 的 `list_categories` 数据示例按当前实际输出更新接口数（`energy` 4、`fund` 95、`fx` 11、`index` 68、`macro` 164、`stock` 392），与 `akshare/data/interfaces.json` 一致

(v1-20-87)=
### 1.20.87 docs: sync navbar data dictionary dropdown with category list

1. `docs/_templates/ak-navbar.html` 的“数据字典”下拉菜单补齐全部 16 个类目，顺序与 `docs/data/index.rst` 的目录一致。此前只列了股票、期货、期权、债券、公募基金、指数、宏观 7 个类目，漏掉外汇、现货、利率、私募基金、加密货币、研报、能源、另类和日历，与左侧章节导航不同

(v1-20-86)=
### 1.20.86 docs: add bond market basic info tables

1. 在 `docs/data/bond/bond.md` 顶部新增“债券市场基础信息”一节，补充债券交易场所、债券品种分类、交易时间、债券代码规则和交易制度五张表，与期货、股票的“基础信息”对应；原有的“债券基础信息”接口列表与“债券基础名词”一节保持不变
2. 交易场所涵盖银行间债券市场（CFETS）、上交所、深交所、北交所和中金所（国债期货）；交易时间涵盖银行间日间交易、交易所债券集合竞价与连续竞价、国债期货集合竞价与连续交易；代码规则涵盖国债、公司债与企业债、可转债、质押式回购和国债期货合约

(v1-20-85)=
### 1.20.85 docs: sync option basic info with new varieties

1. `docs/data/option/option.md` 的交易时间表与上市时间表更新到 2026-12-21，补上 2024-11-18 之后上市的期权新品种：上期所铸造铝合金（ad，2025-06-10）、胶版印刷纸（op，2025-09-10）、瓦楞原纸（cm，2026-12-18），大商所纯苯（bz，2025-07-08），郑商所丙烯（PL，2025-07-22），广期所铂（pt，2025-11-28）、钯（pd，2025-11-28）与氢氧化锂（li，2026-11-27）
2. 交易时间表补上郑商所瓶片（PR）期权，原先漏了这一行；上市时间表把郑商所的“二甲苯期权”统一为“对二甲苯期权”，与交易时间表和接口参数一致
3. `akshare/option/option_commodity.py` 补上大商所纯苯期权（bz）的品种映射，`option_vol_gfex` 的行权品种映射补上铂（pt）、钯（pd）、氢氧化锂（li），并更新 `option_hist_shfe`、`option_vol_shfe`、`option_hist_gfex`、`option_vol_gfex` 的 symbol 说明；顺带修正 `option_hist_czce` 文档里的“丙烯期货”笔误并去掉重复的短纤期权分支

(v1-20-84)=
### 1.20.84 docs: add stock basic info tables

1. 在 `docs/data/stock/stock.md` 概览页新增“股票基础信息”一节，补充股票交易所、交易时间、板块与代码规则、涨跌幅限制与交易制度四张表，与期货文档的“期货基础信息”对应
2. 交易时间涵盖 A 股（集合竞价、连续竞价、收盘集合竞价）、科创板与创业板盘后固定价格交易、港股（开市前、持续交易、收市竞价）和美股（盘前、常规、盘后）；板块与代码规则涵盖上交所、深交所、北交所、港股和美股，北交所按 2025-10-09 全面启用 920 号段的现状整理

(v1-20-83)=
### 1.20.83 docs: update futures basic info for new varieties

1. `docs/data/futures/futures.md` 的期货品种表与交易时间表更新到 2026-12-19，补上 2024-11-18 之后上市的新品种：上期所铸造铝合金（ad，2025-06-10）、胶版印刷纸（op，2025-09-10）、瓦楞原纸（cm，2026-12-18），大商所纯苯（bz，2025-07-08），郑商所丙烯（pl，2025-07-22），广期所铂（pt）、钯（pd，2025-11-27）与氢氧化锂（li，2026-11-26）
2. 交易时间表补上上述品种的集合竞价、日盘与夜盘时段；铂、钯、氢氧化锂暂无夜盘。同时修正瓶片（PR）的集合竞价，原先只写了 08:55-09:00，漏了夜盘的 20:55-21:00
3. `akshare/futures/cons.py` 的 `market_exchange_symbols["shfe"]` 与 `symbol_var.py` 的品种中英文对照补上瓦楞原纸（CM），此前代码里没有收录该品种

(v1-20-82)=
### 1.20.82 feat: add 25 Eastmoney overseas macro interfaces

1. 新增 21 个美国宏观接口，数据来自东方财富经济数据一览的 `RPT_ECONOMICVALUE_USA` 报表：`macro_usa_ism_pmi_em`、`macro_usa_ism_services_pmi_em`、`macro_usa_non_farm_em`、`macro_usa_unemployment_rate_em`、`macro_usa_gdp_mom_em`、`macro_usa_cpi_mom_em`、`macro_usa_core_cpi_mom_em`、`macro_usa_core_cpi_yoy_em`、`macro_usa_ppi_mom_em`、`macro_usa_core_ppi_mom_em`、`macro_usa_core_ppi_yoy_em`、`macro_usa_retail_sales_mom_em`、`macro_usa_retail_sales_ex_auto_mom_em`、`macro_usa_housing_starts_em`、`macro_usa_existing_home_sales_em`、`macro_usa_durable_goods_orders_mom_em`、`macro_usa_trade_balance_em`、`macro_usa_michigan_consumer_sentiment_em`、`macro_usa_cb_consumer_confidence_em`、`macro_usa_fed_funds_target_upper_em`、`macro_usa_fed_funds_target_lower_em`。1.20.62 移除停更的金十美国宏观接口后，美国宏观只剩 3 个接口，这一批补上非农、失业率、CPI、PPI、ISM、GDP、零售、房地产和联邦基金利率目标等常用指标
2. 新增欧元区模块 `akshare/macro/macro_euro.py` 与 4 个接口：`macro_euro_core_hicp_mom_em`、`macro_euro_gdp_yoy_em`、`macro_euro_ecb_rate_em`、`macro_euro_trade_balance_em`。上游欧盟 27 国与已停更的欧盟 28 国贸易帐共用同一个指标编号，`macro_euro_trade_balance_em` 按指标名称只取 27 国口径
3. 新接口统一返回“时间、前值、现值、发布日期”四列，时间取上游的中文报告期（如“2026年10月”“2026第2季度”），按报告期升序排列；上游最新一行的“待公布”占位（现值为空）照常保留，与现有的 `macro_usa_cpi_yoy` 一致
4. 公共取数函数放在内部的 `akshare/macro/_em_economic.py`，文档写入 `docs/data/macro/macro_usa.md` 与 `docs/data/macro/macro_other.md` 新增的“欧元区宏观”一节

(v1-20-81)=
### 1.20.81 feat: add stock_gpzy_pledge_ratio_chinaclear

1. 新增 stock_gpzy_pledge_ratio_chinaclear 接口，直接取中国结算（中登）每周公布的股票质押比例，覆盖全部 A 股，含质押笔数、无限售与有限售股份质押数量、A 股总股本和质押比例。数据自 2018-03-09 起，每个自然周只公布最后一个交易日的数据；date 为空时自动取最近一个有数据的日期，传入的日期没有数据（如周中）时抛出 InvalidParameterError 并说明原因
2. 数据源为 biz.chinaclear.cn 导出的 Excel，与网页翻页逐条读取相比只需一次请求；导出接口只认 2026.12.11 这种点分格式，写成 20261211 会返回只有表头的空模板，接口内部完成转换
3. 接口名按命名规范以数据源 chinaclear 结尾，不沿用此前建议的 _cninfo 后缀：本库的 _cninfo 专指巨潮资讯，中登的数据来自 chinaclear.cn，混用会误导使用者（#7528）

(v1-20-80)=
### 1.20.80 fix: fund_reits returns all REITs, futures_roll_yield honours the given contracts

1. fund_reits_spot_em 改为逐页获取：东方财富的 REITs 列表已增至 103 只，而此前的请求写死 pz=100，只返回第一页的 100 只，少 3 只。现在返回全部 REITs，序号连续（#7516，感谢 @adityajai119）
2. 同一问题的另一处：内部的代码与市场对照表此前也只取第一页，对不在第一页的代码调用 fund_reits_hist_em、fund_reits_hist_min_em 时会在查找市场标识处抛出 KeyError，现在这些代码都能取到历史行情
3. futures_roll_yield 同时指定 symbol1 和 symbol2 时，原先这两个合约会被持仓量最大的两个合约覆盖，例如 symbol1="RB2705"、symbol2="RB2710" 实际返回的是 RB2703 与 RB2705 之间的展期收益率。现在只要两个合约都给出就按它们计算，文档所述的“通过 symbol1 和 symbol2 自定义某两个合约”与实际行为一致；不指定这两个参数时仍取持仓量最大的两个合约（#7515，感谢 @adityajai119）

(v1-20-79)=
### 1.20.79 docs: note that 99qh stopped updating the apple and PTA inventory

1. 文档说明 futures_inventory_99 的苹果、PTA 两个品种上游已停更：99 期货网的行情页照常运行，但苹果的库存记录停在 2026-05-29（1977 条）、PTA 停在 2025-11-19，接口返回的就是上游现有的全部记录。已核对 99 期货网页自身服务端渲染的数据与本接口逐条一致，带 startDate="2026-06-01" 请求上游同样返回 0 条；同期豆一、棕榈油等品种都能取到最新交易日，东财的 futures_inventory_em 苹果数据也停在同一天且库存全为 0，郑商所仓单日报里查不到苹果，属上游不再维护该品种数据，不是本接口的解析或分页问题
2. 仅为文档说明，接口代码与返回结果均未改动，避免加上运行时告警后在 `-W error`、批量调用等场景下反而打断用户

(v1-20-78)=
### 1.20.78 fix: stop returning partial or duplicated data when the upstream fails

1. **stock_zh_ah_daily_tx 的结果不再有重复日期，升级后行数会变少。** 原先每年请求“当年至次年年底”两年的数据，相邻年份互相重叠，例如 start_year="2022"、end_year="2024" 时 984 行里有 246 行重复（2023 年整年出现两次），前复权还会带出开始年份之前的数据。现在逐个自然年请求，只保留开始年份至结束年份（均包含）的数据并按日期去重，同样的参数现在返回 738 行；start_year 与 end_year 相同时，原先报 KeyError，现在返回当年数据；上游没有返回该股票的数据节点时抛出 APIError，不再跳过
2. stock_board_concept_summary_ths：同花顺对匿名访问只开放概念时间表的前 5 页（最近添加的 50 个概念），第 6 页起返回反爬脚本，换 v 值或等待都无效。原先遇到这种页面就静默停止，文档却写着“单次返回全部概念”；现在遇到第一个被拦截的页面即停止（不再请求后面被拦截的 34 页，实测约 2 秒返回），并给出警告说明只取到了多少个概念，文档的限量说明同步更正。stock_board_concept_name_ths 用到的内部函数同样提前停止，返回的概念数不变
3. stock_board_concept_index_ths、stock_board_industry_index_ths：只把 HTTP 404（板块成立之前或尚未到来的年份）当作该年没有数据；其他无法解析的响应（如被反爬拦截）抛出 DataParsingError，不再跳过这一年、返回缺一整年的数据
4. stock_zh_a_tick_tx：原先翻页时任何异常都被当作“已到最后一页”，中途网络出错会返回残缺的分笔数据。现在只有上游返回空内容才算取完，网络错误照常抛出，无法解析的页面抛出 DataParsingError；正常情况下的结果与原先逐行一致
5. alternative_news_cctv：传入 20160203 当天原先返回 None，现在返回当天的文字稿；20160203 以前的日期央视网已无法获取文字稿（文章页只剩空壳或域名已停用），原先会逐篇请求几十秒后返回空表，现在直接抛出 InvalidParameterError。个别文章在上游已被删除时跳过并给出警告；目录里有文章却一篇都没取到时抛出 DataParsingError。文档的数据区间由 20160330 更正为 20160203
6. stock_notice_report、stock_individual_notice_report：每条公告恰好取一个代码。原先多代码的公告里没有 A 股代码时不取代码，之后按位置拼接会让后面每条公告配上错位的代码；某条公告缺少公告类型时会丢弃整页（100 条）。实测近期数据中未出现这两种情况，结果与原先一致
7. stock_sns_sseinfo：每页原先请求两次，现在只请求一次
8. fund_gold_etf_holding_js、fund_silver_etf_holding_js：上游不按 max_date 翻页时抛出 APIError，不再无限循环

(v1-20-77)=
### 1.20.77 fix: stock_ebs_lg failed after legulegu stopped returning the spread average

1. 修复 stock_ebs_lg 报 `KeyError: "['股债利差均线'] not in index"` 的问题：乐咕乐股的接口自 2026 年 12 月起不再返回 peSpreadAverage 字段，均线改由网页前端计算。现在本库按同样的算法在本地计算“股债利差均线”：取当日往前 30 个月（2.5 年，网页对非会员固定的窗口）至当日的股债利差求算术平均，保留 6 位小数，不足 30 个月时用已有的数据求平均。与上游下线该字段前返回的值核对，文档样例中 2024 年 4 月的 5 个值完全一致（#7527，感谢 @JShell07）
2. 窗口的起始日按“含边界”处理，与上游原先服务端的结果一致；乐咕乐股网页目前的图表不含边界日，在恰好有交易日落在边界的日期上，网页显示的均线与本接口相差约 1e-5，属正常
3. 乐咕乐股页面上的中证 500、上证 50、沪深 300 非金融三个指数对匿名访问返回空数据，接口仍只提供沪深 300

(v1-20-76)=
### 1.20.76 fix: bond_composite_index_cbond returned dates one day early, bound the retries of futures_spot_price

1. **bond_composite_index_cbond 返回的日期此前比实际交易日早一天，现已更正，升级后几乎每一行的 date 都会后移一天。** 原因是把中债的毫秒时间戳按 UTC 取日期，而时间戳表示的是北京时间当天零点；现在先转成 Asia/Shanghai 再取日期，与同模块的其他接口一致。例如数值 265.1502 此前标为 2026-12-06（周日），实际是 2026-12-07；修复后与 bond_index_general_cbond 的全部 6235 行日期和数值逐行一致。value 列不变；已经把旧结果保存下来的用户，请把日期整体后移一天或重新获取（#7524，感谢 @chengzuopeng）
2. futures_spot_price：生意社页面上的日期与请求的日期不一致时，原先每 3 秒重试一次且没有次数上限，接口可能一直不返回。现在每次读取都计入 5 次的上限，始终取不到请求日期的页面时给出警告并返回空表，不用其他日期的数据替代。实测生意社目前都会按请求的日期返回页面，这种情况暂时不会出现（#7525，感谢 @chengzuopeng）

(v1-20-75)=
### 1.20.75 fix: futures_spot_price returns nothing since lithium hydroxide was listed, reject incomplete pagination

1. 修复 futures_spot_price 与 futures_spot_price_daily 对 2026 年 11 月 26 日及以后的日期返回空表的问题：广州期货交易所当日上市氢氧化锂（代码 LI），生意社的现货基差页面多出一行“氢氧化锂”，品种对照表里没有它，整张表因此取不到，并被报成“连接失败”重试 5 次（#7523）。现在对照表已登记氢氧化锂，返回结果中多出 LI 一行
2. 今后生意社再新增品种而对照表尚未登记时，futures_spot_price 只跳过那一行并给出警告，其余品种照常返回；页面内容解析出错时直接抛出原始错误，不再当作连接失败重试后返回空表
3. 广州期货交易所的品种列表补上铂（PT）、钯（PD）、氢氧化锂（LI），此前只有工业硅、碳酸锂、多晶硅。受影响的接口：futures_receipt 现在返回铂、钯的注册仓单；futures_rank_sum、futures_roll_yield 等按品种取数的接口可以传入这三个品种
4. futures_receipt 请求的广期所品种当天没有仓单（如刚上市的氢氧化锂）时不再报 KeyError，只返回有仓单的品种
5. stock_dzjy_detail_em：只有上游明确返回没有数据时才抛出 InvalidParameterError；HTTP 失败、上游报错、分页信息前后不一致或收到的条数与总数对不上时抛出 APIError，不再把上游故障说成“没有记录”，也不会返回残缺的记录（#7522，感谢 @chengzuopeng）
6. stock_zh_ah_spot_em：原先按实时涨跌幅排序翻页，翻页途中排名变化会造成重复或漏行。改为按 H 股代码取数、取完再按涨跌幅排序，并校验代码不重复、总数不变；数据不完整时抛出 DataParsingError 而不是返回残缺的表，上游明确没有数据时返回带列名的空表（#7521，感谢 @chengzuopeng）
7. stock_zh_ah_spot_em 的“序号”列原先从 2 开始，现在从 1 开始

(v1-20-74)=
### 1.20.74 feat: add stock_dzjy_detail_em for the block trade history of one security

1. 新增 stock_dzjy_detail_em：东方财富网-数据中心-大宗交易-个股大宗交易明细，参数 symbol 为 6 位证券代码，返回该证券的全部大宗交易记录，列与 stock_dzjy_mrmx（每日明细）的 A 股部分一致。此前只有按日期、行业、营业部等维度统计的大宗交易接口，按个股查询只能自己从每日明细里筛（#7517）
2. A 股、B 股、基金的代码都可以查询，ETF 与 B 股的“成交额/流通市值”为空；北交所的证券在东财的这个页面上没有数据，任何没有记录的代码都抛出 InvalidParameterError，而不是返回空表
3. 同一交易日、同一买卖营业部、同价同量的多行是真实的多笔成交，不做合并；结果按交易日期升序排列

(v1-20-73)=
### 1.20.73 fix: reject huge date ranges in stock_jgdy_detail_em

1. stock_jgdy_detail_em 在 date 很早时（如 20180928，上游照常返回 2018 年以来的约 245 万条、4.9 万页）原先会悄悄发出几万个请求，现在取到第一页后发现总页数超过 2000 页（约 10 万条）就抛出 InvalidParameterError，提示改用更近的日期，建议只查询最近一个月内的数据

(v1-20-72)=
### 1.20.72 fix: fix market prefixes of stock_zh_a_hist_tx and 4 Tonghuashun finance interfaces and allow control characters in jsonish

1. 修复 stock_zh_a_hist_tx 在不带市场前缀时无法识别 689 开头（科创板 CDR）和 302 开头（创业板）代码的问题，这两类代码现在分别补上 sh、sz 前缀（#7514，感谢 adityajai119）
2. 修复 jsonish.loads 在字符串里含有制表符等控制字符时抛出 DataParsingError 的问题：JavaScript 字符串允许这些字符，原先使用的 demjson 也能解析，现在 json.loads 以非严格模式解析（#7513，感谢 adityajai119）
3. 修复同花顺财务接口 stock_financial_key_indicator_ths、stock_balance_sheet_ths、stock_profit_sheet_ths、stock_cash_flow_sheet_ths 无法识别 301、302、689 开头代码所属市场的问题：这些代码原先得到的市场代码是 0，现在 301、302 归深市，689 归沪市；股票代码不足 6 位时原先因 raise 了一个字符串而报 TypeError，现在抛出 InvalidParameterError

(v1-20-71)=
### 1.20.71 fix: fix bond_index_general_cbond interface

1. 修复 bond_index_general_cbond 在 period 不是“总值”时报 `KeyError: "['value'] not in index"` 的问题（#7512）：上游只返回所请求期限的一列，原先只认名为“总值”的那一列，现在按所请求的指标和期限直接取数。period="总值" 的返回结果与之前完全一致
2. bond_index_general_cbond 在上游没有数据时（并非每个指数都有全部的指标和期限分段，如新综合指数没有“0-3个月”等 6 个月度分段）原先报 `KeyError: 'dqcName'`，现在抛出说明原因的 APIError

(v1-20-70)=
### 1.20.70 fix!: remove 3 QVIX minute interfaces of index options that no longer have data

**不兼容的改动：移除 index_option_300index_min_qvix、index_option_1000index_min_qvix、index_option_50index_min_qvix。**

1. 移除 3 个股指期权波动率指数的分时接口 index_option_300index_min_qvix、index_option_1000index_min_qvix、index_option_50index_min_qvix：上游不再计算这三个指数，实测分时文件的 239 行里没有一个有效值（整列是 `#NAME?`）。调用旧名时会提示移除的版本
2. 对应的 3 个日线接口 index_option_300index_qvix、index_option_1000index_qvix、index_option_50index_qvix 保留，仍可取到历史数据，文档中写明数据分别止于 2026-05-29、2026-03-13、2026-05-29，之后的行为 0 或空值；6 个 ETF 期权的 QVIX 日线与分时接口不受影响
3. QVIX 日线接口的耗时说明按实测更正：数据文件约 1 MB，单独下载需要几秒到二十几秒，同时下载多份时明显变慢（4 份并发时最慢的一份用了 36 秒）；9 个日线接口共用这一个文件，同一进程内只下载一次
4. stock_jgdy_tj_em、stock_jgdy_detail_em 在 date 之后没有数据时的报错原先提示“请改用更近的日期”，方向写反了，改为“请改用更早的日期”；文档中“过早的日期会报错”的说法也已更正。实测 stock_jgdy_tj_em 的上游只保留最近一年的数据（约 2.1 万条、43 页），完整翻页两遍没有一页被拒，因此不需要像 stock_jgdy_detail_em 那样分段查询

(v1-20-69)=
### 1.20.69 fix!: remove fund_graded_nav_em, query stock_jgdy_detail_em day by day for long ranges and fix the columns of 2 interfaces

**不兼容的改动：移除 fund_graded_nav_em；futures_index_ccidx 不再带出上游的英文字段。**

1. 移除 fund_graded_nav_em（分级基金-实时数据）。分级基金已在 2020 年底全部清退，上游这个地址现在返回的是普通开放式基金：实测返回的 1 万只基金里没有一只分级基金，“市价”“折价率”两列里实际是申购状态和赎回状态。查询分级基金历史净值的 fund_graded_nav_hist_em 保留。调用旧名时会提示移除的版本
2. stock_jgdy_detail_em 在数据超过 40 页时改为按调研日期逐天查询。上游对一次查询里靠后的页码时常返回“服务器繁忙”，1.20.67 只能把它报成明确的错误；按天查询后每次查询的页数都很少，实测 date="20261112"（原先 68 页里每次有 9～13 页被拒）现在能取回全部 3384 条。40 页以内仍是一次查询，返回的列与排序不变
3. futures_index_ccidx 只返回文档列出的 6 列（日期、指数代码、收盘点位、结算点位、涨跌、涨跌幅）。上游后来增加了十多个字段，原先会连同 preSettlePrice、openingPrice 等 18 个英文字段名一起带出
4. stock_register_db 由 2 列（序号、企业名称）恢复为 14 列，增加证券代码、证券简称、经营范围、最近年度、最近一年营业收入、最近一年净利润、最近两年累计净利润、最近三年累计营业收入、最近三年累计研发投入、最近三年研发投入占比、最近三年累计经营现金流、总市值。文档原先写的“近三年营业收入-2019”一类带年份的列早已不存在，已按现在的返回结果重写；各字段的含义用上游数据核对过（三年营业收入之和、两年净利润之和、研发投入占比在所有行上都对得上）

(v1-20-68)=
### 1.20.68 docs: sync the output tables of 63 interfaces with the columns actually returned

本版只改文档与接口登记（`akshare/data/interfaces.json`），接口的参数与返回结果均不变。

按文档示例逐个调用接口，把返回的列名与文档的输出参数表对比后，同步了 63 个接口的输出参数表，同步后这些表与实际返回的列名、顺序完全一致：

1. 13 个接口的列名里有半角括号或冒号，曾被标点检查改成全角，文档因此与真实列名不符，现改回并写成行内代码，如 macro_china_central_bank_balance 的 `其中:中央政府`、stock_ipo_review_em 的 `发行数量(股)`；涉及 fund_manager_info_amac、fund_manager_classify_info_amac、macro_china_central_bank_balance、macro_china_money_supply_em、macro_china_society_traffic_volume、option_current_day_szse、option_fee_9qihuo、option_margin、stock_allotment_cninfo、stock_financial_analysis_indicator、stock_hk_financial_indicator_em、stock_ipo_review_em、stock_zh_a_gbjg_em
2. 20 个接口的个别列名与实际不符，改为实际的列名：stock_register_kcb、stock_register_cyb、stock_register_sh、stock_register_sz、stock_register_bj（“发行人全称、审核状态、证监会行业”实为“企业名称、最新状态、行业”），stock_hold_num_cninfo、stock_hold_control_cninfo、stock_hold_management_detail_cninfo、stock_cg_guarantee_cninfo（“证劵代码”实为“证券代码”），以及 energy_oil_hist、fund_overview_em、interest_rate_interbank_em、macro_china_money_supply_sina、macro_china_passenger_load_factor、option_hist_czce、option_sse_daily_sina、stock_comment_detail_zhpj_lspf_em、stock_dzjy_mrtj、stock_lhb_yybph_em、stock_management_change_ths
3. 20 个接口补上实际返回而文档没有列出的列：bond_cb_index_jsl、fund_etf_hist_sina、fund_person_fund_org_list_amac、fund_rating_all、futures_foreign_hist_sina、fx_boc_rate_sina、fx_central_parity_safe、index_hk_daily_sina、index_third_info_sw、option_contract_info_ctp、option_daily_stats_sse、stock_financial_us_analysis_indicator_em、stock_gpzy_industry_data_em、stock_hk_company_profile_em、stock_info_sh_name_code、stock_ipo_tutor_em、stock_lhb_hyyyb_em、stock_lhb_stock_detail_em、stock_sy_jz_em、stock_zh_a_cdr_hist_sina
4. 10 个接口的输出参数表按实际返回的列整张重写，去掉实际不返回的列并补上新增的列：futures_fee_ctp、index_detail_cni、index_detail_hist_cni、interest_rate_hibor_js、interest_rate_shibor_js、stock_calendar_report_baidu、stock_calendar_suspend_baidu、stock_dxsyl_em、stock_hk_security_profile_em、stock_yjkb_em
5. 没有同步的条目：列名随日期、年份或入参变化而用占位符书写的，按入参分多张表或只写“不逐一列出”的，以及东方财富 push2 行情接口（易触发限流，未实测）

(v1-20-67)=
### 1.20.67 fix!: fix 6 QVIX minute interfaces under pandas 3, report upstream refusals clearly and clean up malformed column names

**不兼容的改动：4 个接口返回的列有变化，按旧列名取列的代码需要调整。**

| 接口 | 变化 |
| --- | --- |
| futures_foreign_detail_sina | 原先返回页面上的原始表格（4 行 6 列，列名为 0～5），现在整理为 item、value 两列，每个项目一行 |
| option_hist_yearly_czce | 列名和文本单元格不再带上游补齐用的尾随空格，如 `"交易日期  "` 改为 `"交易日期"` |
| fund_graded_nav_em | 前一交易日的两列列名去掉多余的连字符，如 `2026-11-23--单位净值` 改为 `2026-11-23-单位净值` |
| futures_daily_shfe | 去掉多出的 index 列（过滤后残留的行号），与其他交易所的 futures_daily_* 一样是 symbol 开头的 12 列；futures_daily(market="SHFE") 同步变化 |

1. 修复 index_option_50etf_min_qvix、index_option_300etf_min_qvix、index_option_500etf_min_qvix、index_option_cyb_min_qvix、index_option_kcb_min_qvix、index_option_100etf_min_qvix 在 pandas 3 下的 TypeError：上游 CSV 里出现 `#NUM!` 一类的 Excel 错误值时整列被读成文本，原先往文本列里写数值会报错，现在错误值转为 NaN
2. alternative_sunrise_daily_tad、alternative_sunrise_monthly_tad 的数据源 timeanddate.com 启用了 Cloudflare 人机验证：程序访问被拒绝时原先报 `No tables found`，现在抛出说明原因的 APIError；city 不在城市列表中时原先因 `raise` 了一个字符串而报 TypeError，现在抛出 InvalidParameterError。本机实测该网站目前拒绝程序访问，这两个接口暂时取不到数据
3. stock_hsgt_institution_statistics_em、stock_hsgt_individual_detail_em：查询范围内上游没有数据时原先报 `'NoneType' object is not subscriptable`，现在抛出 APIError 并说明上游保留的日期范围（北向持股自 2024-08-19 起不再每日披露，数据止于 2024-09-30）；默认日期与文档示例改到仍有数据的范围
4. stock_jgdy_tj_em、stock_jgdy_detail_em：翻页中途上游返回“服务器繁忙”时原先报 `'NoneType' object is not subscriptable`，首页返回“服务器繁忙”时被误报成“没有该日期以来的数据”，现在都抛出说明原因的 APIError。实测机构调研详细翻到约第 50 页以后上游时常拒绝，放慢请求或重试都不能避免，因此 stock_jgdy_detail_em 的默认日期与文档示例改为更近的 20261118，并在文档中写明这一限制
5. 接口登记（`akshare/data/interfaces.json`，AKTools 的 MCP 服务据此向 AI 助手介绍接口）补上两处遗漏：research_rv_input_stock_em 在函数体内导入 stock_zh_a_hist_min_em，此前没有被标记为受东方财富 push2 限流；index_zh_daily_tx 的文档标题写作“输入参数-历史行情数据”，此前它的 3 个入参没有进入登记
6. 32 个接口补进所在模块的 `__main__` 示例调用（macro_china.py 15 个，stock_margin_bse.py 原先没有 `__main__` 块）；实盘交易页的卡片页脚改用 sphinx-design 的新写法，消除文档构建的最后一条警告

(v1-20-66)=
### 1.20.66 docs: add common index codes to index_zh_daily_sina and sync the MCP guide with AKTools

本版只有说明性的改动，接口的参数与返回结果均不变。

1. index_zh_daily_sina 的参数说明补充 5 个常见指数代码：sh000300（沪深 300）、sh000016（上证 50）、sz399001（深证成指）、sz399006（创业板指）、sh000905（中证 500），并写明返回的列为 date、open、high、low、close、volume；`ak.interface_info("index_zh_daily_sina")` 与 AKTools 的接口说明中同步可见（#7509）
2. MCP 使用指南、README 与 llms.txt 同步 AKTools 0.1.12 的 save_data 工具：以 stdio 方式接入时多一个把完整数据保存为本机 CSV 文件的工具，不受 get_data 一次最多 1000 行的限制；两种接入方式都提供 3 个只读工具，HTTP 方式不提供 save_data，完整数据通过 get_data 返回的 CSV 下载地址获取（#7503、#7506）
3. “与 AKQuant 联用”的说明更新到 AKQuant 0.3.91: AKQuant 的 MCP 服务不再自己取行情，真实行情由 AKTools 的 save_data 保存后交给 AKQuant 回测；两边默认使用同一个数据目录，不需要配置（#7505）

(v1-20-65)=
### 1.20.65 fix!: every data interface now returns a pandas.DataFrame

**不兼容的改动：12 个原先返回字符串、列表、元组或字典的接口改为返回 pandas.DataFrame，接口名与参数不变，使用返回值的代码需要调整。** 至此全部 955 个数据接口的返回值都是表格，AKTools 的 HTTP 与 MCP 服务可以统一处理。

返回值的变化：

| 接口 | 原返回值 | 现在的列 |
| --- | --- | --- |
| option_sse_list_sina | list | 到期月份 |
| option_sse_expire_day_sina | tuple | 到期日、剩余天数（一行） |
| option_cffex_hs300_list_sina、option_cffex_sz50_list_sina、option_cffex_zz1000_list_sina | dict | 品种、合约（每个合约一行，第一行为主力合约） |
| alternative_weibo_stock_time_js | dict | 代码、名称 |
| alternative_nlp_answer | str | 问题、回答（一行） |
| futures_main_contract_sina | str | 合约（每个合约一行） |
| futures_foreign_commodity_subscribe_exchange_symbol | list | 代码 |
| index_code_id_map_em | dict | 代码、市场代码 |
| futures_roll_yield | tuple | roll_yield、near_by、deferred（一行） |
| futures_position_rank_other_dce | dict | 与其他持仓排名接口相同的 12 列，所有合约合并为一张表 |

1. futures_main_contract_sina 原先返回以英文逗号连接的字符串，可直接传给 futures_zh_contract_realtime_sina；现在请用 `",".join(df["合约"])` 连接后再传入
2. 4 个接口在特定情况下返回的不是表格，现在统一：futures_roll_yield、futures_rank_sum、option_vol_gfex、futures_position_rank_other_dce 在非交易日原先返回 None 或空字典，现在返回只有列名的空表；futures_rank_sum 在交易所取数失败时原先返回 False，现在抛出 APIError；futures_receipt 的 symbols 无法解析时原先返回 None，现在抛出 InvalidParameterError
3. stock_a_code_to_symbol 是给股票代码加市场前缀的本地工具函数，常用于 `Series.apply`，仍返回字符串；它不再登记为数据接口（`ak.search`、`ak.interface_info` 与 AKTools 中不再出现），`ak.stock_a_code_to_symbol` 的调用方式不变。原先把北交所的股票代码（以 4、8、92 开头）加上 sz 前缀，现在加 bj 前缀
4. 18 个接口补上了缺失的返回值注解；新增测试，要求每个数据接口的返回值注解都是 pandas.DataFrame，今后新增的接口不能再返回其他类型
5. index_code_id_map_em 走东方财富的行情服务器且需要翻页，futures_position_rank_other_dce 走大连商品交易所（网站启用了反爬虫验证），这两个接口没有联网实测，只做了离线测试

(v1-20-64)=
### 1.20.64 feat!: add period to the 6 Sina daily quote interfaces and rename them to *_hist_sina

**不兼容的改动：新浪财经的 6 个股票日线接口新增 period 参数并改名，旧名称不再保留，调用旧名称会报 AttributeError。** 改名对照同时登记在文末的{ref}`接口更名一览表 <changelog-rename>`：stock_zh_a_daily_sina→stock_zh_a_hist_sina、stock_zh_a_cdr_daily_sina→stock_zh_a_cdr_hist_sina、stock_zh_b_daily_sina→stock_zh_b_hist_sina、stock_zh_kcb_daily_sina→stock_zh_kcb_hist_sina、stock_hk_daily_sina→stock_hk_hist_sina、stock_us_daily_sina→stock_us_hist_sina。

1. 6 个接口新增 period 参数，可选 daily（默认）、weekly、monthly，与 stock_zh_a_hist_em 的写法一致。新浪的数据源只有日线，周线、月线由日线合成：开盘价取第一个交易日，最高价、最低价取极值，收盘价取最后一个交易日，成交量、成交额、换手率为周期内之和，股本等其余列取最后一个交易日的值，日期为周期内最后一个交易日；复权时先对日线复权再合成。以 sh600000（周线 1358 根、月线 324 根）和 sh900901（周线 1705 根、月线 409 根）与新浪自己的周线、月线逐根对比，开高低收与成交量全部一致
2. 改名的原因：接口名中的 daily 表示只有日线，带 period 参数的行情接口统一叫 hist；改名后同一数据的三个来源为 stock_zh_a_hist_em、stock_zh_a_hist_sina、stock_zh_a_hist_tx
3. **参数顺序有变化**：period 排在 symbol 之后，与东方财富的接口相同。stock_zh_a_hist_sina、stock_zh_b_hist_sina、stock_zh_a_cdr_hist_sina 按位置传 start_date、end_date 的代码需要调整，按关键字传参的代码只需改接口名；period 不是可选值时抛出 InvalidParameterError，不会被当成日期悄悄执行
4. period 不为 daily 时，start_date、end_date 按合成后的日期筛选，首尾两根 K 线仍包含所在周期的全部交易日；adjust 为 qfq-factor、hfq-factor（返回复权因子）时只能使用 period="daily"，否则抛出 InvalidParameterError
5. period="daily" 时返回结果与改名前相同
6. README 与 llms.txt 的示例改用 stock_zh_a_hist_sina；数据字典中“建议切换为 stock_zh_a_hist_em（访问无限制）”的说法已过时（东方财富的行情接口有访问频率限制），删除
7. README 移除 Plot 一节的 mplfinance 绘图示例

(v1-20-63)=
### 1.20.63 fix!: remove the qhkch client and 2 dead interfaces, fix interfaces that silently returned an empty table

**不兼容的改动：移除 pro_api、set_token、get_token 与 2 个上游已没有数据的接口，调用会报 AttributeError。**

移除的内容：

- pro_api、set_token、get_token：这三个函数是第三方付费期货数据服务“奇货可查”（qhkch.com）的客户端，与 AKShare 的公开数据接口无关，文档中也从未介绍；set_token 把令牌以明文保存在用户主目录的 tk.csv 中。仍需使用该服务的用户请直接按其接口文档用 requests 调用；已保存的 tk.csv 不会被自动删除，可自行删除
- fund_lcx_rank_em（理财型基金排行）：天天基金已没有理财型基金的数据，接口一直返回空表
- index_detail_hist_adjust_cni（国证指数历史调样）：国证指数网站对所有指数都返回“样本历史调样文件不存在”

修复与说明（均为全量实测中“没有报错但返回空表”的接口）：

1. fund_fee_em：默认的 indicator="认购费率" 落入了未处理的分支，返回空表。现在按网页上的栏目名取表，“认购费率”“申购费率”等都能返回；各基金公布的栏目不同，传入该基金没有的栏目时抛出 InvalidParameterError 并列出可选的栏目
2. stock_institute_recommend：默认的 symbol="投资评级选股" 对应的是一个需要先填写筛选条件的页面，不带条件时只有表头。默认值改为“最新投资评级”，“投资评级选股”不再是可选值，传入时抛出 InvalidParameterError
3. option_sse_min_sina、stock_sns_sseinfo、alternative_air_quality_hist_zhenqi 的接口本身正常，是文档示例的参数取不到数据：期权合约已到期、该公司近一个月没有回复、小时数据只保留约两周。示例换成可用的参数，并在“限量”中写明何时返回空表
4. stock_ipo_benefit_ths 返回空表是因为同花顺的页面目前本身没有数据，接口未改动；fund_value_estimation_em 在非交易日排查，按类型筛选时上游返回“暂无数据”，未能确认是否正常，接口未改动
5. 接口总数由 958 个变为 956 个

(v1-20-62)=
### 1.20.62 fix: report Baidu risk control in fx_quote_baidu, register 6 more alternatives and update README

1. fx_quote_baidu：百度股市通对该接口启用了风控校验，不带有效 acs-token 的请求被拒绝，接口此前不报错、只返回一个没有列的空表。现在抛出 APIError 并说明需要从浏览器复制 acs-token 传入；带有效 token 时的行为没有实测
2. 同类接口对照表新增 6 组单向替代，东方财富行情接口被限流时可改用：fund_etf_hist_min_em、fund_lof_hist_min_em、fund_reits_hist_min_em→stock_zh_a_hist_min_sina；fund_reits_hist_em→fund_etf_hist_sina、stock_zh_a_daily_sina；bond_repo_hist_em→stock_zh_a_daily_sina；bond_cb_comparison_em→bond_cb_jsl。新浪的接口虽以 stock_zh_a 命名，实测传入带市场前缀的 ETF、LOF、REITs、质押式回购代码（如 sh510300、sh508097、sh204001）可以正常返回；列名为英文、代码需带市场前缀，与东方财富的接口用法不同。可转债的分时行情没有登记：新浪返回的可转债分钟数据停在 2025 年 1 月
3. `ak.search`：多个查询词只命中其中一个时，命中第一个词（多为品种，如“可转债”）的接口排在命中后面的词（多为数据类型，如“实时行情”）的接口之前。例如“可转债 实时行情”的第三条起此前是生猪、黄金的实时行情，现在是其他可转债接口
4. README 新增“Interface names”与“Upgrading from a version before 1.20.41”两节，说明接口命名规则、15 个类目、近期的接口改名以及旧名称如何查到新名称；搜索示例的输出按现在的结果更新

(v1-20-61)=
### 1.20.61 fix: improve ak.search ranking and complete source URLs, parameter notes and titles

1. `ak.search` 的查询词是证券代码（5 位以上的数字，可带 sh、sz 等市场前缀）时不再参与匹配：此前 `ak.search("600519")` 会按数字片段命中描述里的年份与日期，返回 110 个无关接口，现在返回空结果；证券代码与其他词一起出现时不影响其他词的匹配
2. 分数相同的接口不再按名称的字母顺序排列，而是股票在前、境内市场在前、名称较短（更通用）的在前。例如“贵州茅台 日线”里的证券名称无法识别，所有带“日线”的接口同分，此前排在最前的是可转债与 ETF 的日线，现在是 stock_zh_a_hist_em
3. 新增同义词：CPI、PPI、GDP、PMI 与其中文全称，“股票列表”与股票代码表，“成分股”与“成份股”。搜索 CPI、GDP 时中国的指标排在第一位（此前是美国、加拿大的指标），“股票列表”的第一条是 stock_info_a_code_name
4. 没有按词命中时用连续字符片段兜底的分数打五折，且只对没有打空格的中文查询使用，不再让片段命中盖过按词的命中；纯英文的查询词按整词匹配
5. futures_trading_rule_gtja 的描述此前写的是“交易日历数据表”，实际内容是各品种的保证金比例、涨跌停板幅度、合约乘数等交易参数，已更正；搜索“交易日历”时它不再排在 calendar_trade_date_hist_sina 前面
6. `ak.interface_info` 传入写错的接口名时，候选改为按字符相似度查找
7. 9 个接口的文档“目标地址”写的是“各交易所网站”等文字而不是网址，已补上；10 个参数的函数说明里没有参数说明、6 个接口的函数说明没有标题或标题与网址的顺序颠倒，已补全。这些内容会显示在 AKTools 的接口说明里
8. 本次没有改动任何接口的取数逻辑

(v1-20-60)=
### 1.20.60 fix: fix index_hist_csindex interface

1. 修复 index_hist_csindex（1.20.44 之前名为 stock_zh_index_hist_csindex）在查询区间内没有数据时报 `ValueError: Length mismatch: Expected axis has 0 elements, new values have 16 elements` 的问题，现在返回带列名的空表（[#7501](https://github.com/akfamily/akshare/issues/7501)）。中证指数网站的这份数据通常滞后一到两个交易日，只查询最近一个交易日时常常没有数据，可改为查询一段区间后取最后一行
2. 该接口改为按上游字段名映射列名，上游增加字段时不再错列；end_date 的默认值改为近期日期

(v1-20-59)=
### 1.20.59 docs: sync the MCP pages with AKTools 0.1.9

1. AKTools 0.1.9 已发布：使用已更名或已移除的旧接口名时，HTTP 接口的 404 给出新的请求地址，MCP 的 describe_interface 与 get_data 给出现在的接口名，search_interfaces 把现在的名称排在第一位；它要求 AKShare 不低于 1.20.58。MCP 文档与 llms.txt 补充这一说明

(v1-20-58)=
### 1.20.58 feat: expose rename data as ak.renamed_info and rank the new name first when searching an old name

1. 新增 `ak.renamed_info(name)`：以字典返回旧接口名的去向，包含状态（renamed 或 removed）、现在的名称、更名或移除的版本与对应的文档地址；不是旧接口名时返回 None。1.20.55 加入的报错提示是成句的文字，面向 Python 调用；AKTools 的 HTTP 接口与 MCP 服务需要按各自的场景组织提示，因此把同一份数据公开出来
2. `ak.search` 的查询里出现已更名的旧接口名时，它现在的名称排在第一位。此前按名称片段打分，`ak.search("stock_zh_a_hist")` 的前两条是新浪的分钟接口和腾讯的日线接口，stock_zh_a_hist_em 排在第三；新旧名称没有共同片段时（如 macro_china_shibor_all 改为 interest_rate_shibor_js）则完全搜不到
3. 接口检索文档新增“旧接口名查询”一节

(v1-20-57)=
### 1.20.57 fix: refresh the stale default dates of 53 interfaces

1. 53 个接口的 69 个日期参数的默认值还停留在 2022 年及以前，现在改为近期的日期：交易日改为 2026-11-13，报告期改为 2026-09-30，月份改为 2026-10，年份改为 2025；成对的起止日期保持原来的跨度（最长一年）。只影响不传日期参数时的结果，显式传入日期的调用不受影响。涉及的接口：alternative_air_quality_watch_point_zhenqi、alternative_billionaires_hist_bloomberg、alternative_movie_boxoffice_yearly_first_week_yien、bond_cash_summary_sse、bond_cb_issue_cninfo、bond_china_yield、bond_corporate_issue_cninfo、bond_deal_summary_sse、bond_local_government_issue_cninfo、bond_treasury_issue_cninfo、energy_oil_detail、fund_report_industry_allocation_cninfo、fund_report_stock_cninfo、futures_daily、futures_daily_cffex、futures_daily_czce、futures_daily_gfex、futures_daily_shfe、futures_rank_table_cffex、futures_spot_price_daily、index_analysis_daily_sw、index_analysis_weekly_sw、interest_rate_repo_hist_cm、option_hist_czce、option_hist_yearly_czce、option_sse_codes_sina、option_sse_expire_day_sina、research_fred_md、research_fred_qd、stock_area_summary_szse、stock_cg_equity_mortgage_cninfo、stock_cg_guarantee_cninfo、stock_cg_lawsuit_cninfo、stock_dzjy_mrmx、stock_dzjy_mrtj、stock_gdfx_free_holding_change_em、stock_gdfx_free_holding_detail_em、stock_gdfx_free_holding_statistics_em、stock_gdfx_holding_change_em、stock_gdfx_holding_statistics_em、stock_gdfx_top_10_em、stock_hold_num_cninfo、stock_industry_pe_ratio_cninfo、stock_lhb_hyyyb_em、stock_margin_underlying_info_szse、stock_notice_report、stock_report_fund_hold、stock_report_fund_hold_detail、stock_restricted_release_summary_em、stock_yjbb_em、stock_yjkb_em、stock_yjyg_em、stock_yysj_em
2. 其中 4 个接口按原默认值调用已经报错或返回空表，更新后恢复正常：alternative_air_quality_watch_point_zhenqi、futures_daily_czce、option_sse_codes_sina、stock_industry_pe_ratio_cninfo
3. 每个接口都按新旧默认值各实测了一次，只采纳新默认值能返回数据的；另有 14 个接口换成近期日期后取不到数据（数据按月末或特定日期发布、当日尚未披露，或接口本身因大连商品交易所反爬虫等原因不可用），保持原默认值不变
4. 表示“全部历史”的边界默认值（如 19700101、20500101）和只有开始日期过期的接口没有改动

(v1-20-56)=
### 1.20.56 docs: document the last 32 undocumented interfaces and expose output fields of 52 more

1. 为最后 32 个没有数据字典条目的接口补充文档，至此全部 958 个接口都有描述、输入参数、输出参数与示例。其中 27 个的输出参数与数据示例取自 2026-11-14 的实测；fund_reits_hist_min_em、index_code_id_map_em、research_rv_input_stock_em 请求东方财富 push2，stock_classify_sina、stock_us_name_sina 需翻页数分钟，这 5 个没有实测，输出参数按代码填写，没有数据示例
2. 52 个接口的文档按入参分别列出多张输出参数表（如“输出参数-A股”“输出参数-1分钟数据”），或在标题与表格之间夹有说明文字，接口元数据因此取不到它们的返回字段，`ak.interface_info` 与 AKTools 的 MCP 服务里这些接口的 outputs 为空，其中包括 stock_zh_a_hist_em、stock_zh_a_daily_sina。现在多张表按出现顺序合并；现有接口的 outputs 全部不为空
3. option_hist_czce 的文档把列名 `成交量(手)`、`成交额(万元)` 写成了全角括号，与实际返回的列名不符，已更正。数据字典里含半角括号的列名用行内代码书写
4. 本次只改文档与接口元数据的生成脚本，接口代码未改动

(v1-20-55)=
### 1.20.55 feat: tell the new name when a renamed or removed interface is called

1. 调用已更名的旧接口名时，报错信息给出新名称与更名的版本，例如 `ak.stock_zh_a_hist(...)` 报 `AttributeError: stock_zh_a_hist 已在 1.20.46 更名为 stock_zh_a_hist_em，请改用 ak.stock_zh_a_hist_em`，不再只是 `module 'akshare' has no attribute 'stock_zh_a_hist'`。覆盖接口更名一览表中的 405 个旧名称，包括 1.20.31 改名的 get_ 系列等更早的记录；多次改名的旧名称直接指向现在的名称
2. 调用已移除的接口时，报错信息给出移除的版本与对应的更新日志链接，原因与替代接口在该版本的更新日志里。覆盖 1.20.41 以来移除的 120 个名称
3. 名称拼写错误时，报错信息列出相近的接口名
4. `ak.interface_info` 传入旧名称时同样给出新名称或移除的版本，AKTools 的 MCP 服务通过它查询接口，因此 AI 助手使用旧名称时也能得到提示
5. 仍然只是报错，不会把旧名称转到新接口：部分接口在改名的同时调整了参数或返回的列，自动转发会让错误更隐蔽。`from akshare import 旧名称` 这种写法由 Python 报 ImportError，其信息无法定制，可改用 `ak.旧名称` 查看提示
6. 对照数据 akshare/data/renames.json 由 scripts/build_registry.py 根据接口更名一览表与 scripts/registry_removed.json 生成，并由 CI 校验是否同步；只在访问不存在的名称时读取，对正常调用没有开销

(v1-20-54)=
### 1.20.54 fix!: fix 9 interfaces broken by upstream changes and remove 11 dead or duplicate interfaces

**不兼容的改动：移除 11 个数据源已下线、停更或重复的接口，调用会报 AttributeError。**

移除的接口：

- stock_hsgt_hold_stock_em（沪深港通持股-个股排行）：东方财富对应的报表对任何市场、任何日期都返回“服务器繁忙”，已停止服务
- stock_hsgt_board_rank_em（沪深港通持股-板块排行）：北向资金自 2024-08-19 起不再披露每日持股，该报表的数据停在 2024-08-16
- energy_carbon_sz、energy_carbon_eu（深圳碳排放交易所的国内碳情、国际碳情）：网站连接超时，HTTPS 证书也已失效
- energy_carbon_gz（广州碳排放权交易中心）：网站启用了防火墙，程序请求一律被拦截。碳排放数据可改用 energy_carbon_bj、energy_carbon_hb
- index_yw（义乌小商品指数）：周价格指数返回空数据，月价格指数与景气指数停在 2025 年 5 月
- index_kq_fz（柯桥纺织品指数）：网站改版后数据需要登录才能查看。柯桥时尚指数 index_kq_fashion 不受影响
- index_eri（浙江省排污权交易指数）：网站域名已无法解析
- index_news_sentiment_scope（数库 A 股新闻情绪指数）：网站证书失效且请求超时
- stock_concept_cons_futu（富途牛牛概念板块成份股）：接口改为需要页面脚本计算的签名，程序请求返回网页而不是数据
- stock_staq_net_stop（两网及退市）：与 stock_zh_a_stop_em 请求的是东方财富的同一个板块，且只返回其中的代码与名称两列，请改用 stock_zh_a_stop_em

修复的接口：

1. stock_hot_deal_xq、stock_hot_follow_xq、stock_hot_tweet_xq、stock_inner_trade_xq 报“returned invalid JSON”：雪球的数据接口要求带有访问首页时下发的匿名 cookie，现在先用同一个会话访问首页
2. bond_debt_nafmii 报 `JSONDecodeError`：交易商协会网站的防火墙拦截不带页面来源的请求，补上请求头
3. futures_spot_sys 报 `AttributeError: 'NoneType' object has no attribute 'find_all'`：生意社对程序请求先返回一段设置 cookie 的脚本，改为以浏览器指纹请求
4. stock_new_gh_cninfo 报 `Length mismatch`：近期没有新股过会记录时上游返回空列表，现在返回带列名的空表
5. bond_info_cm_query 按默认参数报 `KeyError: 'bondRtngShrt'`：中国货币网的查询条件里已没有“评级等级”，该选项取消，默认改为“债券类型”
6. stock_hsgt_stock_statistics_em：北向、沪股通、深股通持股的报表已停止服务，原先报 `TypeError: 'NoneType' object is not subscriptable`，现在抛出 APIError 并说明原因；南向持股正常，默认参数与文档示例改为南向持股
7. 以上 9 个接口均已实测；至此 1.20.51 起对全部接口做的实测中发现的问题都已处理，没有覆盖的是请求东方财富 push2 的 97 个接口、大连商品交易所的接口（被反爬虫拦截）和基金业协会的接口
8. 接口总数由 969 个变为 958 个；按位置赋列名的写法降至 451 处

(v1-20-53)=
### 1.20.53 fix!: return a table instead of a dict from 9 futures interfaces and translate upstream field names of 5 interfaces

**不兼容的改动：9 个期货接口的返回值由字典改为表格，5 个接口的列名由上游的英文字段改为中文。按键取值或按旧列名取列的代码需要修改。**

返回值由“以合约或品种为键、表格为值的字典”改为一张表（pandas.DataFrame）：

- 会员成交持仓排名 futures_rank_table_cffex、futures_rank_table_czce、futures_rank_table_shfe、futures_rank_table_dce、futures_position_rank_dce、futures_position_rank_gfex：各合约的排名纵向合并，每行是一个合约的一个名次，合约代码在 symbol 列、品种代码在 variety 列，原来的字典键即 symbol 列的取值。6 个接口统一为相同的 12 列和列顺序；原先需要 `result["IF2611"]` 的地方改为 `df[df["symbol"] == "IF2611"]`
- 仓单日报 futures_warehouse_receipt_czce、futures_warehouse_receipt_shfe、futures_warehouse_receipt_gfex：各品种的仓单合并为一张表，品种在“品种”列。郑州商品交易所各品种公布的栏目不同（年度、等级、品牌、产地、提货地点等），返回各品种栏目的并集，某品种没有的栏目为空值

列名改为中文：

| 接口 | 旧列名 | 新列名 |
| ---- | ------ | ------ |
| interest_rate_lpr_em | TRADE_DATE、LPR1Y、LPR5Y、RATE_1、RATE_2 | 日期、1年期LPR、5年期以上LPR、短期贷款利率、中长期贷款利率 |
| option_risk_indicator_sse | TRADE_DATE、SECURITY_ID、CONTRACT_ID、CONTRACT_SYMBOL、DELTA_VALUE、THETA_VALUE、GAMMA_VALUE、VEGA_VALUE、RHO_VALUE、IMPLC_VOLATLTY | 交易日期、合约编码、合约交易代码、合约简称、Delta、Theta、Gamma、Vega、Rho、隐含波动率 |
| energy_oil_detail | V_0、V_92、V_95、V_89；ZDE_*；QE_* | 0号柴油、92号汽油、95号汽油、89号汽油；后接“涨跌”；后接“调整前价格” |
| stock_financial_hk_report_em | SECUCODE、SECURITY_CODE、SECURITY_NAME_ABBR、ORG_CODE、REPORT_DATE、DATE_TYPE_CODE、FISCAL_YEAR、STD_ITEM_CODE、STD_ITEM_NAME、AMOUNT、STD_REPORT_DATE | 证券代码、股票代码、股票简称、机构代码、报告期、报告期类型代码、财年截止日、项目代码、项目名称、金额、标准报告期 |
| stock_financial_us_report_em | SECUCODE、SECURITY_CODE、SECURITY_NAME_ABBR、REPORT_DATE、REPORT_TYPE、REPORT、STD_ITEM_CODE、AMOUNT、ITEM_NAME | 证券代码、股票代码、股票简称、报告期、报告类型、报告期名称、项目代码、金额、项目名称 |
| futures_warehouse_receipt_shfe | VARNAME、REGNAME、WHABBRNAME、WRTWGHTS、WRTCHANGE、ROWSTATUS | 品种、地区、仓库、期货仓单、增减、行类型 |

1. 字典不是表格，经 AKTools 的 HTTP 接口与 MCP 服务无法返回；现在全库的数据接口只剩工具类接口（主力合约代码、到期月份列表等）返回字符串或列表
2. futures_rank_table_czce 的成交量、持仓量等列此前是带千分位逗号的文本，现在转换为数值
3. futures_warehouse_receipt_shfe 的“行类型”列取值为明细、合计、总计，对应原 ROWSTATUS 的 0、1、2
4. futures_rank_sum、futures_rank_sum_daily 在内部使用排名明细，结果不受影响，已实测
5. stock_financial_analysis_indicator_em、stock_financial_hk_analysis_indicator_em、stock_financial_us_analysis_indicator_em 的列名没有改：A 股的接口返回 141 列，其中约 95 列是银行、保险、券商的专项指标，文档没有对应的中文说明，只翻译一部分会造成中英文混杂，因此三个接口都保留东方财富的原始字段名，字段含义见各自的文档
6. 除被反爬虫拦截的大连商品交易所 2 个接口外，其余 12 个接口已按新的文档示例实测，输出参数与数据示例已按实测结果重写；futures_warehouse_receipt_shfe 另测了 2020 年的旧数据格式，futures_rank_table_cffex 测了非交易日返回空表

(v1-20-52)=
### 1.20.52 fix!: unify parameter names across 31 interfaces and remove the 5 CurrencyScoop interfaces

**不兼容的改动：31 个接口的参数改名，其中 5 个接口的 symbol 含义改变；5 个需要付费密钥的 CurrencyScoop 接口移除。按旧参数名以关键字方式调用会报 TypeError，请按下面的对照修改。**

参数改名（左为旧参数，右为新参数）：

| 接口 | 旧参数 | 新参数 |
| ---- | ------ | ------ |
| stock_fund_flow_individual_hist_em、stock_institute_hold_detail、stock_ipo_info、stock_main_stock_holder | stock | symbol |
| futures_rank_sum_daily、futures_spot_price_daily、futures_roll_yield_bar | start_day、end_day | start_date、end_date |
| futures_roll_yield、futures_roll_yield_bar | var | symbol |
| option_hist_czce、option_hist_dce、option_hist_gfex、option_hist_shfe、option_vol_gfex、option_vol_shfe、option_lhb_em | trade_date | date |
| stock_zh_kcb_report_em | from_page、to_page | start_page、end_page |
| fund_cf_em、fund_fh_em | typ | fund_type |
| futures_rank_sum、futures_rank_sum_daily、futures_rank_table_cffex、futures_rank_table_dce、futures_rank_table_shfe、futures_position_rank_dce、futures_position_rank_gfex、futures_receipt、futures_spot_price、futures_spot_price_daily | vars_list | symbols |
| stock_financial_report_sina | stock、symbol | symbol、indicator |
| stock_financial_hk_report_em、stock_financial_us_report_em | stock、symbol、indicator | symbol、indicator、period |
| fund_hk_fund_hist_em | code、symbol | symbol、indicator |
| stock_individual_notice_report | security、symbol、begin_date | symbol、indicator、start_date |

1. 全库约定 symbol 表示证券或品种代码、date 表示交易日、start_date 与 end_date 表示起止日期、start_page 与 end_page 表示起止页，上表前 6 行的接口此前各用各的写法，现在统一
2. 期货的品种参数由 vars_list 改为 symbols，并由列表改为文本：多个品种用英文逗号分隔，如 `symbols="CU,NI"`，不区分大小写，默认为空表示全部品种；为兼容旧代码仍接受列表。此前这个参数只能传列表，经 AKTools 的 HTTP 接口无法传入
3. 上表后 4 行的 5 个接口原先用 symbol 表示报表类型、公告类型或数据类型，代码另用 stock、code、security，与全库的约定相反。现在 symbol 为代码，类型改用 indicator；港股与美股财报原来的 indicator（年度、报告期等）改为 period。**旧代码如果写的是 `symbol="资产负债表"`，升级后不会因参数名报错**，为避免把它当成代码发给上游，这 5 个接口在 symbol 是报表类型等旧取值时抛出 InvalidParameterError 并给出新的写法
4. stock_individual_notice_report 的 symbol 此前没有默认值，现在默认为 "300237"
5. 移除 currency_latest、currency_history、currency_time_series、currency_currencies、currency_convert（1.20.48 起名为 fx_latest_currencyscoop、fx_hist_currencyscoop、fx_time_series_currencyscoop、fx_currencies_currencyscoop、fx_convert_currencyscoop）：数据来自 CurrencyScoop，必须自备付费的 API 密钥才能调用，本项目无法验证也无法保证可用。汇率数据可改用 fx_realtime_em、fx_hist_em、fx_boc_rate_sina、fx_central_parity_safe
6. 除请求东方财富 push2 的 stock_fund_flow_individual_hist_em 与被反爬虫拦截的 3 个大连商品交易所接口（option_hist_dce、futures_rank_table_dce、futures_position_rank_dce）外，其余 27 个改了参数的接口已按新的文档示例逐一调用，返回正常；期货品种参数的文本、列表、小写、带空格等写法，以及 5 个接口对旧用法的报错也已验证
7. 接口总数由 974 个变为 969 个；按位置赋列名的写法降至 461 处

(v1-20-51)=
### 1.20.51 fix: fix 17 interfaces found broken by a full run of the documented examples

对全部接口按文档示例做了一次实测（848 个，不含东方财富 push2、大连商品交易所、基金业协会与需要密钥的接口），本版本修复其中原因明确的一批：

1. 修复 fund_etf_scale_szse、stock_sgt_reference_exchange_rate_szse、stock_sgt_settlement_exchange_rate_szse 报 `TypeError: Expected file path name or file-like object, got <class 'bytes'> type` 的问题：新版 pandas 的 read_excel 不再接受字节串
2. 修复 futures_to_spot_shfe、futures_delivery_shfe 连接失败的问题：上海期货交易所的旧域名 tsite.shfe.com.cn 已无法解析，改用 www.shfe.com.cn 下的新地址；新地址返回的字段顺序与原来不同，改为按字段名映射列名；默认月份与文档示例改为近期月份
3. 修复 option_hist_gfex 报 `KeyError: "['隐含波动率'] not in index"` 的问题：广州期货交易所已不再返回隐含波动率，该列随之取消，其余 16 列不变
4. 修复 stock_industry_clf_hist_sw 报 `SSLError` 的问题：申万宏源研究所的服务器不发送中间证书，该接口此前没有使用申万其他接口共用的会话
5. stock_sy_em、stock_sy_hy_em、stock_sy_jz_em、stock_sy_yq_em（商誉）与 stock_jgdy_detail_em、stock_jgdy_tj_em（机构调研）：东方财富只保留近期的数据，原默认日期与文档示例已查不到，报 `TypeError: 'NoneType' object is not subscriptable`。默认日期与示例改为近期日期；查不到数据时抛出 InvalidParameterError 并给出上游的提示
6. stock_intraday_sina、option_sse_codes_sina、futures_contract_detail_em 的文档示例使用了已过期的日期、到期月份或合约，按示例调用会报错，已换成可用的参数并更新数据示例；futures_contract_detail_em 的默认合约改为 v2701F。futures_inventory_em 此前只接受小写的品种代码，文档示例的 `symbol="A"` 会报 `ValueError`，现在品种代码不区分大小写
7. 实测中另有约 20 个接口因上游改版或下线而报错，尚在逐个排查，将在后续版本修复或移除

(v1-20-50)=
### 1.20.50 docs: sync the MCP pages with AKTools 0.1.8

1. AKTools 0.1.8 已随 AKShare 1.20.41～1.20.48 的接口改名更新，并要求 AKShare 不低于 1.20.48；MCP 文档与 llms.txt 补充这一版本要求
2. MCP 文档中 CSV 下载地址的示例仍是旧接口名 stock_zh_a_daily，改为 stock_zh_a_daily_sina。此前批量改名时跳过了以斜杠开头的接口名，这是唯一遗漏的一处，其余文档已复查

(v1-20-49)=
### 1.20.49 feat: register stock_margin_sse and stock_margin_sse_js as equivalent interfaces

1. 同类接口对照表新增一组：stock_margin_sse（上海证券交易所）与 stock_margin_sse_js（金十数据）。两者都是上交所融资融券汇总数据，实测列的含义与单位一致、数值相同；`ak.interface_info` 的 alternatives 字段和 AKTools 的 MCP 服务会把它们互相列为备选
2. 1.20.48 中调整了类目的其余接口逐一比对了描述与输出列，没有可以互相替代的：深交所的 stock_margin_szse 以亿元为单位、只返回单日数据，stock_margin_szse_js 以元为单位且不含融券卖出量与融券余量，不登记；Shibor、Hibor、LPR、上金所报告、CFTC 持仓、财新 PMI 等与现有接口的口径或字段都不相同

(v1-20-48)=
### 1.20.48 fix!: merge small categories and move 45 interfaces to the category they belong to

**不兼容的改动：接口类目由 22 个合并为 15 个，45 个接口随所属类目改名，2 个数据源已失效的接口移除，旧名称不再保留，调用旧名称会报 AttributeError；`ak.search(category=...)` 中已合并的类目名不再有结果。** 改名对照见文末的{ref}`接口更名一览表 <changelog-rename>`：qdii_a_index_jsl→fund_qdii_a_index_jsl、qdii_e_index_jsl→fund_qdii_e_index_jsl、qdii_e_commodity_jsl→fund_qdii_e_commodity_jsl、currency_convert→fx_convert_currencyscoop、currency_currencies→fx_currencies_currencyscoop、currency_latest→fx_latest_currencyscoop、currency_history→fx_hist_currencyscoop、currency_time_series→fx_time_series_currencyscoop、high_freq_sp500→index_us_sp500_min、migration_area_baidu→alternative_migration_area_baidu、migration_scale_baidu→alternative_migration_scale_baidu、bank_fjcf_table_detail→alternative_bank_penalty_nfra、nlp_answer→alternative_nlp_answer、indicator_rv_input_stock_em→research_rv_input_stock_em、indicator_rv_input_futures_sina→research_rv_input_futures_sina、indicator_yz_rv→research_yz_rv、macro_china_lpr→interest_rate_lpr_em、macro_china_shibor→interest_rate_shibor_js、macro_china_hibor→interest_rate_hibor_js、macro_china_swap_rate→interest_rate_swap_cm、macro_china_au_report→spot_sge_report_js、macro_usa_cme_metal_volume→futures_cme_metal_volume_js、macro_usa_cftc_commodity_commercial_holding→futures_cftc_commodity_commercial_holding_js、macro_usa_cftc_commodity_noncommercial_holding→futures_cftc_commodity_noncommercial_holding_js、macro_usa_cftc_currency_commercial_holding→futures_cftc_currency_commercial_holding_js、macro_usa_cftc_currency_noncommercial_holding→futures_cftc_currency_noncommercial_holding_js、macro_gold_etf_holding→fund_gold_etf_holding_js、macro_silver_etf_holding→fund_silver_etf_holding_js、macro_china_market_margin_sh→stock_margin_sse_js、macro_china_market_margin_sz→stock_margin_szse_js、macro_global_sox_index→index_us_sox_em、index_pmi_com_cx→macro_china_pmi_composite_cx、index_pmi_man_cx→macro_china_pmi_manufacturing_cx、index_pmi_ser_cx→macro_china_pmi_services_cx、index_nei_cx→macro_china_nei_cx、index_neei_cx→macro_china_neei_cx、index_bei_cx→macro_china_bei_cx、index_ci_cx→macro_china_ci_cx、index_li_cx→macro_china_li_cx、index_ti_cx→macro_china_ti_cx、index_qli_cx→macro_china_qli_cx、index_ai_cx→macro_china_ai_cx、index_cci_cx→macro_china_cci_cx、index_awpr_cx→macro_china_awpr_cx、index_neaw_cx→macro_china_neaw_cx

类目的变化（即 `ak.search`、`ak.list_categories` 中的类目与数据字典的页面）：

- qdii 并入 fund，currency 并入 fx，high_freq 并入 index，migration、bank、nlp 并入 alternative，indicator 并入 research；原数据字典页面的网址自动跳转到新页面
- 现有 15 个类目：stock、macro、fund、futures、index、option、bond、alternative、spot、fx、interest_rate、research、energy、crypto、calendar

1. 合并只有几个接口的类目（16 个接口改名）：集思录的 QDII 接口改为 fund_qdii_*_jsl；CurrencyScoop 的汇率换算接口改为 fx_*_currencyscoop，其中 currency_history 按命名规范改为 fx_hist_currencyscoop；high_freq_sp500 改为 index_us_sp500_min；百度迁徙、金融监管行政处罚（原 bank_fjcf_table_detail，fjcf 是拼音缩写，改为 alternative_bank_penalty_nfra）、智能问答归入另类数据；已实现波动率的 3 个接口归入 research
2. 原先放在宏观类目里的市场数据归到对应类目（15 个接口改名）：LPR、Shibor、Hibor、FR007 利率互换曲线归入 interest_rate；上海黄金交易所报告归入 spot；CFTC 持仓报告与 CME 贵金属成交量归入 futures；黄金、白银 ETF 持仓归入 fund；沪深融资融券报告归入 stock，改为 stock_margin_sse_js、stock_margin_szse_js；费城半导体指数归入 index。这些接口多来自金十数据的“报告”，原先因数据源相同被放在宏观里。各国央行利率决议与经济日历仍在宏观类目
3. 财新指数的 14 个接口（标普中国 PMI、新经济指数等）是宏观景气指标，由 index_*_cx 改为 macro_china_*_cx，其中 PMI 的 com、man、ser 写全为 composite、manufacturing、services。期权波动率指数（QVIX）仍在指数类目
4. 代码模块随类目移动，按子模块路径导入的代码需要修改：akshare.qdii.qdii_jsl→akshare.fund.fund_qdii_jsl、akshare.currency.currency→akshare.fx.fx_currencyscoop、akshare.high_freq.high_freq_sp500→akshare.index.index_sp500_min、akshare.migration.migration_baidu→akshare.alternative.alternative_migration_baidu、akshare.bank.bank_cbirc_2020→akshare.alternative.alternative_bank_nfra、akshare.nlp.nlp_interface→akshare.alternative.alternative_nlp、akshare.indicator.indicator_rv→akshare.research.research_rv、akshare.index.index_cx→akshare.macro.macro_china_cx、akshare.macro.macro_constitute→akshare.fund.fund_etf_holding_js；从 macro_china、macro_usa、macro_china_money 中移出的接口分别放在 interest_rate_lpr_em、interest_rate_ibor_js、interest_rate_swap_cm、stock_margin_js、spot_sge_js、index_sox_em、futures_cftc_js 模块。通过 `ak.<接口名>` 调用不受模块位置影响
5. 移除 macro_lme_inventory（金十数据-伦敦金属交易所库存报告）：金十数据该报告的数据停在 2026 年 7 月 17 日，此后不再更新，接口不报错但只返回旧数据
6. 移除 macro_china_bond_public（中国外汇交易中心-新债发行）：原数据接口返回 404，所在页面也已禁止访问
7. 修复 interest_rate_swap_cm（原 macro_china_swap_rate）报 `Length mismatch` 的问题：上游不再接受“全部”报价时刻，改为请求收盘曲线；改为按上游字段名映射列名；上游返回错误时抛出 APIError，没有数据时返回空表；默认日期与文档示例改为近期日期
8. 修复 alternative_migration_area_baidu（原 migration_area_baidu）报 `KeyError: 'value'` 的问题：百度迁徙只提供近几年且滞后 2～3 天的数据，原默认日期已查不到。现在 date 默认为空，自动取最近一个有数据的日期；指定的日期没有数据时抛出 InvalidParameterError
9. 指数数据页的章节按“股票指数、行业指数、波动率指数、情绪指数、商品与运价指数”重新排序，接口的锚点不变
10. 其余接口只改名称与位置、实现未变。45 个改名后的接口中，39 个按文档示例调用返回正常；fx_*_currencyscoop 需要 CurrencyScoop 的 API 密钥，没有实测；research_rv_input_stock_em 请求东方财富 push2 时被限流，没有取得结果；research_yz_rv 以 research_rv_input_futures_sina 的结果为输入，计算正常
11. 接口总数由 976 个变为 974 个；按位置赋列名的写法降至 464 处

(v1-20-47)=
### 1.20.47 docs: document 30 futures interfaces that had no data dictionary entry

1. 期货类目此前有 30 个接口只有函数、没有数据字典条目，在 `ak.search`、`ak.interface_info` 和 AKTools 的 MCP 服务里只有名称，没有描述、参数与返回字段。现已全部补上，条目放在期货数据页对应的小节下：展期收益率（futures_roll_yield、futures_roll_yield_bar）、注册仓单（futures_receipt）、现货价格和基差（futures_spot_price、futures_spot_price_previous、futures_spot_price_daily）、会员持仓排名（futures_rank_sum、futures_rank_sum_daily、futures_rank_table_cffex、futures_rank_table_czce、futures_rank_table_shfe、futures_rank_table_dce、futures_position_rank_other_dce）、各交易所日行情（futures_daily_cffex、futures_hist_daily_cffex、futures_daily_czce、futures_daily_shfe、futures_daily_ine、futures_daily_gfex、futures_daily_dce）、各交易所结算参数（futures_settle_cffex、futures_settle_czce、futures_settle_shfe、futures_settle_ine、futures_settle_gfex），以及 futures_hist_table_em、futures_foreign_commodity_subscribe_exchange_symbol、futures_main_contract_sina、futures_symbol_mark、futures_display_main_sina
2. 输出参数与数据示例取自 2026-11-14 的实测结果。大连商品交易所的 3 个接口（futures_rank_table_dce、futures_position_rank_other_dce、futures_daily_dce）因交易所的反爬虫验证无法获取数据，没有数据示例，输出参数参照同类接口填写
3. futures_settle_cffex 的文档注明：中金所只在结算参数调整的当日发布文件，其他日期返回空表
4. 本次只补文档，接口的代码、名称与返回值均未改动

(v1-20-46)=
### 1.20.46 fix!: add the data source suffix to 22 quote interfaces, including stock_zh_a_hist

**不兼容的改动：22 个行情接口补上数据源后缀，其中包括调用量最大的 stock_zh_a_hist（改为 stock_zh_a_hist_em），旧名称不再保留，调用旧名称会报 AttributeError，升级后请按下面的对照修改代码。** 完整对照同时登记在文末的{ref}`接口更名一览表 <changelog-rename>`：stock_zh_a_hist→stock_zh_a_hist_em、stock_zh_a_daily→stock_zh_a_daily_sina、stock_zh_a_spot→stock_zh_a_spot_sina、stock_zh_a_minute→stock_zh_a_hist_min_sina、stock_zh_a_cdr_daily→stock_zh_a_cdr_daily_sina、stock_zh_b_daily→stock_zh_b_daily_sina、stock_zh_b_spot→stock_zh_b_spot_sina、stock_zh_b_minute→stock_zh_b_hist_min_sina、stock_zh_kcb_daily→stock_zh_kcb_daily_sina、stock_zh_kcb_spot→stock_zh_kcb_spot_sina、stock_zh_ah_spot→stock_zh_ah_spot_tx、stock_zh_ah_daily→stock_zh_ah_daily_tx、stock_zh_ah_name→stock_zh_ah_name_tx、stock_hk_hist→stock_hk_hist_em、stock_hk_daily→stock_hk_daily_sina、stock_hk_spot→stock_hk_spot_sina、stock_us_hist→stock_us_hist_em、stock_us_daily→stock_us_daily_sina、stock_us_spot→stock_us_spot_sina、bond_zh_hs_daily→bond_zh_hs_daily_sina、futures_foreign_hist→futures_foreign_hist_sina、futures_foreign_detail→futures_foreign_detail_sina

1. 同一种行情往往有多个数据源，原先只有一部分接口带数据源后缀（如 stock_zh_a_hist_tx、stock_zh_a_spot_em），不带后缀的接口从名称上看不出来源：stock_zh_a_hist 来自东方财富，stock_zh_a_daily 来自新浪财经。现在所有接口都以数据源结尾：东方财富的 stock_zh_a_hist、stock_hk_hist、stock_us_hist 加 _em；新浪财经的 A 股、B 股、科创板、CDR、港股、美股的 daily 与 spot 接口，以及 bond_zh_hs_daily、futures_foreign_hist、futures_foreign_detail 加 _sina；腾讯的 A+H 股接口加 _tx
2. 新浪财经的分钟行情 stock_zh_a_minute、stock_zh_b_minute 改为 stock_zh_a_hist_min_sina、stock_zh_b_hist_min_sina，与东方财富的 stock_zh_a_hist_min_em 写法一致
3. 只改名称，参数、返回的列与实现均未变。除 3 个请求东方财富 push2 的接口（stock_zh_a_hist_em、stock_hk_hist_em、stock_us_hist_em）为避免触发限流没有实测，以及 stock_us_spot_sina 需翻 900 多页、170 秒内没有跑完外，其余 18 个接口已按文档示例逐一调用，返回正常
4. 至此接口命名整改全部完成：1.20.41～1.20.46 共改名 273 个接口，全部接口均以所属类目开头、以数据源结尾

(v1-20-45)=
### 1.20.45 fix!: rename 83 interfaces to carry their category prefix and remove 6 dead interfaces

**不兼容的改动：83 个接口因名称不以所属类目开头、数据源标记不在末尾或靠调换词序区分数据源而改名，6 个数据源已失效的接口移除，旧名称不再保留，调用旧名称会报 AttributeError。** 改名对照见文末的{ref}`接口更名一览表 <changelog-rename>`：air_city_table→alternative_air_city_table_zhenqi、air_quality_hist→alternative_air_quality_hist_zhenqi、air_quality_rank→alternative_air_quality_rank_zhenqi、air_quality_watch_point→alternative_air_quality_watch_point_zhenqi、air_quality_hebei→alternative_air_quality_hebei、car_market_cate_cpca→alternative_car_market_cate_cpca、car_market_country_cpca→alternative_car_market_country_cpca、car_market_fuel_cpca→alternative_car_market_fuel_cpca、car_market_man_rank_cpca→alternative_car_market_man_rank_cpca、car_market_segment_cpca→alternative_car_market_segment_cpca、car_market_total_cpca→alternative_car_market_total_cpca、forbes_rank→alternative_rank_forbes、fortune_rank→alternative_rank_fortune、hurun_rank→alternative_rank_hurun、index_bloomberg_billionaires_hist→alternative_billionaires_hist_bloomberg、game_hot_rank_taptap→alternative_game_hot_rank_taptap、movie_boxoffice_realtime→alternative_movie_boxoffice_realtime_yien、movie_boxoffice_daily→alternative_movie_boxoffice_daily_yien、movie_boxoffice_monthly→alternative_movie_boxoffice_monthly_yien、movie_boxoffice_yearly→alternative_movie_boxoffice_yearly_yien、movie_boxoffice_yearly_first_week→alternative_movie_boxoffice_yearly_first_week_yien、movie_boxoffice_cinema_daily→alternative_movie_boxoffice_cinema_daily_yien、news_cctv→alternative_news_cctv、sunrise_daily→alternative_sunrise_daily_tad、sunrise_monthly→alternative_sunrise_monthly_tad、stock_js_weibo_report→alternative_weibo_stock_report_js、stock_js_weibo_nlp_time→alternative_weibo_stock_time_js、amac_member_info→fund_member_info_amac、amac_member_sub_info→fund_member_sub_info_amac、amac_person_fund_org_list→fund_person_fund_org_list_amac、amac_person_bond_org_list→fund_person_bond_org_list_amac、amac_manager_info→fund_manager_info_amac、amac_manager_classify_info→fund_manager_classify_info_amac、amac_manager_cancelled_info→fund_manager_cancelled_info_amac、amac_fund_info→fund_private_fund_info_amac、amac_fund_sub_info→fund_private_sub_fund_info_amac、amac_securities_info→fund_securities_info_amac、amac_aoin_info→fund_aoin_info_amac、amac_fund_account_info→fund_account_info_amac、amac_fund_abs→fund_abs_amac、amac_futures_info→fund_futures_info_amac、sw_index_first_info→index_first_info_sw、sw_index_second_info→index_second_info_sw、sw_index_third_info→index_third_info_sw、sw_index_third_cons→index_third_cons_sw、drewry_wci_index→index_wci_drewry、spot_goods→index_commodity_price_sina、index_us_stock_sina→index_us_daily_sina、index_hog_spot_price→futures_hog_spot_price、match_main_contract→futures_main_contract_sina、tool_trade_date_hist_sina→calendar_trade_date_hist_sina、hf_sp_500→high_freq_sp500、rv_from_stock_zh_a_hist_min_em→indicator_rv_input_stock_em、rv_from_futures_zh_minute_sina→indicator_rv_input_futures_sina、volatility_yz_rv→indicator_yz_rv、rate_interbank→interest_rate_interbank_em、repo_rate_hist→interest_rate_repo_hist_cm、repo_rate_query→interest_rate_repo_query_cm、article_epu_index→research_epu_index、article_ff_crr→research_ff_crr、article_rlab_rv→research_rv_rlab、fred_md→research_fred_md、fred_qd→research_fred_qd、macro_rmb_deposit→macro_china_rmb_deposit_ths、macro_rmb_loan→macro_china_rmb_loan_ths、macro_stock_finance→macro_china_stock_financing_ths、macro_cnbs→macro_china_leverage_nifd、stock_individual_fund_flow→stock_fund_flow_individual_hist_em、stock_individual_fund_flow_rank→stock_fund_flow_individual_rank_em、stock_main_fund_flow→stock_fund_flow_main_em、stock_market_fund_flow→stock_fund_flow_market_em、stock_sector_fund_flow_rank→stock_fund_flow_sector_rank_em、stock_sector_fund_flow_summary→stock_fund_flow_sector_summary_em、stock_sector_fund_flow_hist→stock_fund_flow_sector_hist_em、stock_concept_fund_flow_hist→stock_fund_flow_concept_hist_em、stock_fund_flow_individual→stock_fund_flow_individual_ths、stock_fund_flow_concept→stock_fund_flow_concept_ths、stock_fund_flow_industry→stock_fund_flow_industry_ths、stock_fund_flow_big_deal→stock_fund_flow_big_deal_ths、futures_zh_minute_sina→futures_zh_min_sina、option_minute_em→option_min_em、option_finance_minute_sina→option_finance_min_sina、option_sse_minute_sina→option_sse_min_sina

移除的接口（均为另类数据，上游已无法访问，没有替代接口）：

- index_bloomberg_billionaires（彭博亿万富豪指数实时榜单）：彭博网站对程序访问一律返回人机验证页面。历史榜单 alternative_billionaires_hist_bloomberg 取自第三方站点，仍可使用
- xincaifu_rank（新财富 500 富豪榜）：原数据接口返回 502，新财富网站改版后不再提供该榜单的数据接口
- business_value_artist、online_value_artist（艺恩艺人商业价值、流量价值）与 video_tv、video_variety_show（艺恩电视剧集、综艺节目）：艺恩官网已改版，原数据接口返回 405。艺恩的电影票房接口不受影响

1. 另类数据类目的 27 个接口补上 alternative_ 前缀，数据源放到末尾：空气质量（真气网 zhenqi）、电影票房（艺恩 yien）、日出日落（timeanddate，tad）、乘联会汽车销量、福布斯、财富、胡润榜单、TapTap 游戏榜、新闻联播文字稿、微博舆情报告。微博舆情报告来自金十数据，原名 stock_js_weibo_report 把数据源放在了中间
2. 中国证券投资基金业协会的 14 个接口由 amac_* 改为 fund_*_amac；其中 amac_fund_info、amac_fund_sub_info 是私募基金产品公示，改为 fund_private_fund_info_amac、fund_private_sub_fund_info_amac
3. 指数、期货、利率、研究等类目的 21 个接口改为以所属类目开头：申万行业分类 sw_index_* 改为 index_*_sw；spot_goods 是新浪的商品现货价格指数，属于指数类目，改为 index_commodity_price_sina；index_us_stock_sina 是美股指数日线，改为 index_us_daily_sina；index_hog_spot_price 在期货类目，改为 futures_hog_spot_price；match_main_contract 改为 futures_main_contract_sina；tool_trade_date_hist_sina 改为 calendar_trade_date_hist_sina；回购定盘利率与拆借利率改为 interest_rate_*；article_*、fred_* 改为 research_*；已实现波动率的 3 个接口改为 indicator_*
4. 同花顺的 3 个宏观接口补上国家与数据源，改为 macro_china_rmb_deposit_ths、macro_china_rmb_loan_ths、macro_china_stock_financing_ths；macro_cnbs 是国家金融与发展实验室的宏观杠杆率，改为 macro_china_leverage_nifd
5. 资金流向接口统一为 stock_fund_flow_<对象>_<数据源>：东方财富的 8 个接口与同花顺的 4 个接口原先靠调换词序区分（如 stock_individual_fund_flow_rank 与 stock_fund_flow_individual 是同一种数据），现在分别以 _em、_ths 结尾
6. 分钟行情统一用 min，涉及 futures_zh_minute_sina、option_minute_em、option_finance_minute_sina、option_sse_minute_sina 改为 futures_zh_min_sina、option_min_em、option_finance_min_sina、option_sse_min_sina
7. 修复 alternative_air_city_table_zhenqi、alternative_air_quality_rank_zhenqi（原 air_city_table、air_quality_rank）报 `ValueError: No tables found` 的问题：真气网对不带浏览器 User-Agent 的请求返回 403
8. 修复 alternative_billionaires_hist_bloomberg（原 index_bloomberg_billionaires_hist）报 `IndexError` 的问题：数据所在的站点对不带浏览器 User-Agent 的请求返回拒绝访问页面
9. 中国证券投资基金业协会的接口（fund_*_amac）需要翻几十到几百页，途中偶发的连接中断或非 JSON 响应原先会让整次调用报 `SSLError`、`ProxyError` 或 `JSONDecodeError`，现在统一经 http.request_with_retry 重试。实测加重试前串行调用 9 个接口只有 1 个成功，加重试后 fund_member_sub_info_amac、fund_manager_info_amac、fund_manager_classify_info_amac、fund_manager_cancelled_info_amac、fund_private_sub_fund_info_amac、fund_abs_amac 均返回正常；协会网站对短时间内的大量请求仍会限制访问，请避免并发调用
10. stock_a_code_to_symbol 是为股票代码加市场前缀的工具函数，由指数模块移到 akshare/stock/other/stock_code_symbol.py，名称与用法不变
11. fx_pair_map_investing 的文档去掉“历史数据可以调用 ak.currency_history() 获取”：currency_history 取自另一个数据源，与英为财情的货币对代码不对应
12. 其余接口只改名称、实现未变。83 个改名后的接口中，9 个请求东方财富 push2 的接口（8 个资金流向接口与 option_min_em）为避免触发限流没有实测，indicator_rv_input_stock_em 实测时已被东方财富限流；fund_securities_info_amac、fund_account_info_amac 分别需要翻 2018 页、2415 页，8 分钟内没有跑完，未取得完整结果；其余接口已按文档示例逐一调用，返回正常。alternative_movie_boxoffice_daily_yien、alternative_movie_boxoffice_cinema_daily_yien 只能查询当天及前 2 天，按默认参数调用正常
13. 命名规范的存量问题由 69 个降至 0 个，tests/naming_baseline.json 已清空；按位置赋列名的写法降至 467 处；接口总数由 982 个变为 976 个

(v1-20-44)=
### 1.20.44 fix!: rename 68 interfaces with ambiguous or inconsistent terms

**不兼容的改动：68 个接口因名称用词有歧义、同一概念写法不一或类目前缀不符而改名，旧名称不再保留，调用旧名称会报 AttributeError。** 改名对照见文末的{ref}`接口更名一览表 <changelog-rename>`：futures_zh_spot→futures_zh_contract_realtime_sina、futures_zh_realtime→futures_zh_realtime_sina、futures_foreign_commodity_realtime→futures_foreign_realtime_sina、futures_global_spot_em→futures_global_realtime_em、bond_zh_hs_spot→bond_zh_hs_realtime_sina、forex_spot_em→fx_realtime_em、forex_hist_em→fx_hist_em、crypto_js_spot→crypto_realtime_js、option_cffex_hs300_spot_sina→option_cffex_hs300_realtime_sina、option_cffex_sz50_spot_sina→option_cffex_sz50_realtime_sina、option_cffex_zz1000_spot_sina→option_cffex_zz1000_realtime_sina、option_sse_spot_price_sina→option_sse_realtime_sina、option_sse_underlying_spot_price_sina→option_sse_underlying_realtime_sina、option_current_em→option_realtime_em、spot_quotations_sge→spot_realtime_sge、index_realtime_sw→index_spot_sw、index_realtime_fund_sw→index_spot_fund_sw、reits_realtime_em→fund_reits_spot_em、reits_hist_em→fund_reits_hist_em、reits_hist_min_em→fund_reits_hist_min_em、bond_zh_cov→bond_cb_list_em、bond_zh_cov_info→bond_cb_info_em、bond_zh_cov_info_ths→bond_cb_list_ths、bond_zh_cov_value_analysis→bond_cb_value_analysis_em、bond_cov_comparison→bond_cb_comparison_em、bond_cov_issue_cninfo→bond_cb_issue_cninfo、bond_cov_stock_issue_cninfo→bond_cb_conversion_cninfo、bond_zh_hs_cov_daily→bond_cb_daily_sina、bond_zh_hs_cov_min→bond_cb_hist_min_em、bond_zh_hs_cov_pre_min→bond_cb_pre_min_em、bond_zh_hs_cov_spot→bond_cb_realtime_sina、stock_zh_index_daily→index_zh_daily_sina、stock_zh_index_daily_em→index_zh_daily_em、stock_zh_index_daily_tx→index_zh_daily_tx、stock_zh_index_hist_csindex→index_hist_csindex、stock_zh_index_value_csindex→index_value_csindex、stock_zh_index_spot_em→index_zh_spot_em、stock_zh_index_spot_sina→index_zh_spot_sina、stock_hk_index_daily_em→index_hk_daily_em、stock_hk_index_daily_sina→index_hk_daily_sina、stock_hk_index_spot_em→index_hk_spot_em、stock_hk_index_spot_sina→index_hk_spot_sina、index_zh_a_hist→index_zh_hist_em、index_zh_a_hist_min_em→index_zh_hist_min_em、index_csindex_all→index_all_csindex、currency_boc_safe→fx_central_parity_safe、currency_boc_sina→fx_boc_rate_sina、currency_pair_map→fx_pair_map_investing、macro_fx_sentiment→fx_sentiment_js、futures_dce_position_rank→futures_position_rank_dce、futures_dce_position_rank_other→futures_position_rank_other_dce、futures_gfex_position_rank→futures_position_rank_gfex、futures_gfex_warehouse_receipt→futures_warehouse_receipt_gfex、futures_shfe_warehouse_receipt→futures_warehouse_receipt_shfe、stock_sse_summary→stock_summary_sse、stock_sse_deal_daily→stock_deal_daily_sse、stock_szse_summary→stock_summary_szse、stock_szse_area_summary→stock_area_summary_szse、stock_szse_sector_summary→stock_sector_summary_szse、option_finance_sse_underlying→option_finance_underlying_sse、stock_zh_a_tick_tx_js→stock_zh_a_tick_tx、futures_comm_info→futures_fee_9qihuo、futures_comm_js→futures_fee_js、futures_fees_info→futures_fee_ctp、option_comm_info→option_fee_9qihuo、option_comm_symbol→option_fee_symbol_9qihuo、qdii_e_comm_jsl→qdii_e_commodity_jsl、futures_rule→futures_trading_rule_gtja

1. 期货、期权、债券、外汇、现货、加密货币的实时行情统一用 realtime：在这些类目里 spot 另指现货、即期、现券（如 futures_spot_price、fx_spot_quote、bond_spot_deal，这些接口不变），原先 futures_zh_spot、bond_zh_hs_spot、forex_spot_em 等用 spot 表示实时行情容易误读；option_current_em、spot_quotations_sge 也一并改为 realtime。新浪内盘期货的两个实时行情接口同源，按入参区分为 futures_zh_realtime_sina（某品种的全部合约）和 futures_zh_contract_realtime_sina（指定合约）
2. 股票、基金、指数没有现货的概念，实时行情统一用 spot：申万指数的 index_realtime_sw、index_realtime_fund_sw 改为 index_spot_sw、index_spot_fund_sw；REITs 属于基金类目，3 个接口补上 fund_ 前缀
3. 可转债由 cov 统一为 cb（convertible bond），并补上数据源后缀。其中 bond_zh_cov_info_ths 返回的是可转债列表而不是单只详情，改为 bond_cb_list_ths；bond_cov_stock_issue_cninfo 是可转债转股而不是股票发行，改为 bond_cb_conversion_cninfo
4. 指数行情接口由 stock_zh_index_*、stock_hk_index_* 改为 index_zh_*、index_hk_*，与所在的指数类目一致；index_zh_a_hist 去掉 a（指数不是 A 股）并补上数据源，改为 index_zh_hist_em；中证指数的接口去掉 zh，与 index_hist_cni、index_hist_sw 的写法一致
5. 外汇类目的前缀统一为 fx_：forex_spot_em、forex_hist_em、currency_pair_map、macro_fx_sentiment 分别改为 fx_realtime_em、fx_hist_em、fx_pair_map_investing、fx_sentiment_js；currency_boc_safe 是外汇管理局公布的人民币汇率中间价，原名中的 boc（中国银行）有误，改为 fx_central_parity_safe；中国银行牌价 currency_boc_sina 改为 fx_boc_rate_sina
6. 交易所标记后置：期货的成交持仓排名、仓单日报改为 futures_position_rank_dce、futures_warehouse_receipt_shfe 等，与已有的 futures_warehouse_receipt_czce、futures_warehouse_receipt_dce 一致；上交所、深交所的市场总貌等 6 个接口同样把 sse、szse 移到末尾。stock_zh_a_tick_tx_js 末尾的 js 指 JavaScript 而不是金十数据，去掉
7. comm 既像手续费（commission）又像商品（commodity）：期货、期权手续费接口改用 fee 并标明数据源（futures_fee_9qihuo、futures_fee_js、futures_fee_ctp、option_fee_9qihuo、option_fee_symbol_9qihuo），欧美商品 QDII 改为 qdii_e_commodity_jsl；futures_rule 改为 futures_trading_rule_gtja（国泰君安期货的保证金、涨跌停板、合约乘数等交易参数）
8. 修复 bond_zh_hs_realtime_sina（原 bond_zh_hs_spot）报 `DataParsingError` 的问题：新浪原端点约八成的请求返回 HTTP 500 和空内容，改用同站的另一个端点，两者返回的债券相同。新浪的总数接口比实际多报约 17 页，请求超出实际页数时原先报 `KeyError`，现在返回已取到的数据，没有数据时返回空表；涨跌额、涨跌幅两列由字符串改为数值，与文档一致；改为按上游字段名映射列名
9. 修复 index_spot_fund_sw、index_hist_fund_sw（申万基金指数）报 `SSLError` 的问题：申万宏源研究所的服务器不发送中间证书，这个模块此前没有使用申万其他接口共用的会话
10. 修复 fx_pair_map_investing（原 currency_pair_map）报 `KeyError: '人民币'` 的问题：英为财情按 TLS 指纹拦截程序访问，原请求返回 403，改为经 curl_cffi 以浏览器指纹请求；币种名称不存在时抛出 InvalidParameterError。英为财情在中国大陆通常无法直接访问，需先用 ak.set_proxies() 设置代理
11. futures_zh_contract_realtime_sina 的默认合约 V2309 和文档示例的 V2205 早已到期，按默认参数或文档示例调用必然报错，改为 V2701
12. 其余接口只改名称、实现未变。68 个接口中，15 个请求东方财富 push2 的接口（外汇、REITs、可转债分时与比价、东方财富的指数行情、期权实时行情）为避免触发限流没有实测；futures_position_rank_dce、futures_position_rank_other_dce 因大连商品交易所的反爬虫验证无法获取数据，与改名无关；其余 51 个已按文档示例逐一调用，返回正常
13. 命名规范的存量问题由 119 个降至 69 个；按位置赋列名的写法降至 472 处

(v1-20-43)=
### 1.20.43 fix!: fix macro_fx_sentiment and remove futures_stock_shfe_js

**不兼容的改动：移除 futures_stock_shfe_js（金十数据-上海期货交易所指定交割仓库库存周报）。** 金十数据该报告对任何日期都返回空数据，可查询的日期列表也为空，接口此前不报错但只返回空表。上期所的仓单数据可改用 futures_shfe_warehouse_receipt，库存数据可改用 futures_inventory_em、futures_inventory_99。

1. 修复 macro_fx_sentiment 按默认参数调用报 `KeyError: 'data'` 的问题：金十数据只保留最近一个月的投机情绪报告，而默认日期是 2022 年。现在 start_date、end_date 默认为当天；日期超出范围时抛出 InvalidParameterError 并给出金十返回的原因。上游的品种已由 13 个增加到 25 个（新增比特币、以太坊、原油、白银及主要股指等），文档的输出参数与示例同步更新

(v1-20-42)=
### 1.20.42 fix!: remove 84 discontinued Jin10 macro interfaces and rename 66 macro interfaces

**不兼容的改动：移除 84 个数据源已停止更新的金十数据宏观接口，66 个宏观接口因名称用词与金融含义不符而改名，旧名称不再保留，调用旧名称会报 AttributeError。**

移除的接口：金十数据已把经济指标迁移到微信小程序“金十数据库”，原数据中心（datacenter.jin10.com）的经济指标报告自 2025 年 9 月起不再更新，网页也已无法打开；新站的网页端只提供目录，明细数据需在小程序内查看，无法继续采集（[#7287](https://github.com/akfamily/akshare/issues/7287)）。这些接口此前仍能调用，但只返回截至 2025 年 9 月前后的数据且不报错，容易被当作最新数据使用，因此移除：

- 中国（14 个）：macro_china_gdp_yearly、macro_china_cpi_yearly、macro_china_cpi_monthly、macro_china_ppi_yearly、macro_china_exports_yoy、macro_china_imports_yoy、macro_china_trade_balance、macro_china_industrial_production_yoy、macro_china_pmi_yearly、macro_china_cx_pmi_yearly、macro_china_cx_services_pmi_yearly、macro_china_non_man_pmi、macro_china_fx_reserves_yearly、macro_china_m2_yearly
- 美国（40 个）：macro_usa_gdp_monthly、macro_usa_cpi_monthly、macro_usa_core_cpi_monthly、macro_usa_personal_spending、macro_usa_retail_sales、macro_usa_import_price、macro_usa_export_price、macro_usa_lmci、macro_usa_unemployment_rate、macro_usa_job_cuts、macro_usa_non_farm、macro_usa_adp_employment、macro_usa_core_pce_price、macro_usa_real_consumer_spending、macro_usa_trade_balance、macro_usa_current_account、macro_usa_ppi、macro_usa_core_ppi、macro_usa_api_crude_stock、macro_usa_pmi、macro_usa_ism_pmi、macro_usa_industrial_production、macro_usa_durable_goods_orders、macro_usa_factory_orders、macro_usa_services_pmi、macro_usa_business_inventories、macro_usa_ism_non_pmi、macro_usa_nahb_house_market_index、macro_usa_house_starts、macro_usa_new_home_sales、macro_usa_building_permits、macro_usa_exist_home_sales、macro_usa_house_price_index、macro_usa_spcs20、macro_usa_pending_home_sales、macro_usa_cb_consumer_confidence、macro_usa_nfib_small_business、macro_usa_michigan_consumer_sentiment、macro_usa_eia_crude_rate、macro_usa_initial_jobless
- 欧元区（14 个）：macro_euro_gdp_yoy、macro_euro_cpi_mom、macro_euro_cpi_yoy、macro_euro_ppi_mom、macro_euro_retail_sales_mom、macro_euro_employment_change_qoq、macro_euro_unemployment_rate_mom、macro_euro_trade_balance、macro_euro_current_account_mom、macro_euro_industrial_production_mom、macro_euro_manufacturing_pmi、macro_euro_services_pmi、macro_euro_zew_economic_sentiment、macro_euro_sentix_investor_confidence
- 主要央行利率决议（11 个）：macro_bank_usa_interest_rate、macro_bank_euro_interest_rate、macro_bank_newzealand_interest_rate、macro_bank_china_interest_rate、macro_bank_switzerland_interest_rate、macro_bank_english_interest_rate、macro_bank_australia_interest_rate、macro_bank_japan_interest_rate、macro_bank_russia_interest_rate、macro_bank_india_interest_rate、macro_bank_brazil_interest_rate
- 其他已停更的金十接口（5 个）：macro_euro_lme_holding（数据止于 2021 年 9 月）、macro_china_daily_energy（止于 2019 年 6 月）、macro_china_rmb（止于 2021 年 5 月）、macro_usa_rig_count（止于 2024 年 2 月）、macro_cons_opec_month（止于 2023 年 5 月）

可改用的接口：中国的 CPI、PPI、GDP、PMI、货币供应量、外汇储备、进出口、工业增加值分别见东方财富的 macro_china_cpi、macro_china_ppi、macro_china_gdp、macro_china_pmi、macro_china_money_supply_em、macro_china_fx_gold_em、macro_china_customs_trade、macro_china_industrial_value_added；美国 CPI 年率见 macro_usa_cpi_yoy；英国、日本、澳大利亚、加拿大、瑞士的央行利率决议见 macro_uk_bank_rate、macro_japan_bank_rate、macro_australia_bank_rate、macro_canada_bank_rate、macro_swiss_bank_rate。美国、欧元区的其余指标暂无替代接口。金十的黄金与白银 ETF 持仓、CFTC 持仓、LME 库存、Shibor、Hibor、融资融券等接口仍在更新，予以保留。

改名的接口对照见文末的{ref}`接口更名一览表 <changelog-rename>`：macro_australia_cpi_quarterly→macro_australia_cpi_qoq、macro_australia_cpi_yearly→macro_australia_cpi_yoy、macro_australia_ppi_quarterly→macro_australia_ppi_qoq、macro_australia_retail_rate_monthly→macro_australia_retail_sales_mom、macro_canada_core_cpi_monthly→macro_canada_core_cpi_mom、macro_canada_core_cpi_yearly→macro_canada_core_cpi_yoy、macro_canada_cpi_monthly→macro_canada_cpi_mom、macro_canada_cpi_yearly→macro_canada_cpi_yoy、macro_canada_gdp_monthly→macro_canada_gdp_mom、macro_canada_retail_rate_monthly→macro_canada_retail_sales_mom、macro_germany_cpi_monthly→macro_germany_cpi_mom、macro_germany_cpi_yearly→macro_germany_cpi_yoy、macro_germany_retail_sale_monthly→macro_germany_retail_sales_mom、macro_germany_retail_sale_yearly→macro_germany_retail_sales_yoy、macro_japan_core_cpi_yearly→macro_japan_core_cpi_yoy、macro_japan_cpi_yearly→macro_japan_cpi_yoy、macro_swiss_cpi_yearly→macro_swiss_cpi_yoy、macro_swiss_gbd_yearly→macro_swiss_gdp_yoy、macro_swiss_gdp_quarterly→macro_swiss_gdp_qoq、macro_uk_core_cpi_monthly→macro_uk_core_cpi_mom、macro_uk_core_cpi_yearly→macro_uk_core_cpi_yoy、macro_uk_cpi_monthly→macro_uk_cpi_mom、macro_uk_cpi_yearly→macro_uk_cpi_yoy、macro_uk_gdp_quarterly→macro_uk_gdp_qoq、macro_uk_gdp_yearly→macro_uk_gdp_yoy、macro_uk_halifax_monthly→macro_uk_halifax_mom、macro_uk_halifax_yearly→macro_uk_halifax_yoy、macro_uk_retail_monthly→macro_uk_retail_sales_mom、macro_uk_retail_yearly→macro_uk_retail_sales_yoy、macro_uk_rightmove_monthly→macro_uk_rightmove_mom、macro_uk_rightmove_yearly→macro_uk_rightmove_yoy、macro_china_hk_gbp→macro_china_hk_gdp、macro_china_hk_gbp_ratio→macro_china_hk_gdp_yoy、macro_china_hk_cpi_ratio→macro_china_hk_cpi_yoy、macro_china_hk_ppi→macro_china_hk_ppi_yoy、macro_china_hk_trade_diff_ratio→macro_china_hk_trade_balance_yoy、macro_china_hk_rate_of_unemployment→macro_china_hk_unemployment_rate、macro_china_hk_market_info→macro_china_hibor、macro_china_shibor_all→macro_china_shibor、macro_canada_new_house_rate→macro_canada_house_starts、macro_japan_head_indicator→macro_japan_leading_indicator、macro_usa_phs→macro_usa_pending_home_sales_em、macro_usa_crude_inner→macro_usa_crude_production、macro_euro_lme_stock→macro_lme_inventory、macro_cons_gold→macro_gold_etf_holding、macro_cons_silver→macro_silver_etf_holding、macro_usa_cftc_c_holding→macro_usa_cftc_commodity_noncommercial_holding、macro_usa_cftc_nc_holding→macro_usa_cftc_currency_noncommercial_holding、macro_usa_cftc_merchant_goods_holding→macro_usa_cftc_commodity_commercial_holding、macro_usa_cftc_merchant_currency_holding→macro_usa_cftc_currency_commercial_holding、macro_usa_cme_merchant_goods_holding→macro_usa_cme_metal_volume、macro_info_ws→macro_calendar_ws、macro_swiss_gbd_bank_rate→macro_swiss_bank_rate、macro_china_czsr→macro_china_fiscal_revenue、macro_china_gdzctz→macro_china_fixed_asset_investment、macro_china_gyzjz→macro_china_industrial_value_added、macro_china_hgjck→macro_china_customs_trade、macro_china_qyspjg→macro_china_cgpi、macro_china_shrzgm→macro_china_social_financing、macro_china_wbck→macro_china_deposit、macro_china_whxd→macro_china_fx_loan、macro_china_xfzxx→macro_china_consumer_confidence、macro_china_fx_gold→macro_china_fx_gold_em、macro_china_foreign_exchange_gold→macro_china_fx_gold_sina、macro_china_money_supply→macro_china_money_supply_em、macro_china_supply_of_money→macro_china_money_supply_sina。参数与返回结果均不变，请把代码中的旧名称替换为新名称。

1. 东方财富各国宏观数据中表示年率、月率、季率的 yearly、monthly、quarterly 改为 yoy、mom、qoq：原后缀读起来像数据频率，实际是同比、环比；零售销售统一为 retail_sales
2. 更正拼写与用词：香港和瑞士的 GDP 接口误写为 gbp（英镑）、gbd；香港的 ratio 实为年率，改为 yoy；新屋开工、领先指标、原油产量、LME 库存改用准确的名称；CFTC 持仓的 c、nc、merchant_goods、merchant_currency 写全为“商品类/外汇类”与“商业/非商业”；macro_usa_cme_merchant_goods_holding 返回的是 CME 贵金属成交量而不是持仓；华尔街见闻的宏观日历改为 macro_calendar_ws，与 macro_calendar_baidu 一致
3. 9 个拼音首字母缩写的中国宏观接口改用英文名称：财政收入、固定资产投资、工业增加值、海关进出口、企业商品价格指数、社会融资规模、本外币存款、外汇贷款、消费者信心指数
4. 外汇和黄金储备、货币供应量各有东方财富、新浪两个数据源，原先靠调换词序区分（如 macro_china_money_supply 与 macro_china_supply_of_money），改为同名加数据源后缀
5. 本次只改名称、实现未变；66 个改名后的接口已按文档示例逐一调用，全部返回正常
6. 数据字典“利率数据”中的“主要央行利率”一节随接口移除；接口总数由 1067 个变为 983 个

(v1-20-41)=
### 1.20.41 fix!: rename 34 interfaces whose names used the wrong financial terms

**不兼容的改动：34 个接口因名称用词与金融含义不符而改名，4 个已被替换的同花顺旧接口和已无法使用的 stock_esg_rate_sina 移除，旧名称不再保留，调用旧名称会报 AttributeError。** 改名对照见文末的{ref}`接口更名一览表 <changelog-rename>`：stock_financial_debt_new_ths→stock_balance_sheet_ths、stock_financial_benefit_new_ths→stock_profit_sheet_ths、stock_financial_cash_new_ths→stock_cash_flow_sheet_ths、stock_financial_abstract_new_ths→stock_financial_key_indicator_ths、bond_buy_back_hist_em→bond_repo_hist_em、bond_sh_buy_back_em→bond_repo_sh_em、bond_sz_buy_back_em→bond_repo_sz_em、bond_china_close_return→bond_zh_close_yield_cm、bond_china_close_return_map→bond_zh_close_yield_map_cm、bond_zh_us_rate→bond_zh_us_yield_em、bond_treasure_issue_cninfo→bond_treasury_issue_cninfo、stock_rank_forecast_cninfo→stock_rating_forecast_cninfo、stock_hold_change_cninfo→stock_share_change_all_cninfo、stock_price_js→stock_target_price_js、fund_open_fund_daily_em→fund_open_nav_em、fund_etf_fund_daily_em→fund_exchange_nav_em、fund_etf_fund_info_em→fund_exchange_nav_hist_em、fund_graded_fund_daily_em→fund_graded_nav_em、fund_graded_fund_info_em→fund_graded_nav_hist_em、fund_financial_fund_info_em→fund_financial_nav_hist_em、fund_money_fund_daily_em→fund_money_yield_em、fund_money_fund_info_em→fund_money_yield_hist_em、stock_info_global_em→stock_news_global_em、stock_info_global_sina→stock_news_global_sina、stock_info_global_futu→stock_news_global_futu、stock_info_global_ths→stock_news_global_ths、stock_info_global_cls→stock_news_global_cls、stock_info_cjzc_em→stock_news_cjzc_em、news_report_time_baidu→stock_calendar_report_baidu、news_trade_notify_dividend_baidu→stock_calendar_dividend_baidu、news_trade_notify_suspend_baidu→stock_calendar_suspend_baidu、news_economic_baidu→macro_calendar_baidu、index_inner_quote_sugar_msweet→index_inner_quota_sugar_msweet、index_outer_quote_sugar_msweet→index_outer_quota_sugar_msweet。参数与返回结果均不变，请把代码中的旧名称替换为新名称。

1. 同花顺三大报表与重要指标接口去掉过渡词 new，并改用准确的报表名称：原名中的 debt（债务）、benefit（福利）并不是资产负债表、利润表的意思
2. 移除 stock_financial_debt_ths、stock_financial_benefit_ths、stock_financial_cash_ths、stock_financial_abstract_ths：这 4 个接口此前已撤下文档并由上一条的接口替换。旧接口返回以报告期为行、指标为列的宽表，新接口返回每行一个指标的长表，需要宽表时可用 `df.pivot(index="report_date", columns="metric_name", values="value")` 转换
3. 质押式回购由 buy_back（股票回购）改为 repo；收盘收益率曲线、中美国债收益率由 return、rate 改为 yield，并补上数据源后缀；国债发行由 treasure 改为 treasury
4. 投资评级由 rank（排名）改为 rating；全市场股本变动由 hold_change（持股变动）改为 share_change_all；美港目标价改为 target_price
5. 天天基金的净值接口：原 `*_fund_daily_em` 是当日净值快照、`*_fund_info_em` 是历史净值，现分别改为 `*_nav_em`、`*_nav_hist_em`；场内交易基金不限于 ETF，由 etf_fund 改为 exchange；货币型基金返回的是万份收益与 7 日年化收益率，改为 yield。fund_open_fund_info_em、fund_hk_fund_hist_em 除净值外还返回累计收益率、同类排名、分红送配等，名称不变
6. 财经快讯类接口由 stock_info_* 改为 stock_news_*；百度股市通的财报披露、分红派息、停复牌、经济日历是日历数据而不是新闻，改为 stock_calendar_*、macro_calendar_baidu
7. 沐甜科技配额内、配额外进口糖估算指数的 quote 更正为 quota
8. 贡献指南新增“接口命名规范”：名称结构、类目前缀、数据源后置以及金融用词对照表；新增 tests/test_naming.py，新接口不符合规范时测试失败，存量问题记录在 tests/naming_baseline.json 中分批改名
9. 移除 stock_esg_rate_sina（新浪财经 ESG 评级数据）：新浪该接口每页超过 50 条即返回 504，每页 20 条时单次请求约 15 秒，全部 5.4 万只证券需翻 2700 多页、约 11 小时，也不支持按股票筛选，已无法实用。各评级机构的 ESG 评级可改用 stock_esg_msci_sina、stock_esg_rft_sina、stock_esg_zd_sina、stock_esg_hz_sina
10. 修复 index_inner_quota_sugar_msweet 报 `TypeError: Invalid value '4045.2' for dtype 'str'` 的问题（pandas 3 不允许向字符串列写入浮点数）。同时沐甜科技的 3 个接口（index_sugar_msweet、index_inner_quota_sugar_msweet、index_outer_quota_sugar_msweet）由按位置命名改为按上游指标名取列：上游调整过字段顺序，index_outer_quota_sugar_msweet 此前不报错但后 4 列错位，“泰国糖进口利润空间”实为泰国糖进口成本、“巴西糖进口利润空间”实为日照现货价、“泰国糖进口成本”实为巴西糖进口利润空间、“日照现货价”实为泰国糖进口利润空间，现已更正。上游个别带多余空格或小数点的数值（如 `12..88`）改为统一清洗，不再按行号写死修正值；数值列统一为 float64
11. 修复 stock_target_price_js 报 `JSONDecodeError` 的问题：原请求头声明接受 br 压缩，未安装 brotli 时无法解压返回内容；同时改为按上游字段名映射列名
12. bond_zh_close_yield_cm 此前只返回前 50 条，查询国债单日的 54 个期限会丢掉最后 4 个、查询多日时只有第一天，现按上游页数翻页取全；日期超出近 3 个月时原先报 `KeyError: 'newDateValue'`，现返回空表并给出告警；改为按上游字段名映射列名，文档示例改用近期日期
13. 其余接口只改名称、实现未变。除 3 个请求东方财富 push2 的质押式回购接口未实测外，其余接口均已逐一调用，返回正常

(v1-20-40)=
### 1.20.40 build!: require Python 3.11.5 or later

**不兼容的改动：最低 Python 版本由 3.11 提高到 3.11.5。**使用 Python 3.11.0～3.11.4 的环境会停留在 1.20.39，请升级到 3.11.5 或更高的版本（3.12 及以上不受影响）。

1. 最低 Python 版本提高到 3.11.5。原因是 AKShare 通过 beautifulsoup4 依赖的选择器库 soupsieve 在 4.0 修复了一个拒绝服务漏洞（GHSA-mmhr-3c5m-f64f），修复版要求 Python 3.11.5，更低的版本只能安装到有漏洞的 2.x。与 AKTools 0.1.7 的要求一致
2. 锁文件中的 soupsieve 由 2.9.2 升级到 4.1。AKShare 中只有 `fund_value_estimation_em` 接口用到 CSS 选择器，已在 4.1 下实测解析正常

(v1-20-39)=
### 1.20.39 feat: add synonyms to search and alternatives to the interface registry

1. ak.search 支持常用同义词：“日线”与“日频”“历史行情”，“分时”与“分钟”，“实时”与接口名中的 spot，以及“A股”“港股”“美股”“期货”“基金”“指数”等品种与接口名中的 zh_a、hk、us、futures、fund、index 等片段。此前只做字面匹配，而接口描述沿用数据源网站的栏目名，“期货 日线”的前几名里没有一个是日线行情，“港股 日线”的前四名是财务指标与公司资料类接口；现在前几名依次是各数据源的日线接口。英文关键词不再区分大小写，“ETF”能匹配接口名中的 etf
2. 接口元数据新增 alternatives 字段，列出来自其他数据源的同类接口，可通过 ak.interface_info 查看，如 stock_zh_a_hist 的同类接口为 stock_zh_a_daily（新浪财经）与 stock_zh_a_hist_tx（腾讯）。对照表由人工维护（scripts/registry_alternatives.json），目前登记了 57 个接口，覆盖 97 个东方财富 push2 行情接口中的 35 个，供被限流时换用；同类接口的参数写法与返回列通常不同

(v1-20-38)=
### 1.20.38 fix: fix match_main_contract interface

1. 修复 `match_main_contract` 接口：新浪没有提供“连续”行的品种（如 10 年期国债期货）不再告警“无主力合约”并被漏掉，改为取持仓量最大的合约；有“连续”行的品种改为取与其字段一致最多的合约，不再要求全部字段完全相同（[#7497](https://github.com/akfamily/akshare/issues/7497)）
2. `match_main_contract` 接口不再返回已停止交易品种的过期合约（如动力煤 `ZC2212`、强麦 `WH2303`、粳稻 `JR2301`），早籼稻、晚籼稻也不再告警
3. 修复上期所品种列表各行字段数不一致时触发的 pandas 弃用告警

(v1-20-37)=
### 1.20.37 feat: add rate_limit to the interface registry

1. 接口元数据新增 rate_limit 字段（#7495）：请求东方财富 push2 行情服务器的 97 个接口记为 "eastmoney_push2"，其余为 None，可通过 ak.interface_info 查看。这类服务器在短时间内请求较多时会临时封禁来源 IP，所有东方财富行情接口约 5 分钟以上无法使用，详见{ref}`常见问题 <faq-eastmoney-ratelimit>`；东方财富数据中心、基金、F10 等接口不受影响。只看接口名无法区分，例如 stock_zh_a_hist 没有 _em 后缀却请求 push2his，宏观、龙虎榜等带 _em 的接口则不受限
2. 该字段由 scripts/build_registry.py 静态分析接口源码中实际请求的地址生成，不再只依赖文档；pre-commit 的接口注册表检查改为在接口源码变动时也运行

(v1-20-36)=
### 1.20.36 fix!: fix stock_zh_index_daily_tx interface

**不兼容的改动：stock_zh_index_daily_tx 的 amount 列由成交量（手）改为成交额（元），并新增 volume、turnover 两列。** 此前腾讯日 K 数据的第 5 位实为成交量，却被命名为 amount，真正的成交额被丢弃；以 sh000300 2026-11-06 为例，原 amount 列为 192,152,012，实际成交额为 4788 亿元。按旧口径使用 amount 列的代码，请改用 volume 列（单位已由手换算为股，数值乘了 100）。

1. 修复 stock_zh_index_daily_tx 把成交量错标为 amount 的问题（#7494，感谢 @deepwzh）：现返回 date、open、close、high、low、volume、turnover、amount 八列，其中 volume 为成交量（股），turnover 为换手率（小数，0.0125 即 1.25%），amount 为成交额（元），与 stock_zh_a_hist_tx 口径一致。该接口也接受股票代码，科创板（sh688、sh689）的成交量腾讯已按股返回，不再乘 100。实测 sh000300、sh000001（含 1992 年数据）、sh600519、sh688981 的成交额除以成交量均落在合理区间
2. 原始数据不足 9 个字段时抛出 DataParsingError，无数据时返回带列名的空表
3. 按位置赋列名的写法降至 481 处

(v1-20-35)=
### 1.20.35 fix: fix bond_info_cm and bond_info_detail_cm interface

1. 修复 bond_info_cm 只按债券简称或代码查询时、以及 bond_info_detail_cm 报 `KeyError: 'pageTotal'` 的问题：中国货币网要求查询债券信息时必须指定债券类型，否则返回“债券类型必选”。现在未传 bond_type 但传入 bond_name 或 bond_code 时，依次按各债券类型查询，查到即停（查不到时约需 20 秒）；什么条件都不传时抛出 APIError 说明原因。连续请求时上游偶发返回非 JSON 内容，现会重试。bond_info_detail_cm 的默认值与文档示例改为 24国开10，文档补充 bond_type 的说明
2. fx_china_bank_sina（1 处）、index_research_sw（申万指数，2 处）、stock_board_industry_ths（1 处）、stock_info（股票列表，4 处）由按位置命名改为按上游字段名或表头映射；逐一实测 29 个调用改动前后返回结果一致。此前用于前后对比的采集脚本会漏掉带 lru_cache 等装饰器的函数，这几个模块中被漏掉的调用这次一并补测
3. 按位置赋列名的写法降至 483 处

(v1-20-34)=
### 1.20.34 refactor: map columns by upstream field name in report, restricted, analyst, legu, fx and cni modules

1. stock_report_em（资产负债表、利润表、现金流量表，4 处）、stock_restricted_em（限售解禁，4 处）、stock_analyst_em（分析师指数，3 处）、stock_a_pe_and_pb（乐咕乐股市盈率，3 处）、fx_quote（人民币外汇报价，3 处）、index_cni（国证指数，2 处）、futures_basis（现货与基差，1 处）由按位置命名改为按上游字段名或表头映射；逐一实测改动前后返回结果一致，其中外汇报价为实时数据，确认货币对与列名一致、仅报价随行情变化
2. 模块 index_cni 的 `__main__` 中 index_detail_hist_cni 示例多传了不存在的 date 参数，运行即报 TypeError，现已去掉；接口本身与文档不受影响
3. stock_zh_ah_tx、stock_market_legu、fund_rating、stock_board_concept_ths 的上游返回无字段名的数组，保持按位置命名
4. 按位置赋列名的写法降至 491 处

(v1-20-33)=
### 1.20.33 fix: fix fund_hk_rank_em, futures_settle_gfex and stock_gpzy_distribute_statistics interfaces

1. 修复 fund_hk_rank_em 返回错列数据的问题：天天基金香港基金排行每条记录的字段顺序不固定，原代码按位置命名，“基金代码”列实为币种、“基金简称”列实为基金代码、“日期”列为 1970 年、“可购买”列实为基金全称，且不报错；现按 HKFCODE、FCODE、SHORTNAME、CURRENCY、JZRQ、NAV、W、M、Q、HY、Y、TWY、TRY、SY、SE、ISBUY 等字段名映射，并与 fund_hk_fund_hist_em 的净值交叉核对一致
2. 修复 fund_hk_fund_hist_em 查询已停止披露净值的基金时报 KeyError 的问题，现在返回带列名的空表
3. 修复 futures_settle_gfex 以及 futures_settle(market="GFEX") 报 `Length mismatch` 的问题：广州期货交易所不再返回自营与客户持仓限额两个字段；现按字段名映射，self_tot_buy_posi_quota、client_buy_posi_quota 两列保留并填空值
4. 修复 stock_gpzy_distribute_statistics_company_em、stock_gpzy_distribute_statistics_bank_em 报 `TypeError: 'NoneType' object is not subscriptable` 的问题：东方财富把质押机构类型由“证券”“银行”改为“证券Ⅱ”“银行Ⅱ”，按旧值筛选返回空；现改用新值，并按字段名映射列名
5. stock_gpzy_em（4 处）、futures_settle（4 处）、bond_cbond（2 处）、fund_rank_em（fund_money_rank_em 1 处）由按位置命名改为按上游字段名映射；前三个模块逐一实测改动前后返回结果一致，fund_money_rank_em 因上游数据在两次采集之间更新，未做前后对比
6. 按位置赋列名的写法降至 511 处

(v1-20-32)=
### 1.20.32 fix!: fix stock_ipo_benefit_ths, remove movie_boxoffice_weekly and movie_boxoffice_cinema_weekly

**不兼容的改动：移除艺恩周票房接口 movie_boxoffice_weekly、movie_boxoffice_cinema_weekly。** 2026-11-05 实测，艺恩的周榜对最近一周和历史周都返回“没有权限”，必须登录账号才能获取，匿名无法使用；这两个接口此前也不发请求、直接报错。调用这两个接口的代码请删除。

1. 艺恩日票房 movie_boxoffice_daily、影院日票房 movie_boxoffice_cinema_daily 只能匿名查询当天及前 2 天的数据，更早的日期需要登录。原先查询更早的日期只报“没有权限”，现在报错信息说明可查询的日期范围；date 参数的默认值由已无法查询的 "20240219" 改为空字符串，表示前一天，不传参数即可取得最新数据；文档的限量说明、参数说明、接口示例与数据示例改用可查询的日期
2. 修复 stock_ipo_benefit_ths 报 `AttributeError: 'NoneType' object has no attribute 'text'` 的问题：同花顺 IPO 受益股页面目前没有数据，表格为空且不显示分页信息，原代码找不到分页信息即报错；现在按 1 页处理，上游无数据时返回带有原列名的空表
3. stock_lhb_em（龙虎榜，5 处）、alternative_movie_yien（艺恩票房，4 处）、fund_xq（雪球基金，5 处）、stock_board_industry_ths（同花顺行业一览表，1 处）由按位置命名改为按上游字段名或网页表头映射；逐一实测 30 个调用改动前后返回结果一致。spot_sge（上海黄金交易所）上游返回无字段名的数组，保持按位置命名
4. 按位置赋列名的写法降至 526 处

(v1-20-31)=
### 1.20.31 fix!: rename get_ interfaces, raise a clear error for all dce interfaces

**不兼容的改动：17 个以 get_ 开头的数据接口按 `futures_<主题>_<交易所>` 的命名规则改名，旧名称不再保留，调用旧名称会报 AttributeError。** 改名对照见文末的{ref}`接口更名一览表 <changelog-rename>`：get_shfe_daily→futures_daily_shfe、get_dce_daily→futures_daily_dce、get_czce_daily→futures_daily_czce、get_cffex_daily→futures_daily_cffex、get_ine_daily→futures_daily_ine、get_gfex_daily→futures_daily_gfex、get_futures_daily→futures_daily、get_shfe_rank_table→futures_rank_table_shfe、get_dce_rank_table→futures_rank_table_dce、get_cffex_rank_table→futures_rank_table_cffex、get_rank_table_czce→futures_rank_table_czce、get_rank_sum→futures_rank_sum、get_rank_sum_daily→futures_rank_sum_daily、get_receipt→futures_receipt、get_roll_yield→futures_roll_yield、get_roll_yield_bar→futures_roll_yield_bar、get_us_stock_name→stock_us_name_sina。参数与返回结果均不变，请把代码中的旧名称替换为新名称。配置类函数 get_proxies、get_timeout、get_token 不受影响。

1. 大连商品交易所全站启用瑞数反爬虫验证，程序请求返回 HTTP 412；原先只有 futures_warehouse_receipt_dce 给出明确报错，其余 15 个接口报 `BadZipFile`、`JSONDecodeError`、`IndexError` 等难以理解的错误，futures_roll_yield_bar 甚至返回空表。现在在统一的 HTTP 入口识别大商所的 412，涉及大商所的 16 个接口（futures_dce_position_rank、futures_daily_dce、futures_daily(market="DCE")、option_hist_dce 等）统一抛出 DceBlockedError（APIError 的子类，status_code 为 412）并说明原因；大商所解除限制后无需改代码即可恢复。常见问题“大连商品交易所相关接口报错或返回空数据”一节同步更新，并补充用 futures_hold_pos_sina 按合约获取大商所成交持仓排名的替代方法
2. futures_zh_spot 传入无效或已到期的合约（如 V2405）时，原先报难以理解的 `Length mismatch`，现在抛出 InvalidParameterError 并提示检查合约代码；模块 `__main__` 中已到期的示例合约 V2405、V2409 改为 V2701、V2705
3. stock_dzjy_em（大宗交易，6 处）、stock_fund_flow（同花顺资金流向，6 处）、stock_summary（深交所市场总貌，1 处）、futures_zh_sina（新浪期货分钟与日线，2 处）由按位置命名改为按上游字段名或网页表头映射；逐一实测 38 个调用，改动前后返回结果一致
4. 表头含查询月份（stock_szse_sector_summary）或排序箭头（stock_fund_flow_big_deal 的“成交时间↓”）的表格，按表头名映射反而更脆弱，保持按位置命名
5. 修复 stock_us_name_sina、stock_us_spot 翻页途中报 `KeyError: 'data'` 的问题：新浪美股列表每页固定 20 条，取全部美股需翻 900 多页，连续翻页时新浪偶发以 200 状态码返回后端数据库错误（`MySQL server has gone away`），原先直接报错且已翻的页全部作废；现在同一页按指数退避重试，重试后仍失败时抛出带页码和新浪错误信息的 APIError。同时不再修改共享的请求参数字典，翻页时复用同一个 JS 引擎，并修正总页数在股票数为 20 的整数倍时多算一页的问题
6. http.request_with_retry 新增 retry_if 参数，用于上游以 200 状态码返回错误内容时重试
7. 按位置赋列名的写法降至 541 处

(v1-20-30)=
### 1.20.30 fix!: fix stock_rank_lxxd_ths and stock_gdfx_em interfaces

**不兼容的改动：stock_rank_lxxd_ths（连续下跌）的“连涨天数”列更名为“连跌天数”，数值不变。** 同花顺该页面的表头为“连跌天数”，原代码与文档沿用了连续上涨接口的列名；按旧列名取值的代码请改用新列名。

1. stock_technology_ths 模块中 11 个技术选股接口（stock_rank_cxg_ths、stock_rank_lxsz_ths、stock_rank_cxfl_ths、stock_rank_ljqs_ths、stock_rank_xzjp_ths 等）由按位置命名改为按网页表头映射列名，同花顺调整表头顺序或增加列时不再错列；除上述更名外，逐一实测 17 个调用改动前后返回结果一致
2. macro_canada（10 个接口）、macro_australia（7 个接口）与 macro_usa 中东方财富全球宏观数据的 2 处，由按位置命名改为按上游字段名映射（REPORT_DATE_CH→时间、PUBLISH_DATE→发布日期、VALUE→现值、PRE_VALUE→前值）；逐一实测 58 个调用改动前后返回结果一致
3. 修复 stock_gdfx_free_holding_statistics_em、stock_gdfx_holding_statistics_em、stock_gdfx_holding_change_em 报 `Length mismatch` 的问题：东方财富在这几个接口的返回中增加了 SEAB_JOIN_LIS 等字段，原代码按位置命名，列数对不上即报错；现按上游字段名映射，返回的列名与类型不变
4. stock_gdfx_em 模块其余 9 处改为按上游字段名映射。十大股东与十大流通股东的持股变动接口中，上游市值（HOLDER_MARKET_CAP）与收盘价（CLOSE_PRICE）两个字段的位置正好相反，按位置命名时上游再调整一次顺序，“流通市值统计”就会变成收盘价且不报错；改为按字段名后不再有此风险。逐一实测改动前后返回结果一致
5. 按位置赋列名的写法降至 556 处

(v1-20-29)=
### 1.20.29 fix!: fix option_finance_sse_underlying and option_finance_board interface

**不兼容的改动：option_finance_sse_underlying 的 `成交量(手)`、`成交额(万元)` 两列更名为 `成交量(份)`、`成交额(元)`，数值不变。** 原列名标注的单位有误：上交所返回的成交量单位为份、成交额单位为元，5 个品种的成交额除以成交量均与当前价一致（如华夏上证50ETF期权 1991302797÷681494179≈2.92，当前价 2.93）。按旧列名取值的代码请改用新列名。

1. 修复 option_finance_sse_underlying 报 `TypeError: Invalid value ... for dtype 'float64'` 的问题：原代码把更新时间写入数值列，pandas 3 不再允许；现按请求参数 select 的字段顺序命名各列，更新日期整列赋值。同时修正“代码”列：上游不返回代码，原代码把第一行写死为 510300，查询华夏上证50ETF期权等其他品种时代码也显示为 510300；现取请求地址中的标的代码，如 510050、588000
2. 修复 option_finance_board 在 symbol="嘉实沪深300ETF期权" 时返回其他标的合约的问题：深交所期权列表包含沪深300ETF、创业板ETF、中证500ETF、深证100ETF 全部 4 个标的的期权，原代码未按标的筛选，返回当月全部合约；现只保留标的为沪深300ETF 的合约，并改为按上游字段名映射列名。其余品种返回结果不变
3. 模块 `__main__` 中示例的到期月份由已过期的 2306 改为 2612

(v1-20-28)=
### 1.20.28 fix!: fix index_cx interfaces, car_market_cate_cpca and fund_hk_fund_hist_em, remove fund_financial_fund_daily_em

**不兼容的改动：移除财新数字经济指数的 5 个接口 index_dei_cx、index_ii_cx、index_si_cx、index_fi_cx、index_bi_cx。** 财新数据平台改版后已不再发布数字经济指数（数字经济指数、产业指数、溢出指数、融合指数、基础指数），新版财新指数页面 https://yun.ccxe.com.cn/dataindices/indices 中没有这组指数，也没有替代的数据端点；原接口已全部报 `JSONDecodeError`，调用这些接口的代码请删除。

**不兼容的改动：移除理财型基金实时数据接口 fund_financial_fund_daily_em。** 天天基金已没有理财型基金这一类别，数据接口 https://api.fund.eastmoney.com/FundNetValue/GetLCJJJZ 自 2025 年 3 月起只返回空列表（`record: 0`），该接口一直返回空表。理财型基金历史数据接口 fund_financial_fund_info_em 仍可使用，基金代码改为通过 ak.fund_name_em() 获取。

1. 修复财新指数的 14 个接口（index_pmi_com_cx、index_pmi_man_cx、index_pmi_ser_cx、index_nei_cx、index_li_cx、index_ci_cx、index_ti_cx、index_neaw_cx、index_awpr_cx、index_cci_cx、index_qli_cx、index_ai_cx、index_bei_cx、index_neei_cx）报 `JSONDecodeError` 的问题：财新数据平台改版，原接口 https://yun.ccxe.com.cn/api/index/pro/cxIndexTrendInfo 返回 404 页面；现改用新版页面的 https://yun.ccxe.com.cn/dataindices/ 下各指数接口，返回的列名与类型不变，上游报错时抛出 APIError。PMI 自 2025 年 7 月起由“财新中国 PMI”更名为“标普中国 PMI”，数据持续更新，文档原先写的“更新至 202507 截止”已删除
2. 财新指数返回结果的细微变化：首期（首日）的变化值、变化幅度由 0 改为空值，上游对首期不再给出变化值；中国新经济指数系列（index_nei_cx 等 6 个）的日期由月末改为当月 1 日，上游只提供年月；可投资指数（index_cci_cx、index_qli_cx 等 5 个）的上游不再返回涨跌幅，改由指数值计算，单位为 %，与原数据一致
3. 修复 fund_hk_fund_hist_em 返回错列数据的问题：上游增加了 `_id` 字段并调整了字段顺序，按位置命名后“净值日期”列实为币种“元”、“单位净值”列实为内部编号、“日增长值”列实为基金代码，分红送配详情同样整体错位，且不报错；现按 PDATE、NAV、NAVCHG、NAVCHGRT、BYEAR、REGDATE、EXDDATE、ISSDATE、BONUS 等字段名映射，单位净值、日增长值、日增长率、分红金额转为 float64，与文档一致
4. 修复 car_market_cate_cpca 在 symbol 为“轿车”“MPV”“SUV”时报 `KeyError: '2026年'` 的问题：上游把当年字段排到上年之前，并增加了“同比”字段，原代码按位置取年份列，取到了当年尚无数据的月份；现按“YYYY年”字段名识别年份，返回列统一为月份、上年、当年，与文档一致
5. 乘联会模块（car_market_total_cpca、car_market_man_rank_cpca、car_market_cate_cpca、car_market_fuel_cpca）改为按字段名取数，原来 8 个辅助函数、约 30 个复制的分支合并为两个公共函数；逐一实测 `__main__` 中原本正常的 25 个调用，改动前后返回的列名、类型和数值完全一致
6. macro_china 模块中 41 个接口改为按上游字段名映射列名：原先按位置给列命名（`temp_df.columns = ["-", "月份", ...]`），上游一增加或调整字段就报 `Length mismatch` 或错列；现改为 `rename(columns={"TIME": "月份", ...})` 后显式选列，上游增加字段时返回结果不受影响。涉及 macro_china_cpi、macro_china_ppi、macro_china_pmi、macro_china_gdp、macro_china_money_supply、macro_china_fdi、macro_china_shrzgm、macro_china_new_house_price、macro_shipping_bdi 等接口，逐一实测改动前后返回的列名、类型和数值完全一致；金十数据等返回无字段名二维数组的 5 处只能按位置命名，保持不变
7. fund_open_fund_info_em 的单位净值走势、累计净值走势、同类排名走势、同类排名百分比改为按字段名映射，改动前后返回结果一致
8. stock_history_dividend、stock_history_dividend_detail、stock_restricted_release_queue_sina、stock_circulate_stock_holder、stock_fund_stock_holder 共 6 处改为按网页表头映射列名（如“累计股息(%)”→“累计股息”）；futures_hog_core、futures_hog_cost 共 5 处改为按上游字段名映射；逐一实测改动前后返回结果一致
9. 文档：index_option_50etf_qvix 等 9 个期权波动率指数日线接口的限量说明中注明上游服务器响应较慢，单次调用通常需要 1～2 分钟，可用 ak.set_timeout 调大读取超时
10. 修复 amac_person_fund_org_list 中“基金经理”与“投资经理”两列数据对调的问题：按位置命名时取数顺序与上游页面不一致，“基金经理”列实为投资经理人数，反之亦然；现按中基协页面脚本的字段对应关系（fundManagerNum 为基金经理、investmentManagerNum 为投资经理）映射
11. 中基协（fund_amac）模块 14 处改为按上游字段名映射列名，其余 13 个接口逐一实测改动前后返回结果一致
12. 新增 tests/test_positional_columns.py：按位置赋列名的写法记录在 tests/positional_columns_baseline.json 中，只许减少、不许新增，目前共 596 处

(v1-20-27)=
### 1.20.27 fix: fix macro_cnbs interface

1. 修复 macro_cnbs 连接超时的问题（#7492）：国家金融与发展实验室的宏观杠杆率数据从原来的 http://114.115.232.154:8080/ 迁到官网 http://www.nifd.cn/cdata/，原地址已无法访问，现改用新地址下载
2. 新地址提供的数据从 2005 年第一季度开始，不再包含 1992～2004 年的数据，部分历史数值也经过发布方修订，返回的数据与修复前不完全相同；返回的列名与类型不变

(v1-20-26)=
### 1.20.26 fix: fix stock_zh_a_hist_tx interface

1. 修复 stock_zh_a_hist_tx 返回的 volume 单位不一致的问题（#7485，#7488，感谢 @Bruce848647703，感谢 @tomyin1314 提供核对数据）：文档规定 volume 单位为股，但深市主板（sz000 开头，如 sz000651）原先被当作指数没有换算，仍为手，比创业板等其他股票小 100 倍；现在与其他股票一样换算为股
2. stock_zh_a_hist_tx 获取指数（sh000、sz399 开头，如 sh000001、sz399001、sh000688）时，volume 同样由手换算为股，数值变为原来的 100 倍：腾讯返回的指数成交量实际是手（成交额除以成交量约 1000～8000 元，只能是每手金额），原先误当作股。科创板股票（sh688）和科创板 CDR（sh689，如 sh689009）腾讯本就返回股，保持不变，sh689 原先被多乘 100 的问题一并修正
3. 修复 stock_zh_a_hist_tx 传入 87、88 开头（以及 834～838 开头）的北交所代码时报 InvalidParameterError 的问题（#7484，感谢 @Bruce848647703）：这些代码原先没有补上 bj 前缀，腾讯对无效代码返回 `"invalid code"`，又被当作行情列表取出首个字符，报出与日期格式无关的错误；现在按 43、44、83、87、88、92 开头统一补 bj 前缀，get_tx_start_year 遇到非列表的返回也改走日 K 线兜底

(v1-20-25)=
### 1.20.25 fix: replace py-mini-racer and akracer with mini-racer

1. 所有平台统一使用 [mini-racer](https://pypi.org/project/mini-racer/)（>=0.13.0）执行数据源的 JavaScript 解密代码，Linux 上不再安装 py-mini-racer 和 akracer。py-mini-racer 自 2021 年的 0.6.0 起停止更新，mini-racer 是它的接续维护版本，导入名同为 `py_mini_racer`，接口代码无需改动
2. 修复 ARM64 Linux（如树莓派、ARM 服务器）上所有依赖 JavaScript 解密的接口报 `RuntimeError: Native library not available` 的问题：py-mini-racer 与 akracer 会写入同一个 `py_mini_racer` 目录，py-mini-racer 后装时覆盖了 akracer 的 ARM 适配代码，是否出错取决于安装顺序
3. Linux 需要 glibc 2.27 及以上（如 Ubuntu 18.04、Debian 10、CentOS 8 及更新的版本）；CentOS 7 等 glibc 更低的系统无法安装 mini-racer，请继续使用 1.20.24 或升级系统
4. 新增 JavaScript 引擎的离线回归测试，在 Linux、macOS、Windows 上验证新浪数据解码与同花顺、巨潮 token 生成
5. 升级注意：从旧版本升级时，pip 不会卸载不再依赖的 py-mini-racer 和 akracer，它们与 mini-racer 共用 `py_mini_racer` 目录，残留时 JavaScript 解密接口会报 `AttributeError: function 'mr_init_v8' not found`（#7487）。请执行 `pip uninstall -y py-mini-racer akracer mini-racer` 后再 `pip install --no-cache-dir "mini-racer>=0.13.0"`，详见{doc}`常见问题 <faq>`

(v1-20-24)=
### 1.20.24 fix: fix stock_zh_a_hist_tx interface

1. 修复 stock_zh_a_hist_tx 传入 YYYYMMDD 格式的 end_date 时多发请求的问题：原先按“-”切分取结束年份，“20231027”这类文档规定的格式切不开，结束年份总被当作今年，一直请求到当前年份；返回的数据会按日期截取，结果不受影响
2. stock_zh_a_hist_tx 每次请求本就覆盖两个自然年，原先却逐年步进，每年的数据都下载两遍再去重；现在按两年步进，请求数约减半。如 symbol="sz000001", start_date="20200101", end_date="20231027" 由 8 次请求降为 3 次，sh600000 全部历史由 29 次降为 15 次，返回的数据与修改前完全一致
3. stock_zh_a_hist_tx 的 start_date 与 end_date 同时支持 YYYYMMDD 与 YYYY-MM-DD 两种格式；格式不对或 start_date 晚于 end_date 时抛出 InvalidParameterError，查询区间内没有数据时返回带列名的空表，不再报 ValueError 或 IndexError
4. 文档站的作者元数据与 LICENSE 的版权人改为 AKFamily

(v1-20-23)=
### 1.20.23 fix: fix stock_zh_a_hist_tx interface

1. 修复 stock_zh_a_hist_tx 获取北交所股票时报错 KeyError: 'day' 的问题（#7481，#7482，感谢 @Bruce848647703）：腾讯的 weekTrends 对北交所股票一律返回空数据，原先改取最近 320 根前复权日 K 线，返回的键名是 qfqday 而不是 day
2. 北交所股票的最早交易日改为从日 K 线每次 640 条向前翻页查找，原先只看最近 320 根，即使传入更早的 start_date 也只返回约 15 个月的数据，如 bj920599 现在从 2021-02-22 开始，共 1381 行；腾讯没有返回任何日 K 线时抛出 APIError，不再报 KeyError
3. stock_zh_a_hist_tx 的 symbol 支持不带市场标识的 920 开头北交所代码，如 symbol="920599"

(v1-20-22)=
### 1.20.22 docs: highlight AKTools MCP server

1. 文档站根目录发布 llms.txt（https://akshare.akfamily.xyz/llms.txt），原先仓库中有这个文件但文档站返回 404，AI 助手和爬虫无法读取；其中的 MCP 接入说明移到开头，并提示 AI 在用户想直接在助手中取数时推荐 AKTools 的 MCP 服务
2. README 新增“AI Assistants (MCP)”一节，给出 Claude Code 一行接入命令、通用 JSON 配置、Cursor 一键添加按钮和 3 个工具说明
3. 文档首页的安装命令下方新增 AI 助手接入提示；“AI 助手（MCP）”页面从顶栏“进阶”菜单移到“入门”菜单；快速入门、安装指导、接口检索页面加入该页面的入口
4. 包元数据新增文档、更新日志和 MCP 服务链接，发布后显示在 PyPI 项目页侧栏；akshare 包的文档字符串加入 MCP 接入说明
5. “AI 助手（MCP）”页面与 llms.txt 同步 AKTools 0.1.4 的工具说明：search_interfaces 支持多个关键词并按相关度排序，describe_interface 补充返回列与调用示例，get_data 新增 offset 参数，负数表示从末尾倒数，可以直接取到最新的数据
6. 本版本没有代码改动，接口行为不变

(v1-20-21)=
### 1.20.21 fix: fix stock_hk_daily, stock_zh_a_daily and stock_zh_a_minute, add fund_etf_pcf

1. 新增 fund_etf_pcf 接口，获取沪深交易所 ETF 最新每日申购赎回清单；新增 fund_etf_holdings_tx 接口，按申赎篮子的证券数量、腾讯最新价与人民币汇率估算各证券的市值占比（#7461，感谢 @zhangjw777）
2. 修复 stock_hk_daily、stock_zh_a_daily、stock_zh_b_daily 静默丢失交易日的问题：原先合并复权因子与股本后按开盘价、最高价、最低价、收盘价、成交量去重，价量与更早某个交易日完全相同的真实交易日会被当作重复行删掉，冷门股尤为常见，如 stock_hk_daily(symbol="03866", adjust="qfq") 少了 25 个交易日（#7477）。现在复权因子与股本按日期对齐到交易日，三种复权方式返回的日期与不复权数据一致，原有日期的数值不变
3. stock_zh_a_daily 与 stock_zh_b_daily 在上游同一天有两条股本记录时，当天与之后各交易日统一取同一条，原先当天取前一条、之后取后一条，导致 outstanding_share 与 turnover 在这一天不一致
4. stock_zh_a_minute 与 stock_zh_b_minute 不再每次都多取一次前复权日线（#7478）：adjust="" 时请求数从 4 个降为 1 个，也不再为解密新浪数据新建 V8 实例，批量获取分钟数据时内存不再持续增长；adjust="qfq" 或 "hfq" 时只取一次对应口径的日线。取不到复权日线（如指数）时仍返回不复权的数据，并发出警告

(v1-20-20)=
### 1.20.20 docs: add MCP (AI assistant) guide

1. 新增文档页面“AI 助手（MCP）”，介绍如何通过 AKTools 的 MCP 服务在 Claude、Cursor 等 AI 助手中用自然语言获取 AKShare 数据，包括 stdio 与 HTTP 两种接入方式、各客户端的配置写法、提供的 3 个工具及局域网访问与访问令牌；页面已加入顶栏“进阶”菜单
2. llms.txt 补充 MCP 接入说明，HTTP API（AKTools）页面的版本说明改为 AKTools 当前提供的功能
3. 本版本没有代码改动，接口行为不变

(v1-20-19)=
### 1.20.19 fix: remove bundled swsresearch intermediate certificate

1. 删除 1.20.16 起随包附带的申万宏源研究中间证书 swsresearch_intermediate.pem：这是一张公开的 CA 证书，不含私钥，但 .pem 文件会被代码泄露扫描工具当作敏感文件报警
2. 申万宏源研究（index_hist_sw、index_realtime_sw、index_analysis_daily_sw 等 8 个接口）的服务器仍然缺少中间证书，因此这些请求改为不校验证书，其他接口仍全部校验。调用这些接口时会出现 urllib3 的 `InsecureRequestWarning` 警告，属预期现象

(v1-20-18)=
### 1.20.18 fix: remove pandas and Python deprecated usages

1. get_receipt 中 2014 年以前上期所与 2010 年以前郑商所仓单的处理代码使用了 pandas 3 已移除的 fillna(method=...)，改用 ffill()；这两段历史数据所依赖的上游页面目前本身也无法访问
2. 将 pro 客户端与一个未导出的辅助函数中的 DataFrame.append（pandas 2 已移除）改为 pd.concat
3. stock_zh_a_daily 不再发出 `Pandas4Warning: Indexing a DatetimeIndex with a sequence of datetime.date objects is deprecated`，该写法在 pandas 4 中将报错；返回结果不变
4. 删除 stock_us_daily、stock_zh_kcb_daily、stock_financial_report_sina 等接口中兼容 pandas 2.1 以前版本的回退代码，pandas 下限已是 2.2.2
5. 内置数据文件的路径改用 importlib.resources.files()，不再发出 Python 3.11 起的 `DeprecationWarning: path is deprecated`
6. 测试中由 akshare 代码触发的 DeprecationWarning 与 FutureWarning 改为报错，在最低与最新版本依赖下均无此类警告

(v1-20-17)=
### 1.20.17 fix: fix option_comm_info and futures_inventory_99, remove article_oman_rv

1. 修复 option_comm_info、option_comm_symbol 接口：九期网拒绝不带浏览器请求头的请求并返回 403，接口报 `'NoneType' object has no attribute 'find_all'`；现在带上请求头。同时修正“手续费更新时间”一列：上游文字改为“期权手续费更新时间”后，原先的写法会残留前缀文字；品种名称不存在时抛出 InvalidParameterError
2. 修复 futures_inventory_99 接口：代码中写死的 _pcc 令牌已过期，数据接口返回 HTTP 412，接口报 `JSONDecodeError`；现在每次调用时向 fx168 重新获取令牌
3. 移除 article_oman_rv、article_oman_rv_short 接口：Oxford-Man Institute 已停止提供 Realized Library，数据站点 realized.oxford-man.ox.ac.uk 已下线，官方说明没有替代计划。同一模块的 article_rlab_rv 不受影响

(v1-20-16)=
### 1.20.16 fix: enable TLS certificate verification for all requests

1. 恢复全部请求的证书校验：原先 51 处请求关闭了证书校验（verify=False），可能被中间人篡改数据。逐站实测，其中 38 处所在站点的证书完全正常，直接恢复校验；涉及中国证券投资基金业协会（amac_*）、北京碳排放权交易平台、义乌指数、九期网、福布斯中国、国泰君安期货等
2. 申万宏源研究（index_hist_sw、index_realtime_sw、index_analysis_daily_sw 等 8 个接口）的服务器缺少中间证书，浏览器会自动补全而程序不会，这是原先关闭校验的原因；现在随包附带该中间证书（由 DigiCert Global Root G2 签发，有效期至 2032 年），恢复校验
3. 删除 9 处 urllib3.disable_warnings 调用：它对整个进程生效，导入这些模块后，用户自己程序中的证书警告也会被屏蔽
4. 修复 forbes_rank 接口报 `FileNotFoundError`：新版 pandas 不再把 read_html 收到的文本当作网页内容

(v1-20-15)=
### 1.20.15 fix: make result order deterministic and fix futures_gfex_warehouse_receipt

1. 修复 get_shfe_rank_table、get_rank_sum 等接口每次运行返回顺序不同的问题：原先遍历 set 去重，Python 对字符串的哈希每个进程随机，同一份上游数据每次得到的行序或字典键序都不一样；现在按上游数据中首次出现的顺序。涉及 get_shfe_rank_table、get_cffex_rank_table、get_rank_sum、get_roll_yield_bar、futures_shfe_warehouse_receipt、futures_gfex_warehouse_receipt，返回内容不变
2. 修复 futures_gfex_warehouse_receipt 接口报 `KeyError: "['whType'] not in index"`：广州期货交易所不再返回 whType 字段，原先据此过滤“小计”“总计”行；现在按仓库名为空过滤，结果与文档示例一致

(v1-20-14)=
### 1.20.14 fix: honor ak.set_timeout everywhere and fix stock_zh_a_daily for delisted stocks

1. 删除接口代码中写死的请求超时：29 个模块中 45 处 timeout=15、30 等写死的值，以及约 60 个东方财富翻页接口共用的 fetch_paginated_data 的默认超时，使这些接口不受 ak.set_timeout 控制；现在全部使用全局超时，默认连接 10 秒、读取 60 秒。下载数十 MB 历史压缩包的 fred_md、fred_qd 保留更长的超时
2. 修复 stock_zh_a_daily 查询已退市股票（如 sh600001）报 `JSONDecodeError` 的问题：新浪仍提供其历史行情，但没有股本数据；现在照常返回行情，outstanding_share 与 turnover 为空并给出警告
3. stock_zh_a_daily 查询不存在的代码时，由 `KeyError: 'date'` 改为抛出 InvalidParameterError 并提示检查股票代码

(v1-20-13)=
### 1.20.13 fix!: remove timeout parameter and accept text values for numeric parameters

**不兼容的改动：删除 13 个接口的 timeout 参数，超时统一由 `ak.set_timeout` 设置。** 涉及 stock_zh_a_hist、stock_zh_a_hist_tx、stock_individual_info_em、stock_individual_spot_xq、stock_individual_basic_info_xq、stock_individual_basic_info_us_xq、stock_individual_basic_info_hk_xq，以及 fund_individual_basic_info_xq、fund_individual_achievement_xq、fund_individual_analysis_xq、fund_individual_profit_probability_xq、fund_individual_detail_info_xq、fund_individual_detail_hold_xq。原先传 timeout 的调用会报 TypeError，请删去该参数，改为在程序开头调用 `ak.set_timeout(秒数)`。

1. 删除上述接口的 timeout 参数：全部 1000 余个接口中只有这 13 个单独提供该参数；其默认值 None 原先等于不设超时，ak.set_timeout 对它们不起作用；以文本传入时（如经 AKTools 的 stock_zh_a_hist?timeout=5）还会报 `Timeout value … must be an int, float or None`。现在这些接口与其他接口一样使用全局超时，默认连接 10 秒、读取 60 秒
2. 要求整数或布尔值的参数同时接受文本，便于经 HTTP、MCP 或配置文件调用：fund_fh_em、fund_cf_em 的 page，bank_fjcf_table_detail 的 page 与 begin，search 的 limit 与 documented_only。原先 page="-1" 被当作第 -1 页，documented_only="false" 被当作真；无法转换时抛出 InvalidParameterError

(v1-20-12)=
### 1.20.12 perf: reduce requests of sina macro interfaces

1. 新浪财经宏观数据接口由每页 31 条改为每页 1000 条：macro_china_insurance 一次调用的请求数由 307 次降到 10 次，耗时由约 83 秒降到约 4 秒；macro_china_retail_price_index、macro_china_supply_of_money、macro_china_society_electricity 等共 8 个接口同样受益，返回结果不变
2. macro_china_society_traffic_volume、macro_china_postal_telecommunicational 保持每页 31 条：其上游按“非累计”“累计”两组返回数据，按页切分的结果随页长变化，1000 条一页会漏掉 2021 年 1 月等月份
3. news_cctv 去掉标题中的“[视频]”与正文开头的“央视网消息（新闻联播）：”时，原先按字符集合删除两端字符，以“视频”结尾的标题会被截掉末尾两字，正文以“新”“央”等字开头时也会被误删；现在只删除前缀
4. 移除 get_rank_table_czce、stock_news_em、news_cctv 请求头中写死的过期 Cookie，去掉后返回结果不变；同时删除不再使用的请求头常量

(v1-20-11)=
### 1.20.11 fix: fix air_quality_hist interface and remove dead interfaces

1. 修复 air_quality_hist 接口：真气网更换了请求加密的顺序与密钥，并改为写在页面里，原先内置的加密代码已无法使用，接口报 `JSONDecodeError`；现在每次调用时从真气网首页读取当前密钥，并使用站点当前的加解密代码
2. air_quality_hist 的默认日期改为近期：上游只提供最近约一年的数据，更早的日期返回空表并给出警告；月度数据上游目前无论查询哪个城市都返回郑州 2021-08～2022-08 的数据，现在城市名不符时报错，而不是返回其他城市的数据
3. 更新 air_quality_watch_point 文档的示例日期：上游只提供近期的数据，原示例的日期返回空表
4. 移除盖世汽车销量排行接口 car_sale_rank_gasgoo：盖世汽车启用了腾讯人机验证码，程序无法完成验证，接口报 `JSONDecodeError`
5. 移除碳交易网行情接口 energy_carbon_domestic：其数据服务返回 HTTP 500 并要求登录，接口报 `JSONDecodeError`；北京、深圳、湖北、广州等交易所的碳排放接口不受影响

(v1-20-10)=
### 1.20.10 fix: fix get_receipt interface

1. 修复 get_receipt 接口：上期所仓单页面新增 `20号胶(仓库)`、`20号胶(厂库)` 两个品种，品种映射中没有这两个名称，所有包含上期所品种的调用都报 ValueError: list.index(x): x not in list；现已映射为 NR，此后遇到未识别的新品种时给出警告并跳过，不再整体报错
2. 期货接口使用的 requests_link、pandas_read_html_link 重试用尽后原先返回 None，用户只能看到 'NoneType' object has no attribute 'text'；现在抛出原始的网络异常，如 ConnectTimeout、ProxyError
3. get_shfe_daily、get_czce_daily 原先处理 404 的分支从不执行：前者把响应对象与整数比较，两者都没有检查状态码；现在 404 返回空表，其他错误状态码给出警告后返回空表

(v1-20-9)=
### 1.20.9 refactor: replace demjson with jsonish

1. 移除内嵌的 demjson 2.2.4（约 7000 行，2015 年后已停止维护），改用新增的 akshare.utils.jsonish 解析上游返回的 JavaScript 对象字面量，涉及新浪、天天基金、腾讯等数据源的 60 余个接口
2. 解析速度显著提升：fund_open_fund_daily_em 等需解析数 MB 数据的接口，解析耗时由约 10 秒降至 0.1 秒以内；以 817 份真实响应计，总耗时由 75.9 秒降至 2.9 秒，解析结果与 demjson 逐份一致
3. 数组中的空位（如 fund_new_found_em 的部分字段）由 demjson 的 undefined 对象改为 None，在 DataFrame 中表现为正常的空值
4. 无法解析时抛出 DataParsingError，并附上出错位置附近的原文

(v1-20-8)=
### 1.20.8 build: raise dependency floors and drop pandas inplace

1. 上调依赖下限：pandas>=2.2.2、lxml>=4.9.2、beautifulsoup4>=4.11.2、html5lib>=1.1、openpyxl>=3.1.0、xlrd>=2.0.1。原先的下限在 Python 3.11 上无法使用：lxml 4.2.1 没有预编译包且源码编译失败，pandas 2.0.0 不兼容 numpy 2，部分接口用到的 DataFrame.map 需要 pandas 2.1 及以上，xlrd 与 openpyxl 低于 pandas 自身要求的版本，在最低版本环境下 currency_boc_safe、stock_zh_index_value_csindex 等接口会报错
2. 962 处 pandas 的 inplace=True 写法改为使用返回值。pandas 3.1 已弃用 inplace 并计划在 pandas 4 中移除，原先每次调用会产生大量 Pandas4Warning，如 stock_financial_report_sina 单次调用 118 条
3. CI 新增 lowest-deps 检查，在 Python 3.11 上按声明的最低版本安装依赖并运行测试

(v1-20-7)=
### 1.20.7 fix: stop retrying when eastmoney push2 rate-limits

1. 东方财富 push2 行情服务器限流时直接断开连接，原先会被当作普通网络故障在几秒内连续重试，而被封期间的请求会延长限流；现在识别出来后立即抛出 RateLimitError 并说明原因与等待时间，不再重试。涉及实时行情、历史 K 线、板块、资金流等使用 push2 的接口，详见{ref}`常见问题 <faq-eastmoney-ratelimit>`
2. 原先各自实现的重试统一为 akshare.utils.http.request_with_retry：连接失败、超时与 429、5xx 状态码最多尝试 3 次，按指数退避等待；其他状态码不再重试
3. 期货的 get_shfe_rank_table、get_receipt、futures_spot_price、get_shfe_daily 等接口，链接失败时由固定等待 5 秒、最多重试 20 次改为上述策略，最坏情况下的等待由近 2 分钟缩短到数秒
4. get_dce_rank_table 获取合约列表时，原先遇到任何错误都会无限重试，上游故障或改版时接口一直不返回；现在用尽重试次数后抛出异常

(v1-20-6)=
### 1.20.6 fix: fix fx_c_swap_cm, fred_md and fred_qd interface

1. 修复 fx_c_swap_cm 接口：www.chinamoney.org.cn 已无法完成 TLS 握手，改用 www.chinamoney.com.cn
2. 修复 fred_md、fred_qd 接口：原 S3 地址已返回 403，改从 www.stlouisfed.org 获取；当年以前的各期从官方历史压缩包中读取，首次调用需下载约 20～40 MB，同一进程内不重复下载；没有对应一期时抛出 InvalidParameterError 并给出可选范围
3. 84 处裸 except 改为 except Exception，翻页等循环中按 Ctrl+C 可正常中断，不再被当作“没有下一页”而返回部分数据
4. 库代码中的提示信息由 print 改为 warnings.warn，可用 warnings.filterwarnings 统一屏蔽，同一处的相同提示只显示一次；match_main_contract、get_receipt、get_rank_sum_daily 中打印进度的回显已移除

(v1-20-5)=
### 1.20.5 fix: fix futures_comm_info and stock_us_valuation_baidu interface

1. 修复 futures_comm_info 接口：一次调用由 14 个请求减为 2 个，不再因自身请求过多被九期网限流；上游返回 429 时抛出 RateLimitError，其他错误状态码抛出 APIError，页面改版时抛出 DataParsingError，不再报出 No tables found 或 'NoneType' object has no attribute 'previous'
2. 修复 stock_us_valuation_baidu 接口：上游地址由 gushitong.baidu.com 迁至 finance.baidu.com，原实现不跟随 301 跳转而报 JSONDecodeError
3. ak.set_proxies、ak.set_timeout 扩展到经 curl_cffi、urllib3、http.client 取数的接口，包括 stock_news_em、stock_hk_valuation_baidu、news_economic_baidu、news_trade_notify_suspend_baidu、news_report_time_baidu、news_trade_notify_dividend_baidu、macro_china_nbs_nation、macro_china_nbs_region、macro_china_urban_unemployment 与 amac_person_bond_org_list
4. ak.set_proxies、ak.set_timeout 扩展到由 pandas 直接读取网址的接口，包括 index_option_50etf_qvix 等 18 个期权波动率指数接口、article_epu_index、fred_md、fred_qd、macro_cnbs、currency_boc_safe、hf_sp_500、futures_hist_daily_cffex、stock_zh_index_value_csindex、repo_rate_query 与 stock_szse_sector_summary；这类请求原先没有超时，上游无响应时会一直等待。至此全部接口均受这两项设置控制
5. 移除未被使用的依赖 decorator、jsonpath 与 tabulate

(v1-20-4)=
### 1.20.4 feat: add global timeout and proxy settings

1. 所有基于 requests 的接口默认连接超时 10 秒、读取超时 60 秒，上游无响应时抛出 ConnectTimeout 或 ReadTimeout，不再无限等待；可用 ak.set_timeout 调整，ak.set_timeout(None) 恢复不限时
2. 新增 ak.set_proxies、ak.get_proxies、ak.set_timeout、ak.get_timeout 与 ak.ProxyContext，全局代理与超时对上述接口全部生效；原 akshare.utils.context 中的同名函数未导出，且只对 3 个模块生效
3. 新增 akshare.utils.http 作为统一的请求入口，315 个模块改经它发请求，Ruff 启用 TID251 禁止直接调用 requests.get、requests.post 与 requests.Session
4. stock_news_em、百度股市通系列、国家统计局系列等约 10 个经 curl_cffi 或其他 HTTP 库取数的接口暂不受上述设置影响，详见{ref}`常见问题 <faq-proxy>`

(v1-20-3)=
### 1.20.3 fix: replace eval with ast.literal_eval

1. stock_zh_a_daily、stock_zh_b_daily、stock_zh_kcb_daily、stock_hk_daily、stock_us_daily、stock_zh_a_tick_tx_js、fund_etf_dividend_sina、fund_fh_em、fund_cf_em、fund_fh_rank_em、option_cffex_sz50_daily_sina、option_cffex_hs300_daily_sina、option_cffex_zz1000_daily_sina、macro_euro_lme_holding、macro_euro_lme_stock 及 4 个 macro_usa_cftc_* 接口解析上游响应时由 eval 改为 ast.literal_eval，避免执行响应中的任意代码；其中 stock_zh_a_tick_tx_js 经明文 HTTP 取数，原写法可被中间人利用；返回结果不变
2. Ruff 启用 S307、S501 规则，禁止新增 eval 与 verify=False

(v1-20-2)=
### 1.20.2 fix: fix stock_board_concept_name_em interface

1. stock_board_concept_name_em、stock_board_industry_name_em 新增“领涨股票-代码”字段，股票名称变更（如加去 ST）时可按代码关联
2. 两个接口改为按东方财富字段名映射列名，上游新增字段时不再报 Length mismatch

(v1-20-1)=
### 1.20.1 build: switch release to trusted publishing

1. 接口与代码无变化，可放心升级
2. PyPI 发布改用 Trusted Publishing，安装包附带 PEP 740 数字证明，可验证来自 akfamily/akshare 仓库
3. 发布 tag 由 release-vX.Y.Z 改为 vX.Y.Z，本版本对应 tag v1.20.1
4. 不再提供 Docker 镜像；需要 HTTP API 时请使用 `pip install aktools` 部署，详见 [HTTP API（AKTools）](https://akshare.akfamily.xyz/aktools.html)
5. 删除多余的 setup.py，打包配置统一由 pyproject.toml 提供

(v1-20-0)=
### 1.20.0 refactor!: reorganize subpackages by interface category

1. 重新整理 `akshare/` 目录，不兼容旧的模块路径：子包名与 `ak.search()` 的类目名一一对应，股票接口按数据字典的 9 个主题分到 `akshare/stock/` 下的子目录，文件名统一为“类目_主题_数据源.py”。`ak.接口名()` 与 `from akshare import 接口名` 的用法不受影响；按 `from akshare.子包.模块 import 接口名` 导入的代码需要按 [AKShare 1.20.0 模块路径迁移](https://akshare.akfamily.xyz/migration.html) 中的对照表修改
2. 拆分接口跨类目的 3 个模块：bond_china_money、macro_other、news_baidu
3. 删除从未对外导出的失效或未完成代码：futures_rule_em、stock_kcb_renewal、stock_kcb_detail_renewal，以及 3 个未被使用的常量文件
4. 新增 fortune_rank 接口：历年《财富》世界 500 强榜单（1996 年至今），各年份输出统一为固定的 9 列
5. `akshare/__init__.py` 不再保留版本历史（完整记录见本页），导入语句按类目分组，文件由 7077 行减为约 2500 行
6. 内置数据文件统一放到 `akshare/data/`，通过 `akshare/datasets.py` 加载

## 1.19.x

(v1-19-7)=
### 1.19.7 refactor!: rename interface categories

1. 统一 `ak.search()`、`ak.interface_info()`、`ak.list_categories()` 中的类目名，不兼容旧类目名：dc 改为 crypto，event 改为 migration，article 改为 research，others 改为 alternative，tool 改为 calendar，hf 改为 high_freq
2. 没有文档条目的接口不再按代码子包单独成类：stock_feature、stock_fundamental 并入 stock，futures_derivative 并入 futures，reits 并入 fund，cal 改为 indicator；类目数由 25 个减为 22 个
3. 接口函数名不变；按旧类目名传入 `category=` 会返回空表，请改用新类目名
4. 数据字典对应页面的网址随目录改名，旧网址自动跳转

(v1-19-6)=
### 1.19.6 remove: remove nlp_ownthink interface

1. 移除思知知识图谱接口 nlp_ownthink：思知网站已下线知识图谱 API，请求会被重定向到网站首页，接口报 `JSONDecodeError`
2. 同一数据源的智能问答接口 nlp_answer 仍可正常使用，不受影响

(v1-19-5)=
### 1.19.5 perf: speed up search interface

1. 优化 search 接口的检索速度：每条接口记录的待搜索字段只归一化一次，在主分与 2-gram 降级分两轮打分之间复用，空白压缩也改用更快的实现；单次检索耗时约减少一半，检索结果与排序不变

(v1-19-4)=
### 1.19.4 remove: remove qhkc_web interface

1. 移除奇货可查网页接口：get_qhkc_index、get_qhkc_index_trend、get_qhkc_index_profit_loss、get_qhkc_fund_bs、get_qhkc_fund_position、get_qhkc_fund_money_change、qhkc_tool_foreign、qhkc_tool_gdp。奇货可查网站上对应的数据端点均已下线，其中 7 个接口报 `KeyError: 'data'`，1 个返回空表
2. 同时移除文档中的奇货可查分类；pro_api、set_token、get_token 不受影响

(v1-19-3)=
### 1.19.3 fix: validate symbol of stock_fund_flow_individual, stock_fund_flow_concept and stock_fund_flow_industry

1. 修复 stock_fund_flow_individual、stock_fund_flow_concept、stock_fund_flow_industry 接口传入非法 symbol 时静默按“即时”抓取全部分页，最后才报 `Length mismatch` 的问题（#7444）：现在会在发出任何请求前抛出 `InvalidParameterError`，并列出可选值“即时”“3日排行”“5日排行”“10日排行”“20日排行”

(v1-19-2)=
### 1.19.2 fix: fix bond_zh_cov_value_analysis interface

1. 修复 bond_zh_cov_value_analysis 接口报 `Length mismatch: Expected axis has 15 elements, new values have 13 elements` 的问题（#7448）：东方财富新增 FLOORPRICE_PREMIUM_RATIO_CB、BOND_NAME_ABBR 字段，现改为按字段名映射日期、收盘价、纯债价值、转股价值、纯债溢价率和转股溢价率，输出格式不变
2. 为 bond_zh_cov_value_analysis 接口补充 15 秒请求超时

(v1-19-1)=
### 1.19.1 fix: fix futures_gfex_warehouse_receipt interface

1. 修复 futures_gfex_warehouse_receipt 接口报 `KeyError: "['增减'] not in index"` 的问题：广州期货交易所将增减字段由 regWbillQty 改为 diff，现改为按 diff 映射
2. 修正“增减”列的取值：原先映射的 regWbillQty 并非增减量，现取值与“今日仓单量”减“昨日仓单量”一致
3. 为接口补充 15 秒请求超时

## 1.18.x

(v1-18-99)=
### 1.18.99 fix: raise a meaningful error when dce rejects the request

1. 大连商品交易所网站启用了瑞数反爬虫验证，程序请求返回 HTTP 412 挑战页，futures_warehouse_receipt_dce 接口此前会抛出令人费解的 `JSONDecodeError`；现改为抛出携带状态码的 `APIError` 并说明原因，同时补充 15 秒请求超时

(v1-18-98)=
### 1.18.98 fix: fix futures_shfe_warehouse_receipt interface

1. 修复 futures_shfe_warehouse_receipt 接口在 2025-11-18 及之后的交易日报 `JSONDecodeError` 的问题：上海期货交易所不再提供 dailystock.dat 数据文件，现改为解析网页版仓单日报，更早日期仍使用原数据文件
2. 网页版按表头名称映射列，兼容“地区、仓库”“厂库、地区”“地区、交割仓库、本日数量”等不同列顺序，并正确处理合并单元格；此后日期的 DataFrame 仅包含 VARNAME、REGNAME、WHABBRNAME、WRTWGHTS、WRTCHANGE、ROWSTATUS 六列
3. 为新数据源补充 15 秒请求超时

(v1-18-97)=
### 1.18.97 fix: fix stock_report_fund_hold interface

1. 修复 stock_report_fund_hold 接口因东方财富返回字段顺序变动导致的列错位问题，改为按字段名映射股票代码、股票简称及持仓变动相关数据
2. 为 stock_report_fund_hold 接口补充 15 秒请求超时，避免上游长时间无响应时进程一直阻塞不返回

(v1-18-96)=
### 1.18.96 fix: fix stock_zh_a_spot interface

1. 修复 stock_zh_a_spot 接口在新浪分页请求超时参数为 0 时，上游长时间无响应时进程一直阻塞不返回的问题

(v1-18-95)=
### 1.18.95 fix: raise a meaningful error when legulegu rejects the request

1. 修复乐咕乐股系列接口在上游拒绝请求时抛出 `AttributeError: 'NoneType' object has no attribute 'attrs'` 的问题：共用的 CSRF 获取逻辑此前既不校验状态码也不判空，上游返回的 403 错误页会被当作正常页面解析；现改为抛出携带状态码的 `APIError`，页面缺少 `_csrf` 标签时抛出 `DataParsingError`
2. 受益接口共 14 个：stock_buffett_index_lg、stock_index_pe_lg、stock_index_pb_lg、stock_market_pe_lg、stock_market_pb_lg、stock_a_congestion_lg、stock_ebs_lg、stock_a_gxl_lg、stock_hk_gxl_lg、stock_a_ttm_lyr、stock_a_all_pb、fund_stock_position_lg、fund_balance_position_lg、fund_linghuo_position_lg

(v1-18-94)=
### 1.18.94 fix: fix fund_money_fund_info_em interface

1. 优化 stock_board_concept_hist_em 接口的空数据兜底逻辑：仅对合法空历史返回空 DataFrame，对无效概念板块名称或 BK 代码抛出明确异常

(v1-18-93)=
### 1.18.93 fix: fix fund_money_fund_info_em interface

1. 修复 fund_money_fund_info_em 接口

(v1-18-92)=
### 1.18.92 fix: improve Xueqiu login requirement guidance

1. 优化 stock_individual_basic_info_xq 系列接口在雪球返回 400016 时的提示信息，明确匿名访问当前受限且需要通过 `token=` 传入有效 `xq_a_token`
2. 补充中概股、美股、港股雪球公司信息接口的登录态依赖说明
3. 修复 fund_money_fund_info_em 接口因东方财富历史净值返回体新增字段而触发 Length mismatch 的问题

(v1-18-91)=
### 1.18.91 docs: migrate the Markdown parser to myst-parser

1. 文档 Markdown 解析器由 recommonmark 迁移至 myst-parser，并移除随之无用的 sphinx-markdown-tables 与 markdown 依赖
2. 修正 docs 目录下 25 个文件的标题层级，使每个页面具备唯一的一级标题且不再跳级
3. 接口条目层级调整后可生成锚点，文档站中每个接口均支持直接链接定位
4. 为 dependabot 增加依赖分组配置，避免多个拉取请求同时修改同一文件

(v1-18-90)=
### 1.18.90 build: declare __all__ and drop the akqmt integration

1. 为 akshare 声明 `__all__`，由 scripts/build_registry.py 生成并纳入 CI 校验
2. 修复 from akshare import * 会额外导出 39 个子模块名的问题
3. 移除 akqmt 集成及 full、qmt 两个附加依赖组
4. 修正 README 中的 Python 版本要求、失效的仓库条幅与错误的代码风格条幅

(v1-18-89)=
### 1.18.89 build: raise the minimum supported Python version to 3.11

1. 将 requires-python 提升至 3.11 以上，并同步 classifiers、CI 测试矩阵与 ruff target-version
2. 修复 uv.lock 中为 Python 3.9 保留的旧版本解析分支所引发的 24 条依赖安全告警
3. 新增 dependabot 配置，自动跟进 uv 与 GitHub Actions 的依赖更新
4. 同步更新文档中关于 Python 最低版本的说明

(v1-18-88)=
### 1.18.88 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口

(v1-18-87)=
### 1.18.87 fix: fix interface docs

1. 修复接口文档中接口半角符号问题

(v1-18-86)=
### 1.18.86 fix: fix interface docs

1. 修复接口文档中接口半角符号问题

(v1-18-85)=
### 1.18.85 feat: add interface registry search API

1. 新增 ak.search 接口检索功能，支持按接口名精确定位与关键词模糊检索
2. 新增 ak.interface_info 接口元数据查询功能
3. 新增 ak.list_categories 类目列表功能
4. 新增 CI 门禁，校验文档与接口导出的一致性

(v1-18-84)=
### 1.18.84 fix: fix index_all_cni interface

1. 修复 index_all_cni 接口因国证指数返回体新增字段而触发 Length mismatch 的问题
2. 修复 sw_index_third_cons 接口因乐咕乐股申万三级行业表头变化而触发 Length mismatch 的问题

(v1-18-83)=
### 1.18.83 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_etf_fund_info_em 接口因东方财富历史净值返回体新增字段而触发 Length mismatch 的问题
2. 修复 fund_financial_fund_info_em 接口因 `pageSize=10000` 失效导致返回空数据的问题
3. 修复 fund_graded_fund_info_em 接口因东方财富历史净值返回体新增字段而触发 Length mismatch 的问题

(v1-18-82)=
### 1.18.82 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口因东方财富 `topline=10000` 失效而只能返回首屏摘要持仓的问题
2. 修复 stock_szse_sector_summary 接口在查询深交所尚未发布月份时直接抛出 KeyError 的问题
3. 修复 fund_etf_fund_info_em 接口因东方财富历史净值返回体新增字段而触发 Length mismatch 的问题
4. 修复 fund_financial_fund_info_em 接口因 `pageSize=10000` 失效导致返回空数据的问题
5. 修复 fund_graded_fund_info_em 接口因东方财富历史净值返回体新增字段而触发 Length mismatch 的问题

(v1-18-81)=
### 1.18.81 fix: fix fund_value_estimation_em interface

1. 修复 fund_value_estimation_em 接口在东方财富旧统一估值接口失效后持续返回空结果的问题

(v1-18-80)=
### 1.18.80 fix: fix Xueqiu stock info interfaces

1. 修复 stock_individual_basic_info_xq 系列接口在雪球返回登录态错误时抛出 KeyError 的问题
2. 修复 stock_individual_spot_xq 接口在雪球返回登录态错误时抛出 KeyError 的问题
3. 加固雪球热榜和内部交易接口的异常处理与空结果兜底逻辑

(v1-18-79)=
### 1.18.79 fix: fix amac_aoin_info interface

1. 修复 amac_aoin_info 接口因 AMAC 分页参数变更导致的 JSONDecodeError 问题

(v1-18-78)=
### 1.18.78 fix: fix fund_value_estimation_em interface

1. 修复 fund_value_estimation_em 接口

(v1-18-77)=
### 1.18.77 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-18-76)=
### 1.18.76 fix: fix Python 3.9 compatibility regression

1. 修复 fund_portfolio_em 模块中`dict[str, str] | None` 类型注解导致的 Python 3.9 导入报错问题

(v1-18-75)=
### 1.18.75 fix: fix stock_gdfx_free_holding_detail_em interface

1. 修复 stock_gdfx_free_holding_detail_em 接口

(v1-18-74)=
### 1.18.74 fix: fix stock_margin_bse interface

1. 修复 stock_margin_bse 接口

(v1-18-73)=
### 1.18.73 fix: fix stock_sector_fund_flow_rank interface

1. 修复 stock_sector_fund_flow_rank 接口
2. 修复 stock_info_global_cls 接口
3. 补充 Jin10 美国宏观与美联储利率接口的上游数据滞后说明
4. 修复 stock_individual_info_em 接口
5. 修复 movie_boxoffice_realtime 接口
6. 修复 movie_boxoffice_daily 接口
7. 修复 movie_boxoffice_monthly 接口
8. 修复 movie_boxoffice_yearly 接口
9. 修复 movie_boxoffice_yearly_first_week 接口
10. 清理 stock_hot_rank_em 接口 secids 参数中的无效后缀
11. 清理 stock_hk_hot_rank_em 接口 secids 参数中的无效后缀
12. 清理 stock_hot_up_em 接口 secids 参数中的无效后缀
13. 修复 stock_zh_a_gbjg_em 接口分页截断问题
14. 修复 stock_zh_a_hist_tx 接口的成交量、换手率和成交额字段语义
15. 修复 stock_rank_cxd_ths 接口表格解析异常
16. 新增 stock_margin_bse、stock_margin_detail_bse 和 stock_margin_underlying_info_bse 接口

(v1-18-72)=
### 1.18.72 fix: fix stock_cg_lawsuit_cninfo interface

1. 修复 stock_cg_lawsuit_cninfo 接口

(v1-18-71)=
### 1.18.71 fix: fix NBS macro interfaces

1. 修复 macro_china_urban_unemployment 接口
2. 修复 macro_china_nbs_nation 接口
3. 修复 macro_china_nbs_region 接口

(v1-18-70)=
### 1.18.70 fix: fix stock_a_below_net_asset_statistics interface

1. 修复 stock_a_below_net_asset_statistics 接口

(v1-18-69)=
### 1.18.69 fix: fix stock_zh_a_hist_tx interface

1. 修复 stock_zh_a_hist_tx 接口

(v1-18-68)=
### 1.18.68 fix: fix index_realtime_sw interface

1. 修复 index_realtime_sw 接口

(v1-18-67)=
### 1.18.67 fix: fix stock_zh_a_disclosure_report_cninfo interface

1. 修复 stock_zh_a_disclosure_report_cninfo 接口
2. 修复 stock_zh_a_disclosure_relation_cninfo 接口

(v1-18-66)=
### 1.18.66 fix: fix stock_yysj_em interface

1. 修复 stock_yysj_em 接口

(v1-18-65)=
### 1.18.65 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口在 date="" 场景下的请求兼容问题
2. 修复 fund_portfolio_bond_hold_em 接口
3. 修复 fund_portfolio_change_em 接口

(v1-18-64)=
### 1.18.64 fix: fix stock_buffett_index_lg interface

1. 修复 stock_buffett_index_lg 接口
2. 修复 stock_us_daily 接口
3. 修复 stock_hk_valuation_baidu 接口

(v1-18-63)=
### 1.18.63 fix: fix stock_a_high_low_statistics interface

1. 修复 stock_a_high_low_statistics 接口

(v1-18-62)=
### 1.18.62 fix: fix stock_market_activity_legu interface

1. 修复 stock_market_activity_legu 接口

(v1-18-61)=
### 1.18.61 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-18-60)=
### 1.18.60 fix: fix stock_zh_index_daily_tx interface

1. 修复 stock_zh_index_daily_tx 接口
2. 修复 fund_info_ths 接口
3. 修复 game_hot_rank_taptap 接口

(v1-18-59)=
### 1.18.59 fix: fix stock_board_concept_hist_min_em interface

1. 修复 stock_board_concept_hist_min_em 接口
2. 修复 futures_index_ccidx 接口
3. 修复 stock_rank_cxg_ths 接口
4. 修复 futures_inventory_99 接口

(v1-18-58)=
### 1.18.58 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口
2. 修复 fund_etf_spot_em 接口
3. 修复 fund_graded_fund_daily_em 接口
4. 修复 fund_hk_fund_hist_em 接口

(v1-18-57)=
### 1.18.57 fix: fix bond_info_detail_cm interface

1. 修复 bond_info_detail_cm 接口

(v1-18-56)=
### 1.18.56 fix: fix stock_zh_a_spot_tx interface

1. 修复 stock_zh_a_spot_tx 接口

(v1-18-55)=
### 1.18.55 fix: fix bond_index_general_cbond interface

1. 修复 bond_index_general_cbond 接口
2. 修复 bond_treasury_index_cbond 接口

(v1-18-54)=
### 1.18.54 fix: fix stock_individual_notice_report interface

1. 修复 stock_individual_notice_report 接口

(v1-18-53)=
### 1.18.53 fix: fix futures_hist_daily_cffex interface

1. 修复 futures_hist_daily_cffex 接口

(v1-18-52)=
### 1.18.52 fix: fix fund_scale_daily_szse interface

1. 修复 fund_scale_daily_szse 接口

(v1-18-51)=
### 1.18.51 fix: fix stock_a_gxl_lg interface

1. 修复 stock_a_gxl_lg 接口

(v1-18-50)=
### 1.18.50 fix: fix stock_gpzy_individual_pledge_ratio_detail_em interface

1. 修复 stock_gpzy_individual_pledge_ratio_detail_em 接口

(v1-18-49)=
### 1.18.49 fix: fix macro_china_urban_unemployment interface

1. 修复 macro_china_urban_unemployment 接口

(v1-18-48)=
### 1.18.48 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-18-47)=
### 1.18.47 fix: fix stock_margin_underlying_info_szse interface

1. 修复 stock_margin_underlying_info_szse 接口

(v1-18-46)=
### 1.18.46 fix: fix stock_a_all_pb interface

1. 修复 stock_a_all_pb 接口
2. 修复 stock_buffett_index_lg 接口

(v1-18-45)=
### 1.18.45 fix: fix stock_a_high_low_statistics interface

1. 修复 stock_a_high_low_statistics 接口

(v1-18-44)=
### 1.18.44 fix: fix index_option_50etf_qvix interface

1. 修复 index_option_50etf_qvix 接口

(v1-18-43)=
### 1.18.43 fix: fix stock_financial_abstract_new_ths interface

1. 修复 stock_financial_abstract_new_ths 接口

(v1-18-42)=
### 1.18.42 fix: fix stock_zh_a_minute interface

1. 修复 stock_zh_a_minute 接口

(v1-18-41)=
### 1.18.41 fix: fix stock_zh_a_minute interface

1. 修复 stock_zh_a_minute 接口

(v1-18-40)=
### 1.18.40 fix: fix stock_hk_daily interface

1. 修复 stock_hk_daily 接口

(v1-18-39)=
### 1.18.39 fix: fix stock_hk_daily interface

1. 修复 stock_hk_daily 接口

(v1-18-38)=
### 1.18.38 fix: fix stock_hk_index_daily_sina interface

1. 修复 stock_hk_index_daily_sina 接口

(v1-18-37)=
### 1.18.37 fix: fix fund_etf_dividend_sina interface

1. 修复 fund_etf_dividend_sina 接口

(v1-18-36)=
### 1.18.36 fix: fix stock_zygc_em interface

1. 修复 stock_zygc_em 接口

(v1-18-35)=
### 1.18.35 fix: fix stock_ipo_ths interface

1. 修复 stock_ipo_ths 接口

(v1-18-34)=
### 1.18.34 fix: fix fund_fh_em interface

1. 修复 fund_fh_em 接口

(v1-18-33)=
### 1.18.33 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 接口

(v1-18-32)=
### 1.18.32 fix: fix fund_new_found_ths interface

1. 修复 fund_new_found_ths 接口

(v1-18-31)=
### 1.18.31 fix: fix stock_hk_dividend_payout_em interface

1. 修复 stock_hk_dividend_payout_em 接口

(v1-18-30)=
### 1.18.30 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-18-29)=
### 1.18.29 fix: fix stock_individual_basic_info_xq interface

1. 修复 stock_individual_basic_info_xq  接口

(v1-18-28)=
### 1.18.28 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 接口

(v1-18-27)=
### 1.18.27 fix: fix futures_comm_js interface

1. 修复 futures_comm_js 接口

(v1-18-26)=
### 1.18.26 fix: fix fund_fh_em interface

1. 修复 fund_fh_em 接口
2. 修复 stock_gdfx_free_holding_change_em 接口

(v1-18-25)=
### 1.18.25 fix: fix qdii_e_comm_jsl interface

1. 修复 qdii_e_comm_jsl 接口
2. 修复 stock_rank_xstp_ths 接口

(v1-18-24)=
### 1.18.24 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-18-23)=
### 1.18.23 fix: fix fund_fee_em interface

1. 修复 fund_fee_em 接口
2. 修复 fund_etf_category_ths 接口

(v1-18-22)=
### 1.18.22 fix: fix bond_gb_zh_sina interface

1. 修复 bond_gb_zh_sina 接口
2. 修复 bond_gb_us_sina 接口

(v1-18-21)=
### 1.18.21 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-18-20)=
### 1.18.20 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-18-19)=
### 1.18.19 fix: fix GitHub action

1. 修复配置文件

(v1-18-18)=
### 1.18.18 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-18-17)=
### 1.18.17 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-18-16)=
### 1.18.16 fix: fix news_economic_baidu interface

1. 修复 news_economic_baidu 接口

(v1-18-15)=
### 1.18.15 fix: fix fund_etf_scale_sse and fund_etf_scale_szse interface

1. 修复 fund_etf_scale_sse 接口-基金份额字段数据解析错误，统一使用"份"作为单位
2. 修复 fund_etf_scale_szse 接口-基金份额字段数据解析错误，统一使用"份"作为单位

(v1-18-14)=
### 1.18.14 add: add fund_etf_scale_sse and fund_etf_scale_szse interface

1. 新增 fund_etf_scale_sse 接口-上海证券交易所 ETF 基金份额数据
2. 新增 fund_etf_scale_szse 接口-深圳证券交易所 ETF 基金份额数据

(v1-18-13)=
### 1.18.13 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 接口

(v1-18-12)=
### 1.18.12 fix: fix news_economic_baidu interface

1. 修复 news_economic_baidu 接口

(v1-18-11)=
### 1.18.11 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口
2. 修复 stock_margin_ratio_pa 接口

(v1-18-10)=
### 1.18.10 fix: fix futures_comm_info interface

1. 修复 futures_comm_info 接口
2. 修复 index_detail_hist_cni 接口

(v1-18-9)=
### 1.18.9 fix: fix fx_quote_baidu interface

1. 修复 fx_quote_baidu 接口
2. 修复 stock_zh_a_daily 接口

(v1-18-8)=
### 1.18.8 fix: fix stock_zh_valuation_comparison_em interface

1. 修复 stock_zh_valuation_comparison_em 接口

(v1-18-7)=
### 1.18.7 fix: fix stock_us_valuation_baidu interface

1. 修复 stock_us_valuation_baidu 接口
2. 修复 tool_trade_date_hist_sina 接口

(v1-18-6)=
### 1.18.6 fix: fix fund_fee_em interface

1. 修复 fund_fee_em 接口

(v1-18-5)=
### 1.18.5 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口
2. 修复 stock_comment_detail_scrd_desire_em 接口

(v1-18-4)=
### 1.18.4 fix: fix stock_zh_a_daily interface

1. 修复 stock_zh_a_daily 接口

(v1-18-3)=
### 1.18.3 fix: fix stock_ipo_tutor_em interface

1. 修复 stock_ipo_tutor_em 接口
2. 修复 stock_ipo_review_em 接口
3. 修复 stock_register_all_em 接口

(v1-18-2)=
### 1.18.2 fix: fix stock_ipo_declare_em interface

1. 修复 stock_ipo_declare_em 接口

(v1-18-1)=
### 1.18.1 fix: fix stock_us_valuation_baidu interface

1. 修复 stock_us_valuation_baidu 接口

## 1.17.x

(v1-17-99)=
### 1.17.99 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口

(v1-17-98)=
### 1.17.98 fix: fix stock_jgdy_tj_em interface

1. 修复 stock_jgdy_tj_em 接口
2. 修复 fund_fee_em 接口

(v1-17-97)=
### 1.17.97 fix: fix stock_financial_debt_new_ths interface

1. 修复 stock_financial_abstract_new_ths 接口
2. 修复 stock_financial_debt_new_ths 接口
3. 修复 stock_financial_benefit_new_ths 接口
4. 修复 stock_financial_cash_new_ths 接口

(v1-17-96)=
### 1.17.96 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口
2. 修复 stock_financial_cash_ths 接口
3. 修复 stock_financial_benefit_ths 接口
4. 修复 stock_financial_debt_ths 接口
5. 修复 stock_financial_abstract_ths 接口

(v1-17-95)=
### 1.17.95 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口
2. 修复 news_trade_notify_suspend_baidu 接口
3. 修复 macro_china_shrzgm 接口
4. 修复 fund_fee_em 接口

(v1-17-94)=
### 1.17.94 fix: fix index_detail_cni interface

1. 修复 index_detail_cni 接口
2. 修复 stock_individual_spot_xq 接口

(v1-17-93)=
### 1.17.93 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口

(v1-17-92)=
### 1.17.92 fix: fix currency_boc_sina interface

1. 修复 currency_boc_sina 接口

(v1-17-91)=
### 1.17.91 fix: fix news_economic_baidu interface

1. 修复 news_economic_baidu 接口

(v1-17-90)=
### 1.17.90 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-17-89)=
### 1.17.89 fix: fix news_trade_notify_dividend_baidu interface

1. 修复 news_trade_notify_dividend_baidu 接口

(v1-17-88)=
### 1.17.88 fix: fix stock_zh_a_minute interface

1. 修复 stock_zh_a_minute 接口
2. 修复 futures_inventory_99 接口

(v1-17-87)=
### 1.17.87 fix: fix stock_dividend_cninfo interface

1. 修复 stock_dividend_cninfo 接口
2. 修复 stock_news_em 接口

(v1-17-86)=
### 1.17.86 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口

(v1-17-85)=
### 1.17.85 fix: fix news_trade_notify_dividend_baidu interface

1. 修复 news_trade_notify_dividend_baidu 接口

(v1-17-84)=
### 1.17.84 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-17-83)=
### 1.17.83 fix: fix stock_cyq_em interface

1. 修复 stock_cyq_em 接口

(v1-17-82)=
### 1.17.82 fix: fix stock_notice_report interface

1. 修复 stock_notice_report 接口

(v1-17-81)=
### 1.17.81 fix: fix get_receipt interface

1. 修复 get_receipt 接口
2. 修复 get_rank_table_czce 接口
3. 修复 futures_warehouse_receipt_czce 接口

(v1-17-80)=
### 1.17.80 fix: fix futures_contract_detail_em interface

1. 新增 futures_contract_detail_em 接口
2. 新增 option_contract_info_ctp 接口

(v1-17-79)=
### 1.17.79 fix: fix futures_contract_info_dce interface

1. 修复 futures_contract_info_dce 接口
2. 修复 stock_a_ttm_lyr 接口

(v1-17-78)=
### 1.17.78 fix: fix update python 3.14 support

1. 支持 Python 3.14 版本

(v1-17-77)=
### 1.17.77 fix: fix get_dce_daily interface

1. 修复 get_dce_daily 接口

(v1-17-76)=
### 1.17.76 fix: fix futures_index_ccidx interface

1. 修复 futures_index_ccidx 接口

(v1-17-75)=
### 1.17.75 fix: fix stock_a_ttm_lyr interface

1. 修复 stock_a_ttm_lyr 接口

(v1-17-74)=
### 1.17.74 fix: fix futures_dce_position_rank interface

1. 修复 futures_dce_position_rank 接口

(v1-17-73)=
### 1.17.73 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-17-72)=
### 1.17.72 fix: fix futures_warehouse_receipt_dce interface

1. 修复 futures_warehouse_receipt_dce 接口
2. 修复 get_dce_daily 接口

(v1-17-71)=
### 1.17.71 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-17-70)=
### 1.17.70 fix: fix macro_stock_finance interface

1. 修复 macro_stock_finance 接口

(v1-17-69)=
### 1.17.69 fix: fix fund_etf_hist_sina interface

1. 修复 fund_etf_hist_sina 接口

(v1-17-68)=
### 1.17.68 fix: fix option_hist_dce interface

1. 修复 option_hist_dce 接口

(v1-17-67)=
### 1.17.67 fix: fix stock_zh_a_hist_tx interface

1. 修复 stock_zh_a_hist_tx 接口

(v1-17-66)=
### 1.17.66 fix: fix futures_delivery_czce interface

1. 修复 futures_delivery_czce 接口

(v1-17-65)=
### 1.17.65 fix: fix futures_dce_warehouse_receipt interface

1. 修复 futures_dce_warehouse_receipt 接口

(v1-17-64)=
### 1.17.64 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-17-63)=
### 1.17.63 fix: fix stock_financial_analysis_indicator_em interface

1. 修复 stock_financial_analysis_indicator_em 接口

(v1-17-62)=
### 1.17.62 fix: fix futures_dce_warehouse_receipt interface

1. 修复 futures_dce_warehouse_receipt 接口

(v1-17-61)=
### 1.17.61 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-17-60)=
### 1.17.60 fix: fix stock_intraday_sina interface

1. 修复 stock_intraday_sina 接口

(v1-17-59)=
### 1.17.59 fix: fix fx_c_swap_cm interface

1. 修复 fx_c_swap_cm 接口

(v1-17-58)=
### 1.17.58 fix: fix fund_etf_fund_daily_em interface

1. 修复 fund_etf_fund_daily_em 接口

(v1-17-57)=
### 1.17.57 fix: fix stock_szse_summary interface

1. 修复 stock_szse_summary 接口

(v1-17-56)=
### 1.17.56 fix: fix stock_balance_sheet_by_report_delisted_em interface

1. 修复 stock_balance_sheet_by_report_delisted_em 接口

(v1-17-55)=
### 1.17.55 fix: fix stock_zh_growth_comparison_em interface

1. 修复 stock_zh_growth_comparison_em 接口

(v1-17-54)=
### 1.17.54 fix: fix fund_announcement_dividend_em interface

1. 修复 fund_announcement_dividend_em 接口
2. 修复 fund_announcement_report_em 接口
3. 修复 stock_buffett_index_lg 接口
4. 修复 futures_inventory_99 接口

(v1-17-53)=
### 1.17.53 fix: fix reits_hist_min_em interface

1. 修复 reits_hist_min_em 接口

(v1-17-52)=
### 1.17.52 fix: fix fund_overview_em interface

1. 修复 fund_overview_em 接口

(v1-17-51)=
### 1.17.51 fix: fix fund_manager_em interface

1. 修复 fund_manager_em 接口

(v1-17-50)=
### 1.17.50 fix: fix option_current_day_szse interface

1. 修复 option_current_day_szse 接口

(v1-17-49)=
### 1.17.49 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口

(v1-17-48)=
### 1.17.48 fix: fix stock_hk_dividend_payout_em interface

1. 修复 stock_hk_dividend_payout_em 接口

(v1-17-47)=
### 1.17.47 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-17-46)=
### 1.17.46 fix: fix stock_financial_us_analysis_indicator_em interface

1. 修复 stock_financial_us_analysis_indicator_em 接口

(v1-17-45)=
### 1.17.45 fix: fix stock_dxsyl_em interface

1. 修复 stock_dxsyl_em 接口

(v1-17-44)=
### 1.17.44 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-17-43)=
### 1.17.43 fix: fix fund_rating_all interface

1. 修复 fund_rating_all 接口

(v1-17-42)=
### 1.17.42 fix: fix reits_realtime_em interface

1. 修复 reits_realtime_em 接口

(v1-17-41)=
### 1.17.41 fix: fix stock_info_global_ths interface

1. 修复 stock_info_global_ths 接口

(v1-17-40)=
### 1.17.40 fix: fix stock_gdfx_free_holding_change_em interface

1. 修复 stock_gdfx_free_holding_change_em 接口

(v1-17-39)=
### 1.17.39 fix: fix bond_zh_cov_value_analysis interface

1. 修复 bond_zh_cov_value_analysis 接口

(v1-17-38)=
### 1.17.38 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口
2. 修复 stock_individual_spot_xq 接口
3. 修复 stock_financial_us_report_em 接口

(v1-17-37)=
### 1.17.37 fix: fix stock_zh_index_daily_em interface

1. 修复 stock_zh_index_daily_em 接口

(v1-17-36)=
### 1.17.36 fix: fix futures_hist_em interface

1. 修复 futures_hist_em 接口
2. 修复 futures_contract_info_dce 接口

(v1-17-35)=
### 1.17.35 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-17-34)=
### 1.17.34 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口
2. 修复 futures_dce_position_rank 接口

(v1-17-33)=
### 1.17.33 fix: fix stock_comment_em interface

1. 修复 stock_comment_em 接口
2. 修复 get_dce_daily 接口

(v1-17-32)=
### 1.17.32 fix: fix macro_china_shrzgm interface

1. 修复 macro_china_shrzgm 接口

(v1-17-31)=
### 1.17.31 fix: fix index_neei_cx interface

1. 修复 index_neei_cx 接口

(v1-17-30)=
### 1.17.30 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-17-29)=
### 1.17.29 fix: fix air_quality_watch_point interface

1. 修复 air_quality_watch_point 接口

(v1-17-28)=
### 1.17.28 fix: fix stock_financial_analysis_indicator_em interface

1. 修复 stock_financial_analysis_indicator_em 接口

(v1-17-27)=
### 1.17.27 fix: fix index_csindex_all interface

1. 修复 index_csindex_all 接口

(v1-17-26)=
### 1.17.26 fix: fix stock_hot_rank_detail_em interface

1. 修复 stock_hot_rank_detail_em 接口

(v1-17-25)=
### 1.17.25 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-17-24)=
### 1.17.24 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-17-23)=
### 1.17.23 fix: fix get_roll_yield interface

1. 修复 get_roll_yield 接口

(v1-17-22)=
### 1.17.22 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-17-21)=
### 1.17.21 fix: fix stock_sector_fund_flow_hist interface

1. 修复 stock_sector_fund_flow_hist 接口

(v1-17-20)=
### 1.17.20 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口

(v1-17-19)=
### 1.17.19 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 接口

(v1-17-18)=
### 1.17.18 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口
2. 修复 get_futures_daily 接口

(v1-17-17)=
### 1.17.17 fix: fix stock_hk_spot interface

1. 修复 stock_hk_spot 接口
2. 修复 stock_hk_spot 接口

(v1-17-16)=
### 1.17.16 fix: fix bond_zh_cov interface

1. 修复 bond_zh_cov 接口

(v1-17-15)=
### 1.17.15 fix: fix stock_comment_em interface

1. 修复 stock_comment_em 接口

(v1-17-14)=
### 1.17.14 fix: fix forex_spot_em interface

1. 修复 forex_spot_em 接口

(v1-17-13)=
### 1.17.13 fix: fix futures_shfe_warehouse_receipt interface

1. 修复 futures_shfe_warehouse_receipt 接口
2. 修复 get_shfe_rank_table 接口
3. 修复 stock_zh_a_gdhs_detail_em 接口

(v1-17-12)=
### 1.17.12 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-17-11)=
### 1.17.11 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-17-10)=
### 1.17.10 fix: fix get_shfe_daily interface

1. 修复 get_shfe_daily 接口

(v1-17-9)=
### 1.17.9 fix: fix stock_zh_ab_comparison_em interface

1. 修复 stock_zh_ab_comparison_em 接口

(v1-17-8)=
### 1.17.8 fix: fix forex_spot_em interface

1. 修复 forex_spot_em 接口

(v1-17-7)=
### 1.17.7 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 接口

(v1-17-6)=
### 1.17.6 fix: fix stock_tfp_em interface

1. 修复 stock_tfp_em 接口

(v1-17-5)=
### 1.17.5 fix: fix stock_us_pink_spot_em interface

1. 修复 stock_us_pink_spot_em 接口

(v1-17-4)=
### 1.17.4 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口

(v1-17-3)=
### 1.17.3 fix: fix stock_hot_search_baidu interface

1. 修复 stock_hot_search_baidu 接口

(v1-17-2)=
### 1.17.2 fix: fix stock_ggcg_em interface

1. 修复 stock_ggcg_em 接口
2. 修复 futures_inventory_99 接口
3. 修复 futures_contract_info_shfe 接口

(v1-17-1)=
### 1.17.1 fix: fix stock_gdfx_holding_detail_em interface

1. 修复 stock_gdfx_holding_detail_em 接口
2. 修复 stock_individual_spot_xq 接口
3. 修复 bond_zh_cov_value_analysis 接口

## 1.16.x

(v1-16-99)=
### 1.16.99 fix: fix stock_info_sz_delist interface

1. 修复 stock_info_sz_delist 接口

(v1-16-98)=
### 1.16.98 fix: fix fund_open_fund_info_em interface

1. 修复 fund_open_fund_info_em 接口

(v1-16-97)=
### 1.16.97 fix: fix fund_open_fund_info_em interface

1. 修复 fund_open_fund_info_em 接口

(v1-16-96)=
### 1.16.96 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口
2. 修复 stock_cyq_em 接口

(v1-16-95)=
### 1.16.95 fix: fix option_shfe_daily interface

1. 修复 option_shfe_daily 接口

(v1-16-94)=
### 1.16.94 fix: fix futures_fees_info interface

1. 修复 futures_fees_info 接口

(v1-16-93)=
### 1.16.93 fix: fix stock_hsgt_individual_em interface

1. 修复 stock_hsgt_individual_em 接口

(v1-16-92)=
### 1.16.92 fix: fix bond_cb_jsl interface

1. 修复 bond_cb_jsl 接口
2. 修复 stock_individual_basic_info_xq 接口

(v1-16-91)=
### 1.16.91 fix: fix stock_sse_deal_daily interface

1. 修复 stock_sse_deal_daily 接口
2. 修复 stock_industry_change_cninfo 接口

(v1-16-90)=
### 1.16.90 fix: fix stock_hk_company_profile_em interface

1. 修复 stock_hk_company_profile_em 接口

(v1-16-89)=
### 1.16.89 fix: fix stock_balance_sheet_by_yearly_em interface

1. 修复 stock_balance_sheet_by_yearly_em 接口

(v1-16-88)=
### 1.16.88 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-16-87)=
### 1.16.87 fix: fix stock_zygc_em interface

1. 修复 stock_zygc_em 接口

(v1-16-86)=
### 1.16.86 fix: fix index_yw interface

1. 修复 index_yw 接口
2. 修复 stock_sse_deal_daily 接口
3. 修复 stock_dividend_cninfo 接口

(v1-16-85)=
### 1.16.85 fix: fix stock_dividend_cninfo interface

1. 修复 stock_dividend_cninfo 接口

(v1-16-84)=
### 1.16.84 fix: fix stock_fhps_detail_ths interface

1. 修复 stock_fhps_detail_ths 接口

(v1-16-83)=
### 1.16.83 fix: fix stock_individual_info_em interface

1. 修复 stock_individual_info_em 接口

(v1-16-82)=
### 1.16.82 fix: fix index_global_spot_em interface

1. 修复 index_global_spot_em 接口

(v1-16-81)=
### 1.16.81 fix: fix option_shfe_daily interface

1. 修复 option_shfe_daily 接口

(v1-16-80)=
### 1.16.80 fix: fix stock_zh_a_disclosure_report_cninfo interface

1. 修复 stock_zh_a_disclosure_report_cninfo 接口

(v1-16-79)=
### 1.16.79 fix: fix stock_individual_basic_info_xq interface

1. 修复 stock_individual_basic_info_xq 接口

(v1-16-78)=
### 1.16.78 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口

(v1-16-77)=
### 1.16.77 add: add stock_lhb_yyb_detail_em interface

1. 新增 stock_lhb_yyb_detail_em 接口

(v1-16-76)=
### 1.16.76 fix: fix spot_quotations_sge interface

1. 修复 spot_quotations_sge 接口

(v1-16-75)=
### 1.16.75 fix: fix get_qhkc_index interface

1. 修复 get_qhkc_index 接口

(v1-16-74)=
### 1.16.74 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-16-73)=
### 1.16.73 fix: fix stock_board_industry_hist_em interface

1. 修复 stock_board_industry_hist_em 接口

(v1-16-72)=
### 1.16.72 add: add bond_sh_buy_back_em interface

1. 新增 bond_sh_buy_back_em 接口
2. 新增 bond_sz_buy_back_em 接口
3. 新增 bond_buy_back_hist_em 接口

(v1-16-71)=
### 1.16.71 add: add stock_zh_a_gbjg_em interface

1. 修复 stock_zh_a_gbjg_em 接口

(v1-16-70)=
### 1.16.70 fix: fix stock_zh_ah_spot_em interface

1. 修复 stock_zh_ah_spot_em 接口
2. 修复 stock_hsgt_sh_hk_spot_em 接口

(v1-16-69)=
### 1.16.69 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-16-68)=
### 1.16.68 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口
2. 修复 index_zh_a_hist_min_em 接口

(v1-16-67)=
### 1.16.67 fix: fix stock_individual_basic_info_xq interface

1. 修复 stock_individual_basic_info_xq 接口

(v1-16-66)=
### 1.16.66 fix: fix macro_cons_silver interface

1. 修复 macro_cons_silver 接口

(v1-16-65)=
### 1.16.65 fix: fix stock_dzjy_yybph interface

1. 修复 stock_dzjy_yybph 接口

(v1-16-64)=
### 1.16.64 add: add reits_hist_em interface

1. 新增 reits_hist_em 接口

(v1-16-63)=
### 1.16.63 fix: fix stock_board_concept_name_ths interface

1. 修复 stock_board_concept_name_ths 接口
2. 修复 stock_financial_us_report_em 接口
3. 修复 stock_financial_us_analysis_indicator_em 接口

(v1-16-62)=
### 1.16.62 fix: fix stock_gdfx_free_holding_change_em interface

1. 修复 stock_gdfx_free_holding_change_em 接口

(v1-16-61)=
### 1.16.61 fix: fix stock_board_concept_index_ths interface

1. 修复 stock_board_concept_index_ths 接口

(v1-16-60)=
### 1.16.60 fix: fix stock_individual_fund_flow_rank interface

1. 修复 stock_individual_fund_flow_rank 异步接口
2. 修复 stock_board_concept_name_em 异步接口

(v1-16-59)=
### 1.16.59 fix: fix option_czce_hist interface

1. 修复 option_czce_hist 接口

(v1-16-58)=
### 1.16.58 fix: fix stock_zh_a_spot interface

1. 修复 stock_zh_a_spot 接口

(v1-16-57)=
### 1.16.57 fix: fix stock_market_pe_lg interface

1. 修复 stock_market_pe_lg 接口

(v1-16-56)=
### 1.16.56 fix: fix stock_zh_a_daily interface

1. 修复 stock_zh_a_daily 接口

(v1-16-55)=
### 1.16.55 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口

(v1-16-54)=
### 1.16.54 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口

(v1-16-53)=
### 1.16.53 fix: fix stock_yjbb_em interface

1. 修复 stock_yjbb_em 接口
2. 修复 stock_bj_a_spot_em 接口

(v1-16-52)=
### 1.16.52 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口

(v1-16-51)=
### 1.16.51 fix: fix stock_individual_basic_info_xq interface

1. 修复 stock_individual_basic_info_xq 接口
2. 修复 stock_individual_basic_info_us_xq 接口
3. 修复 stock_individual_basic_info_hk_xq 接口
4. 修复 stock_ebs_lg 接口
5. 修复 stock_zh_a_st_em 接口
6. 修复 stock_zh_a_new_em 接口
7. 修复 stock_zh_a_stop_em 接口
8. 修复 stock_zh_a_new 接口

(v1-16-50)=
### 1.16.50 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口
2. 修复 stock_individual_spot_xq 接口
3. 修复 stock_fhps_em 接口

(v1-16-49)=
### 1.16.49 fix: fix index_zh_a_hist_min_em interface

1. 修复 index_zh_a_hist_min_em 接口

(v1-16-48)=
### 1.16.48 fix: fix stock_individual_basic_info_xq interface

1. 修复 stock_individual_basic_info_xq 接口

(v1-16-47)=
### 1.16.47 fix: fix stock_hsgt_stock_statistics_em interface

1. 修复 stock_hsgt_stock_statistics_em 接口
2. 新增 stock_individual_basic_info_us_xq 接口
3. 新增 stock_individual_basic_info_hk_xq 接口
4. 新增 stock_zh_a_spot_em 异步接口

(v1-16-46)=
### 1.16.46 fix: fix stock_hk_index_spot_em interface

1. 修复 stock_hk_index_spot_em 接口

(v1-16-45)=
### 1.16.45 fix: fix option_risk_analysis_em interface

1. 修复 option_risk_analysis_em 接口

(v1-16-44)=
### 1.16.44 fix: fix stock_board_concept_hist_em interface

1. 修复 stock_board_concept_hist_em 接口

(v1-16-43)=
### 1.16.43 fix: fix option_value_analysis_em interface

1. 修复 option_value_analysis_em 接口
2. 修复 option_premium_analysis_em 接口
3. 修复 index_zh_a_hist 接口
4. 修复 fund_lof_hist_em 接口
5. 修复 fund_lof_spot_em 接口

(v1-16-42)=
### 1.16.42 fix: fix stock_concept_fund_flow_hist interface

1. 修复 stock_concept_fund_flow_hist 接口
2. 修复 stock_board_industry_cons_em 接口

(v1-16-41)=
### 1.16.41 fix: fix stock_individual_fund_flow_rank interface

1. 修复 stock_individual_fund_flow_rank 接口

(v1-16-40)=
### 1.16.40 add: add stock_individual_basic_info_xq interface

1. 新增 stock_individual_basic_info_xq 接口
2. 修复 stock_individual_basic_info_xq 接口
3. 修复 stock_board_industry_hist_em 接口

(v1-16-39)=
### 1.16.39 fix: fix option_current_em interface

1. 修复 option_current_em 接口
2. 修复 stock_hk_ggt_components_em 接口

(v1-16-38)=
### 1.16.38 fix: fix fund_etf_hist_em interface

1. 修复 fund_etf_hist_em 接口
2. 修复 bond_cov_comparison 接口

(v1-16-37)=
### 1.16.37 fix: fix stock_board_concept_hist_em interface

1. 修复 stock_board_concept_hist_em 接口
2. 修复 stock_zh_index_spot_em 接口
3. 修复 stock_zh_a_spot_em 接口

(v1-16-36)=
### 1.16.36 fix: fix stock_intraday_em interface

1. 修复 stock_intraday_em 接口

(v1-16-35)=
### 1.16.35 fix: fix futures_global_spot_em interface

1. 修复 futures_global_spot_em 接口
2. 修复 stock_hsgt_sh_hk_spot_em 接口

(v1-16-34)=
### 1.16.34 fix: fix stock_individual_fund_flow_rank interface

1. 修复 stock_individual_fund_flow_rank 接口

(v1-16-33)=
### 1.16.33 fix: fix fund_open_fund_daily_em interface

1. 修复 fund_open_fund_daily_em 接口
2. 修复 stock_zh_a_spot_em 接口
3. 修复 stock_zh_a_hist 接口
4. 修复 stock_zh_a_hist_min_em 接口
5. 修复 stock_zh_a_hist_pre_min_em 接口
6. 修复 stock_bid_ask_em 接口
7. 修复 stock_individual_info_em 接口

(v1-16-32)=
### 1.16.32 fix: fix news_economic_baidu interface

1. 修复 news_economic_baidu 接口
2. 修复 news_trade_notify_suspend_baidu 接口
3. 修复 news_trade_notify_dividend_baidu 接口
4. 修复 news_report_time_baidu 接口

(v1-16-31)=
### 1.16.31 add: add index_global_hist_em interface

1. 新增 index_global_hist_em 接口
2. 新增 index_global_spot_em 接口
3. 新增 index_global_name_table 接口
4. 新增 index_global_hist_sina 接口

(v1-16-30)=
### 1.16.30 add: add forex_hist_em interface

1. 新增 forex_hist_em 接口
2. 新增 forex_hist_em 接口

(v1-16-29)=
### 1.16.29 fix: fix futures_global_hist_em interface

1. 修复 futures_global_hist_em 接口
2. 修改 futures_global_spot_em 接口

(v1-16-28)=
### 1.16.28 fix: fix futures_global_hist_em interface

1. 修复 futures_global_hist_em 接口

(v1-16-27)=
### 1.16.27 fix: fix futures_global_em interface

1. 修复 futures_global_em 接口
2. 修复 futures_foreign_commodity_realtime 接口
3. 修复 futures_foreign_hist 接口
4. 修复 futures_inventory_99 接口
5. 修复 futures_inventory_em 接口
6. 修复 futures_hold_pos_sina 接口

(v1-16-26)=
### 1.16.26 add: add stock_hsgt_sh_hk_spot_em interface

1. 新增 stock_hsgt_sh_hk_spot_em 接口
2. 新增 stock_zh_ah_spot_em 接口

(v1-16-25)=
### 1.16.25 fix: fix stock_financial_abstract_ths interface

1. 修复 stock_financial_abstract_ths 接口

(v1-16-24)=
### 1.16.24 fix: fix stock_financial_hk_report_em interface

1. 修复 stock_financial_hk_report_em 接口
2. 新增 stock_financial_us_report_em 接口
3. 新增 stock_financial_us_analysis_indicator_em 接口

(v1-16-23)=
### 1.16.23 fix: fix stock_board_industry_cons_em interface

1. 修复 stock_board_industry_cons_em 接口
2. 修复 stock_board_concept_cons_em 接口

(v1-16-22)=
### 1.16.22 fix: fix fund_money_fund_info_em interface

1. 修复 fund_money_fund_info_em 接口
2. 修复 fund_graded_fund_info_em 接口

(v1-16-21)=
### 1.16.21 fix: fix stock_hk_index_daily_em interface

1. 修复 stock_hk_index_daily_em 接口
2. 修复 stock_individual_spot_xq 接口

(v1-16-20)=
### 1.16.20 fix: fix stock_lhb_detail_em interface

1. 修复 stock_lhb_detail_em 接口
2. 修复 stock_sse_deal_daily 接口

(v1-16-19)=
### 1.16.19 fix: fix stock_profit_forecast_ths interface

1. 修复 stock_profit_forecast_ths 接口

(v1-16-18)=
### 1.16.18 fix: fix stock_board_concept_spot_em interface

1. 修复 stock_board_concept_spot_em 接口
2. 修复 stock_board_industry_spot_em 接口

(v1-16-17)=
### 1.16.17 fix: fix stock_research_report_em interface

1. 修复 stock_research_report_em 接口
2. 修复 stock_board_industry_name_em 接口
3. 新增 stock_board_concept_index_ths 接口

(v1-16-16)=
### 1.16.16 fix: fix stock_board_concept_spot_em interface

1. 修复 stock_board_concept_spot_em 接口
2. 修复 futures_inventory_em 接口

(v1-16-15)=
### 1.16.15 fix: fix stock_board_concept_name_em interface

1. 修复 stock_board_concept_name_em 接口

(v1-16-14)=
### 1.16.14 fix: fix stock_info_global_cls interface

1. 修复 stock_info_global_cls 接口

(v1-16-13)=
### 1.16.13 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-16-12)=
### 1.16.12 fix: fix bond_zh_hs_cov_daily interface

1. 修复 bond_zh_hs_cov_daily 接口
2. 修复 reits_realtime_em 接口
3. 修复 stock_staq_net_stop 接口

(v1-16-11)=
### 1.16.11 fix: fix stock_intraday_em interface

1. 修复 stock_intraday_em 接口
2. 修复 stock_hk_famous_spot_em 接口
3. 修复 stock_new_a_spot_em 接口
4. 修复 stock_us_famous_spot_em 接口
5. 修复 index_zh_a_hist_min_em 接口

(v1-16-10)=
### 1.16.10 fix: fix option_risk_analysis_em interface

1. 修复 option_risk_analysis_em 接口
2. 修复 option_value_analysis_em 接口
3. 修复 option_premium_analysis_em 接口

(v1-16-9)=
### 1.16.9 fix: fix stock_sse_deal_daily interface

1. 修复 stock_sse_deal_daily 接口

(v1-16-8)=
### 1.16.8 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口

(v1-16-7)=
### 1.16.7 fix: fix fund_lof_hist_em interface

1. 修复 fund_lof_hist_em 接口
2. 修复 fund_etf_spot_em 接口
3. 修复 stock_us_pink_spot_em 接口
4. 修复 futures_hist_em 接口

(v1-16-6)=
### 1.16.6 fix: fix stock_sgt_reference_exchange_rate_sse interface

1. 修复 stock_sgt_reference_exchange_rate_sse 接口

(v1-16-5)=
### 1.16.5 fix: fix stock_sector_fund_flow_rank interface

1. 修复 stock_sector_fund_flow_rank 接口

(v1-16-4)=
### 1.16.4 fix: fix stock_hk_ggt_components_em interface

1. 修复 stock_hk_ggt_components_em 接口
2. 修复 option_current_em 接口
3. 修复 stock_board_concept_name_em 接口
4. 修复 stock_hk_spot 接口
5. 修复 stock_hk_index_daily_em 接口

(v1-16-3)=
### 1.16.3 fix: fix stock_zh_index_spot_em interface

1. 修复 stock_zh_index_spot_em 接口

(v1-16-2)=
### 1.16.2 fix: fix stock_board_industry_hist_em interface

1. 修复 stock_board_industry_hist_em 接口

(v1-16-1)=
### 1.16.1 fix: fix stock_main_fund_flow interface

1. 修复 stock_main_fund_flow 接口
2. 修复 stock_individual_spot_xq 接口

## 1.15.x

(v1-15-99)=
### 1.15.99 fix: fix stock_esg_zd_sina interface

1. 修复 stock_esg_zd_sina 接口

(v1-15-98)=
### 1.15.98 fix: fix stock_board_concept_name_em interface

1. 修复 stock_board_concept_name_em 接口
2. 修复 stock_concept_fund_flow_hist 接口
3. 修复 stock_bj_a_spot_em 接口

(v1-15-97)=
### 1.15.97 fix: fix stock_intraday_em interface

1. 修复 stock_intraday_em 接口
2. 修复 stock_sh_a_spot_em 接口
3. 修复 stock_sz_a_spot_em 接口
4. 修复 index_code_id_map_em 接口

(v1-15-96)=
### 1.15.96 fix: fix bond_cov_comparison interface

1. 修复 bond_cov_comparison 接口
2. 修复 stock_bid_ask_em 接口
3. 修复 stock_hk_spot_em 接口

(v1-15-95)=
### 1.15.95 fix: fix stock_us_spot_em interface

1. 修复 stock_us_spot_em 接口

(v1-15-94)=
### 1.15.94 fix: fix stock_zh_index_spot_em interface

1. 修复 stock_zh_index_spot_em 接口
2. 修复 index_zh_a_hist_min_em 接口

(v1-15-93)=
### 1.15.93 fix: fix fund_etf_spot_em interface

1. 修复 fund_etf_spot_em 接口

(v1-15-92)=
### 1.15.92 fix: fix stock_main_fund_flow interface

1. 修复 stock_main_fund_flow 接口
2. 修复 stock_individual_fund_flow_rank 接口

(v1-15-91)=
### 1.15.91 fix: fix stock_board_concept_cons_em interface

1. 修复 stock_board_concept_cons_em 接口
2. 修复 futures_inventory_99 接口

(v1-15-90)=
### 1.15.90 fix: fix stock_financial_analysis_indicator interface

1. 修复 stock_financial_analysis_indicator 接口

(v1-15-89)=
### 1.15.89 fix: fix stock_individual_info_em interface

1. 修复 stock_individual_info_em 接口
2. 修复 _fund_etf_code_id_map_em 接口

(v1-15-88)=
### 1.15.88 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口
2. 修复 code_id_map_em 接口

(v1-15-87)=
### 1.15.87 fix: fix futures_index_ccidx interface

1. 修复 futures_index_ccidx 接口

(v1-15-86)=
### 1.15.86 fix: fix stock_zdhtmx_em interface

1. 修复 stock_zdhtmx_em 接口

(v1-15-85)=
### 1.15.85 fix: fix stock_gddh_em interface

1. 修复 stock_gddh_em 接口
2. 修复 option_dce_daily 接口

(v1-15-84)=
### 1.15.84 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-15-83)=
### 1.15.83 fix: fix stock_szse_sector_summary interface

1. 修复 stock_szse_sector_summary 接口

(v1-15-82)=
### 1.15.82 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口
2. 修复 stock_szse_area_summary 接口

(v1-15-81)=
### 1.15.81 fix: fix bank_fjcf_table_detail interface

1. 修复 bank_fjcf_table_detail 接口

(v1-15-80)=
### 1.15.80 fix: fix option_gfex_vol_daily interface

1. 修复 option_gfex_vol_daily 接口
2. 修复 option_czce_daily 接口

(v1-15-79)=
### 1.15.79 fix: fix stock_new_a_spot_em interface

1. 修复 stock_new_a_spot_em 接口

(v1-15-78)=
### 1.15.78 fix: fix stock_yzxdr_em interface

1. 修复 stock_yzxdr_em 接口

(v1-15-77)=
### 1.15.77 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口

(v1-15-76)=
### 1.15.76 fix: fix futures_zh_minute_sina interface

1. 修复 futures_zh_minute_sina 接口

(v1-15-75)=
### 1.15.75 feat: add futures_hist_em interface

1. 新增 futures_hist_em 接口

(v1-15-74)=
### 1.15.74 fix: fix macro_australia_retail_rate_monthly interface

1. 修复 macro_australia_retail_rate_monthly 接口
2. 修复 index_option_50etf_qvix 接口

(v1-15-73)=
### 1.15.73 fix: fix stock_dzjy_hygtj interface

1. 修复 stock_dzjy_hygtj 接口

(v1-15-72)=
### 1.15.72 fix: fix stock_us_spot interface

1. 修复 stock_us_spot 接口

(v1-15-71)=
### 1.15.71 fix: fix stock_dzjy_sctj interface

1. 修复 stock_dzjy_sctj 接口

(v1-15-70)=
### 1.15.70 fix: fix stock_research_report_em interface

1. 修复 stock_research_report_em 接口

(v1-15-69)=
### 1.15.69 fix: fix index_zh_a_hist_min_em interface

1. 修复 index_zh_a_hist_min_em 接口
2. 修复 futures_gfex_position_rank 接口

(v1-15-68)=
### 1.15.68 fix: fix stock_research_report_em interface

1. 修复 stock_research_report_em 接口

(v1-15-67)=
### 1.15.67 fix: fix stock_hold_change_cninfo interface

1. 修复 stock_hold_change_cninfo 接口

(v1-15-66)=
### 1.15.66 fix: fix fund_etf_dividend_sina interface

1. 修复 fund_etf_dividend_sina 接口

(v1-15-65)=
### 1.15.65 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口
2. 新增 fund_fee_em 接口

(v1-15-64)=
### 1.15.64 fix: fix stock_zh_index_value_csindex interface

1. 修复 stock_zh_index_value_csindex 接口
2. 修复 index_stock_cons_csindex 接口
3. 修复 index_stock_cons_weight_csindex 接口

(v1-15-63)=
### 1.15.63 fix: fix stock_financial_abstract interface

1. 修复 stock_financial_abstract 接口
2. 修复 stock_financial_report_sina 接口

(v1-15-62)=
### 1.15.62 fix: fix stock_zt_pool_sub_new_em interface

1. 修复 stock_zt_pool_sub_new_em 接口

(v1-15-61)=
### 1.15.61 fix: fix stock_zt_pool_strong_em interface

1. 修复 stock_zt_pool_strong_em 接口
2. 新增 index_option_1000index_min_qvix 接口
3. 新增 index_option_1000index_qvix 接口
4. 新增 index_option_100etf_min_qvix 接口
5. 新增 index_option_100etf_qvix 接口
6. 新增 index_option_300index_min_qvix 接口
7. 新增 index_option_300index_qvix 接口
8. 新增 index_option_500etf_min_qvix 接口
9. 新增 index_option_500etf_qvix 接口
10. 新增 index_option_50index_min_qvix 接口
11. 新增 index_option_50index_qvix 接口
12. 新增 index_option_cyb_min_qvix 接口
13. 新增 index_option_cyb_qvix 接口
14. 新增 index_option_kcb_min_qvix 接口
15. 新增 index_option_kcb_qvix 接口

(v1-15-60)=
### 1.15.60 fix: fix stock_hot_keyword_em interface

1. 修复 stock_hot_keyword_em 接口

(v1-15-59)=
### 1.15.59 fix: fix stock_sy_hy_em interface

1. 修复 stock_sy_hy_em 接口

(v1-15-58)=
### 1.15.58 fix: fix futures_hold_pos_sina interface

1. 修复 futures_hold_pos_sina 接口

(v1-15-57)=
### 1.15.57 fix: fix add 2025 trade date

1. 新增 2025 年交易日历

(v1-15-56)=
### 1.15.56 fix: fix spot_goods interface

1. 修复 spot_goods 接口
2. 修复 futures_news_shmet 接口

(v1-15-55)=
### 1.15.55 fix: fix fund_etf_spot_em interface

1. 修复 fund_etf_spot_em 接口

(v1-15-54)=
### 1.15.54 fix: fix stock_sy_profile_em interface

1. 修复 stock_sy_profile_em 接口

(v1-15-53)=
### 1.15.53 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-15-52)=
### 1.15.52 fix: fix stock_zh_index_hist_csindex interface

1. 修复 stock_zh_index_hist_csindex 接口
2. 移除 funddb 相关接口

(v1-15-51)=
### 1.15.51 fix: fix stock_gpzy_pledge_ratio_em interface

1. 修复 stock_gpzy_pledge_ratio_em 接口

(v1-15-50)=
### 1.15.50 fix: fix stock_gpzy_profile_em interface

1. 修复 stock_gpzy_profile_em 接口
2. 修复 stock_individual_spot_xq 接口

(v1-15-49)=
### 1.15.49 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-15-48)=
### 1.15.48 fix: fix stock_mda_ym interface

1. 修复 stock_mda_ym 接口

(v1-15-47)=
### 1.15.47 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-15-46)=
### 1.15.46 fix: fix fund_etf_fund_info_em interface

1. 修复 fund_etf_fund_info_em 接口

(v1-15-45)=
### 1.15.45 fix: fix stock_jgdy_detail_em interface

1. 修复 stock_jgdy_detail_em 接口
2. 修复 stock_gdfx_free_top_10_em 接口

(v1-15-44)=
### 1.15.44 fix: fix index_detail_hist_adjust_cni interface

1. 修复 index_detail_hist_adjust_cni 接口
2. 移除 英为财情 相关接口

(v1-15-43)=
### 1.15.43 fix: fix macro_china_urban_unemployment interface

1. 修复 macro_china_urban_unemployment 接口

(v1-15-42)=
### 1.15.42 fix: fix get_roll_yield_bar interface

1. 修复 get_roll_yield_bar 接口

(v1-15-41)=
### 1.15.41 fix: fix macro_china_fdi interface

1. 修复 macro_china_fdi 接口

(v1-15-40)=
### 1.15.40 fix: fix macro_china_fdi interface

1. 修复 macro_china_fdi 接口

(v1-15-39)=
### 1.15.39 fix: fix macro_china_new_house_price interface

1. 修复 macro_china_new_house_price 接口

(v1-15-38)=
### 1.15.38 fix: fix futures_contract_info_ine interface

1. 修复 futures_contract_info_ine 接口
2. 修复 get_ine_daily 接口

(v1-15-37)=
### 1.15.37 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-15-36)=
### 1.15.36 fix: fix futures_global_em interface

1. 修复 futures_global_em 接口

(v1-15-35)=
### 1.15.35 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 接口
2. 修复 futures_global_em 接口

(v1-15-34)=
### 1.15.34 fix: fix fund_open_fund_rank_em interface

1. 修复 fund_open_fund_rank_em 接口
2. 移除 crypto_hist 接口

(v1-15-33)=
### 1.15.33 add: add stock_value_em interface

1. 修复 stock_value_em 接口

(v1-15-32)=
### 1.15.32 fix: fix stock_info_global_cls interface

1. 修复 stock_info_global_cls 接口

(v1-15-31)=
### 1.15.31 fix: fix stock_zt_pool_strong_em interface

1. 修复 stock_zt_pool_strong_em 接口
2. 修复 stock_zt_pool_sub_new_em 接口
3. 修复 stock_zt_pool_zbgc_em 接口

(v1-15-30)=
### 1.15.30 fix: fix fund_etf_category_sina interface

1. 修复 fund_etf_category_sina 接口
2. 修复 fund_etf_hist_sina 接口
3. 修复 stock_zh_b_daily 接口

(v1-15-29)=
### 1.15.29 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-15-28)=
### 1.15.28 fix: fix stock_hk_valuation_baidu interface

1. 修复 stock_hk_valuation_baidu 接口
2. 修复 sw_index_second_info 接口

(v1-15-27)=
### 1.15.27 fix: fix stock_zh_index_spot_em interface

1. 修复 stock_zh_index_spot_em 接口

(v1-15-26)=
### 1.15.26 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-15-25)=
### 1.15.25 fix: fix stock_news_main_cx interface

1. 修复 stock_news_main_cx 接口

(v1-15-24)=
### 1.15.24 fix: fix get_dce_daily interface

1. 修复 get_dce_daily 接口

(v1-15-23)=
### 1.15.23 fix: fix stock_sector_fund_flow_summary interface

1. 修复 stock_sector_fund_flow_summary 接口

(v1-15-22)=
### 1.15.22 fix: fix air_quality_hebei interface

1. 修复 air_quality_hebei 接口

(v1-15-21)=
### 1.15.21 fix: fix get_futures_daily interface

1. 修复 get_futures_daily 接口

(v1-15-20)=
### 1.15.20 fix: fix rv_from_stock_zh_a_hist_min_em interface

1. 修复 rv_from_stock_zh_a_hist_min_em 接口

(v1-15-19)=
### 1.15.19 fix: fix stock_share_hold_change_szse interface

1. 修复 stock_share_hold_change_szse 接口

(v1-15-18)=
### 1.15.18 fix: fix stock_share_hold_change_sse interface

1. 修复 stock_share_hold_change_sse 接口

(v1-15-17)=
### 1.15.17 fix: fix news_trade_notify_dividend_baidu interface

1. 修复 news_trade_notify_dividend_baidu 接口

(v1-15-16)=
### 1.15.16 fix: fix macro_bank_usa_interest_rate interface

1. 修复 macro_bank_usa_interest_rate 接口

(v1-15-15)=
### 1.15.15 add: add macro_bank_china_interest_rate interface

1. 新增 macro_bank_china_interest_rate 接口

(v1-15-14)=
### 1.15.14 fix: fix macro_bank_usa_interest_rate interface

1. 修复 macro_bank_usa_interest_rate 接口
2. 修复 macro_bank_euro_interest_rate 接口
3. 修复 macro_bank_newzealand_interest_rate 接口
4. 修复 macro_bank_switzerland_interest_rate 接口
5. 修复 macro_bank_english_interest_rate 接口
6. 修复 macro_bank_australia_interest_rate 接口
7. 修复 macro_bank_japan_interest_rate 接口
8. 修复 macro_bank_russia_interest_rate 接口
9. 修复 macro_bank_india_interest_rate 接口
10. 修复 macro_bank_brazil_interest_rate 接口
11. 修复 index_value_hist_funddb 接口

(v1-15-13)=
### 1.15.13 fix: fix stock_inner_trade_xq interface

1. 修复 stock_inner_trade_xq 接口
2. 新增 stock_management_change_ths 接口

(v1-15-12)=
### 1.15.12 fix: fix stock_shareholder_change_ths interface

1. 修复 stock_shareholder_change_ths 接口

(v1-15-11)=
### 1.15.11 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口
2. 新增 stock_shareholder_change_ths 接口

(v1-15-10)=
### 1.15.10 add: add volatility_yz_rv indicator

1. 新增 volatility_yz_rv 指标

(v1-15-9)=
### 1.15.9 fix: fix index_analysis_weekly_sw interface

1. 修复 index_analysis_weekly_sw 接口

(v1-15-8)=
### 1.15.8 fix: fix fund_individual_basic_info_xq interface

1. 修复 fund_individual_basic_info_xq 接口

(v1-15-7)=
### 1.15.7 fix: fix index_hist_sw interface

1. 修复 index_hist_sw 接口

(v1-15-6)=
### 1.15.6 fix: fix qdii_e_index_jsl interface

1. 修复 qdii_e_index_jsl 接口

(v1-15-5)=
### 1.15.5 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-15-4)=
### 1.15.4 fix: fix stock_allotment_cninfo interface

1. 修复 stock_allotment_cninfo 接口

(v1-15-3)=
### 1.15.3 fix: fix stock_share_change_cninfo interface

1. 修复 stock_share_change_cninfo 接口

(v1-15-2)=
### 1.15.2 fix: fix stock_index_pe_lg interface

1. 修复 stock_index_pe_lg 接口

(v1-15-1)=
### 1.15.1 fix: fix stock_a_all_pb interface

1. 修复 stock_a_all_pb 接口

## 1.14.x

(v1-14-99)=
### 1.14.99 fix: fix stock_a_ttm_lyr interface

1. 修复 stock_a_ttm_lyr 接口

(v1-14-98)=
### 1.14.98 fix: fix futures_hold_pos_sina interface

1. 修复 futures_hold_pos_sina 接口

(v1-14-97)=
### 1.14.97 fix: fix stock_profile_cninfo interface

1. 修复 stock_profile_cninfo 接口
2. 移除南华指数相关接口

(v1-14-96)=
### 1.14.96 fix: fix stock_zt_pool_sub_new_em interface

1. 修复 stock_zt_pool_sub_new_em 接口
2. 修复 stock_individual_spot_xq 接口
3. 新增 stock_xgsr_ths 接口

(v1-14-95)=
### 1.14.95 fix: fix stock_zt_pool_sub_new_em interface

1. 修复 stock_zt_pool_sub_new_em 接口

(v1-14-94)=
### 1.14.94 fix: fix stock_zt_pool_strong_em interface

1. 修复 stock_zt_pool_strong_em 接口

(v1-14-93)=
### 1.14.93 fix: fix stock_zt_pool_em interface

1. 修复 stock_zt_pool_em 接口

(v1-14-92)=
### 1.14.92 add: add qdii_a_index_jsl interface

1. 新增 qdii_a_index_jsl 接口
2. 新增 qdii_e_index_jsl 接口
3. 新增 qdii_e_comm_jsl 接口
4. 修复 stock_individual_spot_xq 接口
5. 修复 option_czce_daily 接口

(v1-14-91)=
### 1.14.91 fix: fix stock_history_dividend interface

1. 修复 stock_history_dividend 接口

(v1-14-90)=
### 1.14.90 fix: fix stock_board_change_em interface

1. 修复 stock_board_change_em 接口

(v1-14-89)=
### 1.14.89 fix: fix bond_spot_deal interface

1. 修复 bond_spot_deal 接口
2. 修复 fund_open_fund_info_em 接口

(v1-14-88)=
### 1.14.88 fix: fix stock_hot_rank_relate_em interface

1. 修复 stock_hot_rank_relate_em 接口

(v1-14-87)=
### 1.14.87 fix: fix stock_hot_search_baidu interface

1. 修复 stock_hot_search_baidu 接口

(v1-14-86)=
### 1.14.86 fix: fix stock_comment_detail_scrd_focus_em interface

1. 修复 stock_comment_detail_scrd_focus_em 接口

(v1-14-85)=
### 1.14.85 fix: fix stock_profit_forecast_em interface

1. 修复 stock_profit_forecast_em 接口

(v1-14-84)=
### 1.14.84 fix: fix drewry_wci_index interface

1. 修复 drewry_wci_index 接口

(v1-14-83)=
### 1.14.83 fix: fix stock_comment_detail_zhpj_lspf_em interface

1. 修复 stock_comment_detail_zhpj_lspf_em 接口

(v1-14-82)=
### 1.14.82 fix: fix stock_comment_detail_scrd_desire_daily_em interface

1. 修复 stock_comment_detail_scrd_desire_daily_em 接口

(v1-14-81)=
### 1.14.81 fix: fix stock_hsgt_hist_em interface

1. 修复 stock_hsgt_hist_em 接口

(v1-14-80)=
### 1.14.80 fix: fix stock_hot_rank_wc interface

1. 修复 stock_hot_rank_wc 接口

(v1-14-79)=
### 1.14.79 add: add stock_zcfz_bj_em interface

1. 新增 stock_zcfz_bj_em 接口

(v1-14-78)=
### 1.14.78 fix: fix stock_analyst_rank_em interface

1. 修复 stock_analyst_rank_em 接口
2. 修复 stock_individual_spot_xq 接口

(v1-14-77)=
### 1.14.77 fix: fix stock_zh_b_daily interface

1. 修复 stock_zh_b_daily 接口

(v1-14-76)=
### 1.14.76 fix: fix stock_sy_em interface

1. 修复 stock_sy_em 接口

(v1-14-75)=
### 1.14.75 fix: fix stock_sy_hy_em interface

1. 修复 stock_sy_hy_em 接口

(v1-14-74)=
### 1.14.74 fix: fix stock_gpzy_pledge_ratio_em interface

1. 修复 stock_gpzy_pledge_ratio_em 接口

(v1-14-73)=
### 1.14.73 fix: fix stock_gpzy_profile_em interface

1. 修复 stock_gpzy_profile_em 接口

(v1-14-72)=
### 1.14.72 fix: fix fund_etf_hist_min_em interface

1. 修复 fund_etf_hist_min_em 接口
2. 修复 stock_individual_spot_xq 接口

(v1-14-71)=
### 1.14.71 fix: fix stock_mda_ym interface

1. 修复 stock_mda_ym 接口

(v1-14-70)=
### 1.14.70 fix: fix setup.py

1. 修复 setup.py

(v1-14-69)=
### 1.14.69 fix: fix stock_zygc_ym interface

1. 修复 stock_zygc_ym 接口

(v1-14-68)=
### 1.14.68 fix: fix fund_scale_open_sina interface

1. 修复 fund_scale_open_sina 接口
2. 修复 stock_szse_summary 接口

(v1-14-67)=
### 1.14.67 fix: fix futures_foreign_commodity_realtime interface

1. 修复 futures_foreign_commodity_realtime 接口

(v1-14-66)=
### 1.14.66 fix: fix stock_profit_forecast_ths interface

1. 修复 stock_profit_forecast_ths 接口
2. 修复 stock_rank_forecast_cninfo 接口

(v1-14-65)=
### 1.14.65 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-14-64)=
### 1.14.64 fix: fix stock_board_industry_spot_em interface

1. 修复 stock_board_industry_spot_em 接口

(v1-14-63)=
### 1.14.63 add: add spot_quotations_sge interface

1. 新增 spot_quotations_sge 接口

(v1-14-62)=
### 1.14.62 fix: fix stock_zt_pool_em interface

1. 修复 stock_zt_pool_em 接口

(v1-14-61)=
### 1.14.61 fix: fix stock_fund_flow_individual interface

1. 修复 stock_fund_flow_individual 接口

(v1-14-60)=
### 1.14.60 fix: fix bond_zh_cov_info_ths interface

1. 修复 bond_zh_cov_info_ths 接口

(v1-14-59)=
### 1.14.59 fix: fix macro_cnbs interface

1. 修复 macro_cnbs 接口

(v1-14-58)=
### 1.14.58 add: add spot_mixed_feed_soozhu interface

1. 新增 spot_mixed_feed_soozhu 接口

(v1-14-57)=
### 1.14.57 add: add spot_soybean_price_soozhu interface

1. 新增 spot_soybean_price_soozhu 接口

(v1-14-56)=
### 1.14.56 add: add spot_corn_price_soozhu interface

1. 新增 spot_corn_price_soozhu 接口

(v1-14-55)=
### 1.14.55 add: add spot_hog_crossbred_soozhu interface

1. 新增 spot_hog_crossbred_soozhu 接口

(v1-14-54)=
### 1.14.54 fix: fix stock_individual_info_em interface

1. 修复 stock_individual_info_em 接口
2. 修复 stock_zt_pool_em 接口

(v1-14-53)=
### 1.14.53 add: add spot_hog_three_way_soozhu interface

1. 新增 spot_hog_three_way_soozhu 接口

(v1-14-52)=
### 1.14.52 fix: fix stock_esg_hz_sina interface

1. 修复 stock_esg_hz_sina 接口

(v1-14-51)=
### 1.14.51 add: add stock_news_main_cx interface

1. 新增 stock_news_main_cx 接口

(v1-14-50)=
### 1.14.50 add: add spot_hog_lean_price_soozhu interface

1. 新增 spot_hog_lean_price_soozhu 接口

(v1-14-49)=
### 1.14.49 fix: fix fortune_rank interface

1. 修复 fortune_rank 接口
2. 修复 car_market_fuel_cpca 接口

(v1-14-48)=
### 1.14.48 add: add spot_hog_year_trend_soozhu interface

1. 新增 spot_hog_year_trend_soozhu 接口

(v1-14-47)=
### 1.14.47 fix: fix spot_hog_soozhu interface

1. 修复 spot_hog_soozhu 接口

(v1-14-46)=
### 1.14.46 add: add spot_hog_soozhu interface

1. 新增 spot_hog_soozhu 接口

(v1-14-45)=
### 1.14.45 fix: fix option_lhb_em interface

1. 修复 option_lhb_em 接口

(v1-14-44)=
### 1.14.44 fix: fix stock_hk_famous_spot_em interface

1. 修复 stock_hk_famous_spot_em 接口

(v1-14-43)=
### 1.14.43 fix: fix stock_share_change_cninfo interface

1. 修复 stock_share_change_cninfo 接口

(v1-14-42)=
### 1.14.42 fix: fix stock_new_gh_cninfo interface

1. 修复 stock_new_gh_cninfo 接口
2. 修复 stock_new_ipo_cninfo 接口

(v1-14-41)=
### 1.14.41 fix: fix fund_report_asset_allocation_cninfo interface

1. 修复 fund_report_asset_allocation_cninfo 接口
2. 修复 stock_cg_equity_mortgage_cninfo 接口
3. 修复 stock_hold_control_cninfo 接口
4. 修复 stock_hold_num_cninfo 接口

(v1-14-40)=
### 1.14.40 fix: fix fund_open_fund_rank_em interface

1. 修复 fund_open_fund_rank_em 接口
2. 新增 stock_us_famous_spot_em 接口

(v1-14-39)=
### 1.14.39 fix: fix stock_zh_b_daily interface

1. 修复 stock_zh_b_daily 接口
2. 修复 stock_zh_b_minute 接口

(v1-14-38)=
### 1.14.38 fix: fix stock_industry_clf_hist_sw interface

1. 修复 stock_industry_clf_hist_sw 接口

(v1-14-37)=
### 1.14.37 fix: fix stock_zh_kcb_report_em interface

1. 修复 stock_zh_kcb_report_em 接口
2. 修复 stock_board_industry_index_ths 接口

(v1-14-36)=
### 1.14.36 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口
2. 修复 stock_board_industry_name_ths 接口

(v1-14-35)=
### 1.14.35 add: add macro_rmb_deposit interface

1. 新增 macro_rmb_deposit 接口

(v1-14-34)=
### 1.14.34 fix: fix macro_rmb_loan interface

1. 新增 macro_rmb_loan 接口

(v1-14-33)=
### 1.14.33 fix: fix stock_concept_cons_futu interface

1. 修复 stock_concept_cons_futu 接口
2. 修复 stock_board_industry_index_ths 接口

(v1-14-32)=
### 1.14.32 add: add stock_concept_cons_futu interface

1. 新增 stock_concept_cons_futu 接口

(v1-14-31)=
### 1.14.31 fix: fix option_shfe_daily interface

1. 修复 option_shfe_daily 接口
2. 修复 stock_esg_msci_sina 接口

(v1-14-30)=
### 1.14.30 fix: fix stock_us_hist_min_em interface

1. 修复 stock_us_hist_min_em 接口

(v1-14-29)=
### 1.14.29 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-14-28)=
### 1.14.28 fix: fix news_trade_notify_dividend_baidu interface

1. 修复 news_trade_notify_dividend_baidu 接口

(v1-14-27)=
### 1.14.27 fix: fix nlp_ownthink interface

1. 修复 nlp_ownthink 接口

(v1-14-26)=
### 1.14.26 fix: fix futures_fees_info interface

1. 修复 futures_fees_info 接口

(v1-14-25)=
### 1.14.25 add: add option_comm_info interface

1. 新增 option_comm_info 接口
2. 新增 option_comm_symbol 接口
3. 修复 futures_fees_info 接口

(v1-14-24)=
### 1.14.24 fix: fix macro_china_bond_public interface

1. 修复 macro_china_bond_public 接口
2. 修复 option_daily_stats_sse 接口

(v1-14-23)=
### 1.14.23 fix: fix macro_china_nbs_nation interface

1. 修复 macro_china_nbs_nation 接口

(v1-14-22)=
### 1.14.22 fix: fix macro_china_nbs_nation interface

1. 修复 macro_china_nbs_nation 接口

(v1-14-21)=
### 1.14.21 fix: fix stock_info_global_cls interface

1. 修复 stock_info_global_cls 接口

(v1-14-20)=
### 1.14.20 fix: fix option_risk_indicator_sse interface

1. 修复 option_risk_indicator_sse 接口
2. 新增 option_daily_stats_sse 接口
3. 新增 option_daily_stats_szse 接口

(v1-14-19)=
### 1.14.19 fix: fix bond_china_close_return interface

1. 修复 bond_china_close_return 接口

(v1-14-18)=
### 1.14.18 fix: fix currency_pair_map interface

1. 修复 currency_pair_map 接口

(v1-14-17)=
### 1.14.17 fix: fix stock_board_industry_summary_ths interface

1. 修复 stock_board_industry_summary_ths 接口
2. 移除 stock_board_concept_name_ths 接口
3. 移除 stock_board_concept_graph_ths 接口
4. 移除 stock_board_concept_name_ths 接口
5. 移除 stock_board_concept_cons_ths 接口
5. 移除 stock_board_concept_info_ths 接口
5. 移除 stock_board_concept_hist_ths 接口
5. 移除 stock_board_cons_ths 接口

(v1-14-16)=
### 1.14.16 fix: fix index_hist_sw interface

1. 修复 index_hist_sw 接口

(v1-14-15)=
### 1.14.15 fix: fix energy_carbon_domestic interface

1. 修复 energy_carbon_domestic 接口

(v1-14-14)=
### 1.14.14 fix: fix option_shfe_daily interface

1. 修复 option_shfe_daily 接口

(v1-14-13)=
### 1.14.13 fix: fix option_minute_em interface

1. 修复 option_minute_em 接口

(v1-14-12)=
### 1.14.12 fix: fix get_tqdm function

1. 修复 get_tqdm 函数
2. 新增 fund_etf_spot_ths 接口

(v1-14-11)=
### 1.14.11 fix: fix bond_treasure_issue_cninfo interface

1. 修复 bond_treasure_issue_cninfo 接口

(v1-14-10)=
### 1.14.10 fix: fix bond_cov_issue_cninfo interface

1. 修复 bond_cov_issue_cninfo 接口

(v1-14-9)=
### 1.14.9 fix: fix bond_zh_hs_spot interface

1. 修复 bond_zh_hs_spot 接口
2. 修复 stock_industry_pe_ratio_cninfo 接口

(v1-14-8)=
### 1.14.8 add: add stock_register_sz interface

1. 新增 stock_register_sz 接口
1. 新增 stock_register_sh 接口

(v1-14-7)=
### 1.14.7 fix: fix index_stock_info interface

1. 修复 index_stock_info 接口
2. 修复 index_stock_cons 接口
3. 新增 stock_register_bj 接口

(v1-14-6)=
### 1.14.6 fix: fix stock_register_kcb interface

1. 修复 stock_register_kcb 接口
2. 修复 stock_register_cyb 接口

(v1-14-5)=
### 1.14.5 fix: fix stock_margin_account_info interface

1. 修复 stock_margin_account_info 接口

(v1-14-4)=
### 1.14.4 add: add stock_margin_account_info interface

1. 新增 stock_margin_account_info 接口
2. 修复 bond_china_close_return 接口

(v1-14-3)=
### 1.14.3 fix: fix stock_industry_clf_hist_sw interface

1. 修复 stock_industry_clf_hist_sw 接口

(v1-14-2)=
### 1.14.2 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口
2. 修复 stock_notice_report 接口

(v1-14-1)=
### 1.14.1 fix: fix energy_carbon_hb interface

1. 修复 energy_carbon_hb 接口

## 1.13.x

(v1-13-99)=
### 1.13.99 fix: fix macro_china_swap_rate interface

1. 修复 macro_china_swap_rate 接口

(v1-13-98)=
### 1.13.98 fix: fix stock_financial_analysis_indicator interface

1. 修复 stock_financial_analysis_indicator 接口

(v1-13-97)=
### 1.13.97 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口

(v1-13-96)=
### 1.13.96 fix: fix stock_dividend_cninfo interface

1. 修复 stock_dividend_cninfo 接口

(v1-13-95)=
### 1.13.95 fix: fix stock_allotment_cninfo interface

1. 修复 stock_allotment_cninfo 接口
2. 修复 stock_profile_cninfo 接口
3. 修复 stock_fhps_detail_em 接口

(v1-13-94)=
### 1.13.94 fix: fix stock_share_change_cninfo interface

1. 修复 stock_share_change_cninfo 接口

(v1-13-93)=
### 1.13.93 add: add index_neei_cx interface

1. 新增 index_qli_cx 接口
2. 新增 index_ai_cx 接口
3. 新增 index_bei_cx 接口
4. 新增 index_neei_cx 接口

(v1-13-92)=
### 1.13.92 fix: fix bond_china_close_return interface

1. 修复 bond_china_close_return 接口

(v1-13-91)=
### 1.13.91 fix: fix stock_buffett_index_lg interface

1. 修复 stock_buffett_index_lg 接口
2. 修复 futures_hold_pos_sina 接口

(v1-13-90)=
### 1.13.90 fix: fix stock_zh_valuation_baidu interface

1. 修复 stock_zh_valuation_baidu 接口

(v1-13-89)=
### 1.13.89 fix: fix stock_zh_index_daily interface

1. 修复 stock_zh_index_daily 接口
2. 修复 stock_zh_a_hist 接口

(v1-13-88)=
### 1.13.88 fix: fix index_price_cflp interface

1. 修复 index_price_cflp 接口
2. 修复 index_volume_cflp 接口

(v1-13-87)=
### 1.13.87 fix: fix index_detail_cni interface

1. 修复 index_detail_cni 接口
2. 修复 stock_info_sz_name_code 接口

(v1-13-86)=
### 1.13.86 fix: fix futures_foreign_commodity_realtime interface

1. 修复 futures_foreign_commodity_realtime 接口
2. 修复 stock_a_high_low_statistics 接口

(v1-13-85)=
### 1.13.85 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口

(v1-13-84)=
### 1.13.84 fix: fix index_hist_sw interface

1. 修复 index_hist_sw 接口

(v1-13-83)=
### 1.13.83 fix: fix stock_balance_sheet_by_report_em interface

1. 修复 stock_balance_sheet_by_report_em 接口
2. 修复 stock_sns_sseinfo 接口

(v1-13-82)=
### 1.13.82 fix: fix futures_dce_position_rank interface

1. 修复 futures_dce_position_rank 接口

(v1-13-81)=
### 1.13.81 fix: fix futures_dce_position_rank interface

1. 修复 futures_dce_position_rank 接口

(v1-13-80)=
### 1.13.80 fix: fix stock_irm_cninfo interface

1. 修复 stock_irm_cninfo 接口

(v1-13-79)=
### 1.13.79 fix: fix stock_industry_category_cninfo interface

1. 修复 stock_industry_category_cninfo 接口
2. 修复 stock_cg_guarantee_cninfo 接口
3. 修复 stock_hold_management_detail_em 接口

(v1-13-78)=
### 1.13.78 fix: fix futures_gfex_position_rank interface

1. 修复 futures_gfex_position_rank 接口

(v1-13-77)=
### 1.13.77 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口
2. 修复 futures_volatility_index_nh 接口
3. 修复 get_shfe_daily 接口

(v1-13-76)=
### 1.13.76 fix: fix macro_china_lpr interface

1. 修复 macro_china_lpr 接口

(v1-13-75)=
### 1.13.75 add: add spot_price_qh interface

1. 新增 spot_price_qh 接口

(v1-13-74)=
### 1.13.74 add: add macro_info_ws interface

1. 新增 macro_info_ws 接口

(v1-13-73)=
### 1.13.73 fix: fix futures_shfe_warehouse_receipt interface

1. 修复 futures_shfe_warehouse_receipt 接口

(v1-13-72)=
### 1.13.72 fix: fix futures_contract_info_shfe interface

1. 修复 futures_contract_info_shfe 接口

(v1-13-71)=
### 1.13.71 fix: fix stock_fhps_detail_ths interface

1. 修复 stock_fhps_detail_ths 接口

(v1-13-70)=
### 1.13.70 fix: fix stock_irm_cninfo interface

1. 修复 stock_irm_cninfo 接口
2. 修复 stock_individual_fund_flow 接口
3. 修复 migration_area_baidu 接口

(v1-13-69)=
### 1.13.69 fix: fix get_shfe_rank_table interface

1. 修复 get_shfe_rank_table 接口

(v1-13-68)=
### 1.13.68 fix: fix rate_interbank interface

1. 修复 rate_interbank 接口
2. 修复 bond_info_detail_cm 接口
3. 修复 bond_china_close_return 接口

(v1-13-67)=
### 1.13.67 fix: fix bond_info_cm interface

1. 修复 bond_info_cm 接口

(v1-13-66)=
### 1.13.66 fix: fix stock_lhb_yytj_sina interface

1. 修复 stock_lhb_yytj_sina 接口

(v1-13-65)=
### 1.13.65 fix: fix stock_financial_report_sina interface

1. 修复 stock_financial_report_sina 接口

(v1-13-64)=
### 1.13.64 fix: fix stock_lh_yyb_most interface

1. 修复 stock_lh_yyb_most 接口

(v1-13-63)=
### 1.13.63 fix: fix index_detail_hist_cni interface

1. 修复 index_detail_hist_cni 接口

(v1-13-62)=
### 1.13.62 fix: fix index_fear_greed_funddb interface

1. 修复 index_fear_greed_funddb 接口

(v1-13-61)=
### 1.13.61 fix: fix stock_lhb_hyyyb_em interface

1. 修复 stock_lhb_hyyyb_em 接口

(v1-13-60)=
### 1.13.60 fix: fix stock_zh_a_disclosure_report_cninfo interface

1. 修复 stock_zh_a_disclosure_report_cninfo 接口
2. 修复 stock_zh_a_disclosure_relation_cninfo 接口

(v1-13-59)=
### 1.13.59 fix: fix stock_lhb_jgstatistic_em interface

1. 修复 stock_lhb_jgstatistic_em 接口

(v1-13-58)=
### 1.13.58 fix: fix stock_lhb_jgmmtj_em interface

1. 修复 stock_lhb_jgmmtj_em 接口

(v1-13-57)=
### 1.13.57 fix: fix stock_a_below_net_asset_statistics interface

1. 修复 stock_a_below_net_asset_statistics 接口

(v1-13-56)=
### 1.13.56 fix: fix currency_boc_safe interface

1. 修复 currency_boc_safe 接口

(v1-13-55)=
### 1.13.55 fix: fix sunrise_monthly interface

1. 修复 sunrise_monthly 接口
2. 修复 amac_person_fund_org_list 接口
3. 移除 pypinyin 依赖

(v1-13-54)=
### 1.13.54 fix: fix stock_tfp_em interface

1. 修复 stock_tfp_em 接口

(v1-13-53)=
### 1.13.53 fix: fix stock_index_pe_lg interface

1. 修复 stock_index_pe_lg 接口

(v1-13-52)=
### 1.13.52 fix: fix stock_market_pb_lg interface

1. 修复 stock_market_pb_lg 接口

(v1-13-51)=
### 1.13.51 fix: fix stock_market_activity_legu interface

1. 修复 stock_market_activity_legu 接口

(v1-13-50)=
### 1.13.50 fix: fix news_cctv interface

1. 修复 news_cctv 接口

(v1-13-49)=
### 1.13.49 fix: fix stock_ipo_summary_cninfo interface

1. 修复 stock_ipo_summary_cninfo 接口

(v1-13-48)=
### 1.13.48 fix: fix stock_hk_indicator_eniu interface

1. 修复 stock_hk_indicator_eniu 接口

(v1-13-47)=
### 1.13.47 fix: fix stock_a_indicator_lg interface

1. 修复 stock_a_indicator_lg 接口

(v1-13-46)=
### 1.13.46 fix: fix futures_stock_shfe_js interface

1. 修复 futures_stock_shfe_js 接口

(v1-13-45)=
### 1.13.45 fix: fix futures_stock_shfe_js interface

1. 修复 futures_stock_shfe_js 接口

(v1-13-44)=
### 1.13.44 fix: fix stock_lhb_stock_statistic_em interface

1. 修复 stock_lhb_stock_statistic_em 接口
2. 修复 spot_hist_sge 接口

(v1-13-43)=
### 1.13.43 fix: fix stock_account_statistics_em interface

1. 修复 stock_account_statistics_em 接口
2. 修复 stock_sy_profile_em 接口

(v1-13-42)=
### 1.13.42 fix: fix index_fear_greed_funddb interface

1. 修复 index_fear_greed_funddb 接口

(v1-13-41)=
### 1.13.41 fix: fix stock_sy_hy_em interface

1. 修复 stock_sy_hy_em 接口

(v1-13-40)=
### 1.13.40 fix: fix index_fear_greed_funddb interface

1. 修复 index_fear_greed_funddb 接口

(v1-13-39)=
### 1.13.39 add: add index_news_sentiment_scope interface

1. 新增 index_news_sentiment_scope 接口
2. 修复 index_yw 接口

(v1-13-38)=
### 1.13.38 fix: fix stock_market_activity_legu interface

1. 修复 stock_market_activity_legu 接口
2. 修复 get_shfe_daily 接口
3. 修复 get_czce_daily 接口

(v1-13-37)=
### 1.13.37 fix: fix stock_hk_index_daily_sina interface

1. 修复 stock_hk_index_daily_sina 接口
2. 新增 stock_info_broker_sina 接口

(v1-13-36)=
### 1.13.36 fix: fix stock_hsgt_hist_em interface

1. 修复 stock_hsgt_hist_em 接口

(v1-13-35)=
### 1.13.35 fix: fix stock_margin_szse interface

1. 修复 stock_margin_szse 接口

(v1-13-34)=
### 1.13.34 fix: fix bank_fjcf_table_detail interface

1. 修复 bank_fjcf_table_detail 接口

(v1-13-33)=
### 1.13.33 fix: fix index_realtime_fund_sw interface

1. 修复 index_realtime_fund_sw 接口
2. 修复 stock_zt_pool_em 接口

(v1-13-32)=
### 1.13.32 fix: fix futures_contract_info_czce interface

1. 修复 futures_contract_info_czce 接口
2. 修复 stock_board_concept_cons_em 接口
3. 修复 futures_comm_info 接口
4. 修复 stock_us_pink_spot_em 接口

(v1-13-31)=
### 1.13.31 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-13-30)=
### 1.13.30 fix: fix futures_contract_info_shfe interface

1. 修复 futures_contract_info_shfe 接口

(v1-13-29)=
### 1.13.29 fix: fix stock_esg_msci_sina interface

1. 修复 stock_esg_msci_sina 接口

(v1-13-28)=
### 1.13.28 fix: fix stock_restricted_release_queue_em interface

1. 修复 stock_restricted_release_queue_em 接口
2. 修复 stock_esg_msci_sina 接口

(v1-13-27)=
### 1.13.27 add: add stock_esg_msci_sina interface

1. 新增 stock_esg_msci_sina 接口
2. 新增 stock_esg_rft_sina 接口
3. 新增 stock_esg_zd_sina 接口

(v1-13-26)=
### 1.13.26 fix: fix option_sse_minute_sina interface

1. 修复 option_sse_minute_sina 接口

(v1-13-25)=
### 1.13.25 fix: fix futures_zh_daily_sina interface

1. 修复 futures_zh_daily_sina 接口

(v1-13-24)=
### 1.13.24 fix: fix futures_spot_sys interface

1. 修复 futures_spot_sys 接口

(v1-13-23)=
### 1.13.23 add: add macro_usa_cme_merchant_goods_holding interface

1. 新增 macro_usa_cme_merchant_goods_holding 接口

(v1-13-22)=
### 1.13.22 fix: fix amac_manager_cancelled_info interface

1. 修复 amac_manager_cancelled_info 接口
2. 修复 macro_china_pmi_yearly 接口
3. 修复 macro_euro_lme_stock 接口
4. 修复 macro_usa_phs 接口
5. 修复 macro_china_construction_index 接口

(v1-13-21)=
### 1.13.21 fix: fix stock_yjkb_em interface

1. 修复 stock_yjkb_em 接口
2. 修复 stock_pg_em 接口
3. 修复 stock_comment_em 接口
4. 修复 macro_usa_api_crude_stock 接口

(v1-13-20)=
### 1.13.20 fix: fix stock_zh_a_disclosure_report_cninfo interface

1. 修复 stock_zh_a_disclosure_report_cninfo 接口

(v1-13-19)=
### 1.13.19 add: add car_market_country_cpca interface

1. 新增 car_market_country_cpca 接口
2. 新增 car_market_segment_cpca 接口

(v1-13-18)=
### 1.13.18 fix: fix macro_china_pmi_yearly interface

1. 修复 crypto_js_spot 接口
2. 修复 macro_cons_gold 接口
3. 修复 macro_china_hk_cpi 接口
4. 修复 macro_china_pmi_yearly 接口
5. 新增 index_realtime_fund_sw 接口
6. 新增 index_hist_fund_sw 接口
7. 修复 macro_euro_lme_stock 接口
8. 修复 macro_usa_cftc_merchant_goods_holding 接口
9. 修复 macro_usa_ism_pmi 接口

(v1-13-17)=
### 1.13.17 fix: fix stock_zcfz_em interface

1. 修复 stock_zcfz_em 接口
2. 新增 fund_individual_detail_hold_xq 接口
3. 修复 futures_dce_warehouse_receipt 接口

(v1-13-16)=
### 1.13.16 add: add car_market_cate_cpca interface

1. 新增 car_market_cate_cpca 接口
2. 修复 car_market_man_rank_cpca 接口

(v1-13-15)=
### 1.13.15 add: add car_market_man_rank_cpca interface

1. 新增 car_market_man_rank_cpca 接口
2. 修复 car_market_total_cpca 接口

(v1-13-14)=
### 1.13.14 fix: fix futures_fees_info interface

1. 修复 futures_fees_info 接口

(v1-13-13)=
### 1.13.13 fix: fix car_market_cpca interface

1. 修复 car_market_cpca 接口

(v1-13-12)=
### 1.13.12 fix: fix stock_zyjs_ths interface

1. 修复 stock_zyjs_ths 接口

(v1-13-11)=
### 1.13.11 fix: fix option_minute_em interface

1. 修复 option_minute_em 接口
2. 修复 stock_hk_index_daily_em 接口

(v1-13-10)=
### 1.13.10 fix: fix news_trade_notify_dividend_baidu interface

1. 修复 news_trade_notify_dividend_baidu 接口
2. 修复 fund_etf_hist_em 接口

(v1-13-9)=
### 1.13.9 chore: remove pyarrow deps

1. 移除 pyarrow 依赖

(v1-13-8)=
### 1.13.8 fix: fix fund_etf_hist_em interface

1. 修复 fund_etf_hist_em 接口

(v1-13-7)=
### 1.13.7 add: add futures_fees_info interface

1. 新增 futures_fees_info 接口

(v1-13-6)=
### 1.13.6 fix: fix stock_board_concept_name_ths interface

1. 修复 stock_board_concept_name_ths 接口
2. 修复 tool_trade_date_hist_sina 接口

(v1-13-5)=
### 1.13.5 fix: fix stock_main_fund_flow interface

1. 修复 stock_main_fund_flow 接口

(v1-13-4)=
### 1.13.4 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口

(v1-13-3)=
### 1.13.3 fix: fix stock_main_fund_flow interface

1. 修复 stock_main_fund_flow 接口

(v1-13-2)=
### 1.13.2 add: add stock_main_fund_flow interface

1. 新增 stock_main_fund_flow 接口
2. 修复 stock_intraday_sina 接口

(v1-13-1)=
### 1.13.1 fix: fix futures_spot_stock interface

1. 修复 futures_spot_stock 接口

## 1.12.x

(v1-12-99)=
### 1.12.99 fix: fix index_hog_spot_price interface

1. 修复 index_hog_spot_price 接口

(v1-12-98)=
### 1.12.98 fix: fix bond_zh_cov interface

1. 修复 bond_zh_cov 接口

(v1-12-97)=
### 1.12.97 fix: fix stock_zh_a_hist_min_em interface

1. 修复 stock_zh_a_hist_min_em 接口
2. 修复 fund_etf_hist_min_em 接口
3. 修复 fund_lof_hist_min_em 接口

(v1-12-96)=
### 1.12.96 fix: fix stock_bid_ask_em interface

1. 修复 stock_bid_ask_em 接口
2. 修复 stock_us_spot_em 接口

(v1-12-95)=
### 1.12.95 add: add futures_hog_core interface

1. 新增 futures_hog_core 接口
2. 新增 futures_hog_cost 接口
3. 新增 futures_hog_supply 接口
4. 移除 futures_hog_info 接口
5. 新增 futures_hog_rank 接口

(v1-12-94)=
### 1.12.94 fix: fix stock_hk_index_daily_em interface

1. 修复 stock_hk_index_daily_em 接口
2. 修复 index_us_stock_sina 接口

(v1-12-93)=
### 1.12.93 fix: fix bond_debt_nafmii interface

1. 修复 bond_debt_nafmii 接口

(v1-12-92)=
### 1.12.92 fix: fix fund_etf_hist_min_em interface

1. 修复 fund_etf_hist_min_em 接口

(v1-12-91)=
### 1.12.91 add: add stock_info_global_em interface

1. 新增 stock_info_global_em 接口
1. 新增 stock_info_cjzc_em 接口
1. 新增 stock_info_global_sina 接口
1. 新增 stock_info_global_futu 接口
1. 新增 stock_info_global_ths 接口
1. 新增 stock_info_global_cls 接口
1. 修复 fund_etf_spot_em 接口

(v1-12-90)=
### 1.12.90 fix: fix fund_etf_spot_em interface

1. 修复 fund_etf_spot_em 接口

(v1-12-89)=
### 1.12.89 fix: fix bond_china_yield interface

1. 修复 bond_china_yield 接口

(v1-12-88)=
### 1.12.88 fix: fix fund_etf_spot_em interface

1. 修复 fund_etf_spot_em 接口

(v1-12-87)=
### 1.12.87 fix: fix fortune_rank interface

1. 修复 fortune_rank 接口

(v1-12-86)=
### 1.12.86 fix: fix fund_etf_spot_em interface

1. 修复 fund_etf_spot_em 接口

(v1-12-85)=
### 1.12.85 fix: fix stock_sector_fund_flow_summary interface

1. 修复 stock_sector_fund_flow_summary 接口
2. 修复 futures_foreign_commodity_realtime 接口

(v1-12-84)=
### 1.12.84 fix: fix stock_market_fund_flow interface

1. 修复 stock_market_fund_flow 接口

(v1-12-83)=
### 1.12.83 fix: fix stock_sector_fund_flow_rank interface

1. 修复 stock_sector_fund_flow_rank 接口
2. 修复 stock_individual_spot_xq 接口

(v1-12-82)=
### 1.12.82 fix: fix stock_tfp_em interface

1. 修复 stock_tfp_em 接口
2. 修复 news_trade_notify_suspend_baidu 接口

(v1-12-81)=
### 1.12.81 fix: fix macro_china_bond_public interface

1. 修复 macro_china_bond_public 接口

(v1-12-80)=
### 1.12.80 fix: fix get_czce_daily interface

1. 修复 get_czce_daily 接口
2. 修复 get_czce_rank_table 接口

(v1-12-79)=
### 1.12.79 fix: fix futures_main_sina interface

1. 修复 futures_main_sina 接口

(v1-12-78)=
### 1.12.78 fix: fix stock_info_sh_delist interface

1. 修复 stock_info_sh_delist 接口
2. 修复 stock_info_sz_name_code 接口
3. 修复 stock_info_sz_change_name 接口
4. 修复 stock_info_sz_delist 接口

(v1-12-77)=
### 1.12.77 fix: fix futures_contract_info_shfe interface

1. 修复 futures_contract_info_shfe 接口
2. 修复 fund_open_fund_rank_em 接口

(v1-12-76)=
### 1.12.76 fix: fix bond_zh_hs_spot interface

1. 修复 bond_zh_hs_spot 接口

(v1-12-75)=
### 1.12.75 add: add futures_contract_info_ine interface

1. 新增 futures_contract_info_ine 接口

(v1-12-74)=
### 1.12.74 add: add futures_contract_info_czce interface

1. 新增 futures_contract_info_shfe 接口
2. 新增 futures_contract_info_dce 接口
3. 新增 futures_contract_info_czce 接口
4. 新增 futures_contract_info_gfex 接口
5. 新增 futures_contract_info_cffex 接口

(v1-12-73)=
### 1.12.73 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口
2. 新增 futures_contract_info_dce 接口

(v1-12-72)=
### 1.12.72 fix: fix stock_hot_rank_wc interface

1. 修复 stock_hot_rank_wc 接口
2. 新增 futures_contract_info_shfe 接口

(v1-12-71)=
### 1.12.71 fix: fix stock_zh_ah_spot interface

1. 修复 stock_zh_ah_spot 接口

(v1-12-70)=
### 1.12.70 fix: fix stock_lhb_detail_daily_sina interface

1. 修复 stock_lhb_detail_daily_sina 接口
2. 修复 stock_lhb_ggtj_sina 接口
3. 修复 stock_lhb_yytj_sina 接口

(v1-12-69)=
### 1.12.69 fix: fix futures_hold_pos_sina interface

1. 修复 futures_hold_pos_sina 接口
2. 修复 index_hist_sw 接口

(v1-12-68)=
### 1.12.68 fix: fix option_finance_board interface

1. 修复 option_finance_board 接口
2. 修复 futures_spot_sys 接口
3. 新增 futures_stock_shfe_js 接口
4. 修复 futures_hold_pos_sina 接口

(v1-12-67)=
### 1.12.67 fix: fix index_hist_sw interface

1. 修复 index_hist_sw 接口

(v1-12-66)=
### 1.12.66 fix: fix stock_board_industry_hist_em interface

1. 修复 stock_board_industry_hist_em 接口

(v1-12-65)=
### 1.12.65 fix: fix futures_foreign_commodity_realtime interface

1. 修复 futures_foreign_commodity_realtime 接口

(v1-12-64)=
### 1.12.64 fix: fix stock_board_industry_index_ths interface

1. 修复 stock_board_industry_index_ths 接口
2. 修复 akqmt 导入

(v1-12-63)=
### 1.12.63 add: add akqmt interface

1. 新增 akqmt 接口

(v1-12-62)=
### 1.12.62 fix: fix stock_fund_flow_individual interface

1. 修复 stock_fund_flow_individual 接口
2. 修复 stock_institute_hold 接口

(v1-12-61)=
### 1.12.61 fix: fix stock_bid_ask_em interface

1. 修复 stock_bid_ask_em 接口

(v1-12-60)=
### 1.12.60 fix: fix movie_boxoffice_daily interface

1. 修复 movie_boxoffice_daily 接口
2. 修复 movie_boxoffice_weekly 接口
3. 修复 movie_boxoffice_monthly 接口
4. 修复 movie_boxoffice_yearly 接口
5. 修复 movie_boxoffice_yearly_first_week 接口
6. 修复 movie_boxoffice_cinema_daily 接口
7. 修复 movie_boxoffice_cinema_weekly 接口

(v1-12-59)=
### 1.12.59 fix: fix movie_boxoffice_realtime interface

1. 修复 movie_boxoffice_realtime 接口
2. 修复 bank_fjcf_table_detail 接口

(v1-12-58)=
### 1.12.58 fix: fix stock_ipo_summary_cninfo interface

1. 修复 stock_ipo_summary_cninfo 接口

(v1-12-57)=
### 1.12.57 fix: fix bank_fjcf_table_detail interface

1. 修复 bank_fjcf_table_detail 接口

(v1-12-56)=
### 1.12.56 fix: fix stock_a_indicator_lg interface

1. 修复 stock_a_indicator_lg 接口

(v1-12-55)=
### 1.12.55 fix: fix stock_us_hist interface

1. 修复 stock_us_hist 接口
2. 修复 stock_mda_ym 接口

(v1-12-54)=
### 1.12.54 fix: fix stock_gpzy_pledge_ratio_detail_em interface

1. 修复 stock_gpzy_pledge_ratio_detail_em 接口
2. 修复 stock_individual_spot_xq 接口

(v1-12-53)=
### 1.12.53 fix: fix stock_rank_xzjp_ths interface

1. 修复 stock_rank_xzjp_ths 接口

(v1-12-52)=
### 1.12.52 fix: fix stock_rank_cxg_ths interface

1. 修复 stock_rank_cxg_ths 接口

(v1-12-51)=
### 1.12.51 add: add stock_hsgt_fund_min_em interface

1. 新增 stock_hsgt_fund_min_em 接口

(v1-12-50)=
### 1.12.50 fix: fix bond_china_close_return interface

1. 修复 bond_china_close_return 接口
2. 修复 stock_dxsyl_em 接口

(v1-12-49)=
### 1.12.49 fix: fix stock_dxsyl_em interface

1. 修复 stock_dxsyl_em 接口
2. 修复 option_minute_em 接口

(v1-12-48)=
### 1.12.48 fix: fix option_minute_em interface

1. 修复 option_minute_em 接口
2. 修复 option_current_em 接口

(v1-12-47)=
### 1.12.47 fix: fix stock_zh_ah_daily interface

1. 修复 stock_zh_ah_daily 接口
2. 修复 get_receipt 接口

(v1-12-46)=
### 1.12.46 fix: fix futures_contract_detail interface

1. 修复 futures_contract_detail 接口

(v1-12-45)=
### 1.12.45 fix: fix stock_individual_spot_xq interface

1. 修复 stock_individual_spot_xq 接口
2. 新增 data_tips 文档页面

(v1-12-44)=
### 1.12.44 fix: fix stock_zh_ah_daily interface

1. 修复 stock_zh_ah_daily 接口

(v1-12-43)=
### 1.12.43 fix: fix macro_china_market_margin_sh interface

1. 修复 macro_china_market_margin_sh 接口

(v1-12-42)=
### 1.12.42 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口
2. 修复 fund_portfolio_hold_em 接口

(v1-12-41)=
### 1.12.41 fix: fix sw_index_third_cons interface

1. 修复 sw_index_third_cons 接口
2. 修复 sunrise_daily 接口

(v1-12-40)=
### 1.12.40 fix: fix futures_to_spot_dce interface

1. 修复 futures_to_spot_dce 接口

(v1-12-39)=
### 1.12.39 fix: fix futures_gfex_warehouse_receipt interface

1. 修复 futures_gfex_warehouse_receipt 接口
2. 修复 futures_zh_spot 接口

(v1-12-38)=
### 1.12.38 fix: fix futures_to_spot_dce interface

1. 修复 futures_to_spot_dce 接口
2. 修复 futures_to_spot_shfe 接口

(v1-12-37)=
### 1.12.37 fix: fix futures_delivery_shfe interface

1. 修复 futures_delivery_shfe 接口
2. 修复 futures_delivery_match_czce 接口
3. 修复 futures_delivery_dce 接口

(v1-12-36)=
### 1.12.36 fix: fix bond_china_close_return interface

1. 修复 bond_china_close_return 接口
2. 新增 futures_gfex_warehouse_receipt 接口

(v1-12-35)=
### 1.12.35 fix: fix article_epu_index interface

1. 修复 article_epu_index 接口

(v1-12-34)=
### 1.12.34 fix: fix repo_rate_hist interface

1. 修复 repo_rate_hist 接口
2. 修复 repo_rate_query 接口
3. 修复 article_ff_crr 接口

(v1-12-33)=
### 1.12.33 fix: fix futures_global_em interface

1. 修复 futures_global_em 接口

(v1-12-32)=
### 1.12.32 fix: fix energy_oil_hist interface

1. 修复 energy_oil_hist 接口
2. 修复 futures_foreign_hist 接口
3. 修复 stock_hot_follow_xq 接口

(v1-12-31)=
### 1.12.31 add: add futures_global_em interface

1. 新增 futures_global_em 接口
2. 修复 futures_settlement_price_sgx 接口

(v1-12-30)=
### 1.12.30 fix: fix futures_settlement_price_sgx interface

1. 修复 futures_settlement_price_sgx 接口

(v1-12-29)=
### 1.12.29 add: add stock_individual_spot_xq interface

1. 新增 stock_individual_spot_xq 接口

(v1-12-28)=
### 1.12.28 fix: fix futures_foreign_commodity_realtime interface

1. 修复 futures_foreign_commodity_realtime 接口

(v1-12-27)=
### 1.12.27 fix: fix stock_hk_fhpx_detail_ths interface

1. 修复 stock_hk_fhpx_detail_ths 接口
2. 修复 air_quality_hist 接口

(v1-12-26)=
### 1.12.26 fix: fix index_stock_info interface

1. 修复 index_stock_info 接口

(v1-12-25)=
### 1.12.25 fix: fix fund_individual_basic_info_xq interface

1. 修复 fund_individual_basic_info_xq 接口

(v1-12-24)=
### 1.12.24 fix: fix stock_hk_index_spot_em interface

1. 修复 stock_hk_index_spot_em 接口
2. 修复 stock_hk_index_daily_em 接口
3. 修复 index_hist_cni 接口

(v1-12-23)=
### 1.12.23 fix: fix fund_etf_hist_min_em interface

1. 修复 fund_etf_hist_min_em 接口

(v1-12-22)=
### 1.12.22 fix: fix stock_hsgt_board_rank_em interface

1. 修复 stock_hsgt_board_rank_em 接口

(v1-12-21)=
### 1.12.21 fix: fix stock_hsgt_hold_stock_em interface

1. 修复 stock_hsgt_hold_stock_em 接口
2. 修复 stock_cyq_em 接口
3. 修复 stock_industry_pe_ratio_cninfo 接口
4. 移除 stock_average_position_legu 接口
5. 修复 stock_hsgt_institution_statistics_em 接口
6. 移除 index_weibo_sina 接口
7. 移除 index_baidu 接口
8. 移除 index_google 接口
9. 修复 macro_china_bond_public 接口
10. 移除 index_investing_global_from_url 接口

(v1-12-20)=
### 1.12.20 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-12-19)=
### 1.12.19 fix: fix stock_hk_profit_forecast_et interface

1. 修复 stock_hk_profit_forecast_et 接口

(v1-12-18)=
### 1.12.18 fix: fix stock_board_industry_index_ths interface

1. 修复 stock_board_industry_index_ths 接口

(v1-12-17)=
### 1.12.17 fix: fix option_current_em interface

1. 修复 option_current_em 接口

(v1-12-16)=
### 1.12.16 fix: fix stock_hot_follow_xq interface

1. 修复 stock_hot_follow_xq 接口
2. 修复 stock_hot_tweet_xq 接口
3. 修复 stock_hot_deal_xq 接口

(v1-12-15)=
### 1.12.15 fix: fix stock_hk_profit_forecast_et interface

1. 修复 stock_hk_profit_forecast_et 接口

(v1-12-14)=
### 1.12.14 add: add stock_hk_profit_forecast_et interface

1. 新增 stock_hk_profit_forecast_et 接口

(v1-12-13)=
### 1.12.13 fix: fix index_stock_cons_csindex interface

1. 修复 index_stock_cons_csindex 接口

(v1-12-12)=
### 1.12.12 fix: fix stock_zh_index_daily interface

1. 修复 stock_zh_index_daily 接口

(v1-12-11)=
### 1.12.11 add: add stock_zh_index_spot_em interface

1. 新增 stock_zh_index_spot_em 接口
2. 重命名 stock_zh_index_spot 为 stock_zh_index_spot_sina

(v1-12-10)=
### 1.12.10 fix: fix stock_add_stock interface

1. 修复 stock_add_stock 接口

(v1-12-9)=
### 1.12.9 add: add fund_individual_basic_info_xq interface

1. 新增 fund_individual_basic_info_xq 接口
2. 新增 fund_individual_achievement_xq 接口
3. 新增 fund_individual_analysis_xq 接口
4. 新增 fund_individual_profit_probability_xq 接口
5. 新增 fund_individual_detail_info_xq 接口
6. 新增 get_receipt 接口
7. 新增 reits_realtime_em 接口

(v1-12-8)=
### 1.12.8 fix: fix fund_open_fund_info_em interface

1. 修复 fund_open_fund_info_em 接口

(v1-12-7)=
### 1.12.7 fix: fix option_gfex_daily interface

1. 修复 option_gfex_daily 接口
2. 更新 calendar.json 文件

(v1-12-6)=
### 1.12.6 fix: fix fund_open_fund_info_em interface

1. 修复 fund_open_fund_info_em 接口

(v1-12-5)=
### 1.12.5 fix: fix stock_zh_a_gdhs interface

1. 修复 stock_zh_a_gdhs 接口

(v1-12-4)=
### 1.12.4 fix: fix tool_trade_date_hist_sina interface

1. 修复 tool_trade_date_hist_sina 接口

(v1-12-3)=
### 1.12.3 fix: fix stock_gdfx_free_holding_teamwork_em interface

1. 修复 stock_gdfx_free_holding_teamwork_em 接口

(v1-12-2)=
### 1.12.2 fix: fix hurun_rank interface

1. 修复 hurun_rank 接口

(v1-12-1)=
### 1.12.1 fix: fix futures_comm_info interface

1. 修复 futures_comm_info 接口

## 1.11.x

(v1-11-99)=
### 1.11.99 fix: fix stock_zh_index_spot interface

1. 修复 stock_zh_index_spot 接口

(v1-11-98)=
### 1.11.98 fix: fix stock_zh_a_disclosure_report_cninfo interface

1. 修复 stock_zh_a_disclosure_report_cninfo 接口

(v1-11-97)=
### 1.11.97 add: add stock_zh_a_disclosure_report_cninfo interface

1. 新增 stock_zh_a_disclosure_report_cninfo 接口
2. 修复 stock_gdfx_free_holding_analyse_em 接口
3. 修复 stock_gdfx_holding_analyse_em 接口

(v1-11-96)=
### 1.11.96 fix: fix fund_rating_all interface

1. 修复 fund_rating_all 接口

(v1-11-95)=
### 1.11.95 fix: fix fund_etf_hist_min_em interface

1. 修复 fund_etf_hist_min_em 接口

(v1-11-94)=
### 1.11.94 fix: fix index_zh_a_hist_min_em interface

1. 修复 index_zh_a_hist_min_em 接口
2. 修复 index_zh_a_hist 接口

(v1-11-93)=
### 1.11.93 fix: fix stock_zh_a_hist_pre_min_em interface

1. 修复 stock_zh_a_hist_pre_min_em 接口
2. 修复 stock_intraday_sina 接口

(v1-11-92)=
### 1.11.92 fix: fix get_gfex_receipt interface

1. 修复 get_gfex_receipt 接口

(v1-11-91)=
### 1.11.91 fix: remove stock_us_fundamental interface

1. 移除 stock_us_fundamental 接口

(v1-11-90)=
### 1.11.90 fix: fix futures_rule interface

1. 修复 futures_rule 接口
2. 修复 stock_zh_a_spot 接口

(v1-11-89)=
### 1.11.89 fix: fix bond_zh_us_rate interface

1. 修复 bond_zh_us_rate 接口

(v1-11-88)=
### 1.11.88 fix: fix macro_china_swap_rate interface

1. 修复 macro_china_swap_rate 接口

(v1-11-87)=
### 1.11.87 fix: fix futures_board_index_nh interface

1. 修复 futures_board_index_nh 接口

(v1-11-86)=
### 1.11.86 fix: fix stock_telegraph_cls interface

1. 修复 stock_telegraph_cls 接口
2. 修复 stock_xgsglb_em 接口
3. 修复 stock_market_activity_legu 接口

(v1-11-85)=
### 1.11.85 fix: fix stock_market_activity_legu interface

1. 修复 stock_market_activity_legu 接口

(v1-11-84)=
### 1.11.84 fix: fix fund_name_em interface

1. 修复 fund_name_em 接口

(v1-11-83)=
### 1.11.83 fix: fix stock_zt_pool_strong_em interface

1. 修复 stock_zt_pool_em 接口
2. 修复 stock_zt_pool_previous_em 接口
3. 修复 stock_zt_pool_strong_em 接口
4. 修复 stock_zt_pool_sub_new_em 接口
5. 修复 stock_zt_pool_zbgc_em 接口
6. 修复 stock_zt_pool_dtgc_em 接口

(v1-11-82)=
### 1.11.82 fix: fix bond_zh_us_rate interface

1. 修复 bond_zh_us_rate 接口

(v1-11-81)=
### 1.11.81 fix: fix stock_gdfx_free_holding_detail_em interface

1. 修复 stock_gdfx_free_holding_detail_em 接口

(v1-11-80)=
### 1.11.80 fix: fix stock_cash_flow_sheet_by_report_em interface

1. 修复 stock_cash_flow_sheet_by_report_em 接口
2. 修复 get_receipt 接口
3. 修复 stock_zygc_ym 接口
4. 修复 bond_china_close_return 接口

(v1-11-79)=
### 1.11.79 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-11-78)=
### 1.11.78 add: add stock_financial_benefit_ths interface

1. 新增 stock_financial_benefit_ths 接口
2. 新增 stock_financial_cash_ths 接口
3. 新增 stock_financial_debt_ths 接口

(v1-11-77)=
### 1.11.77 fix: fix futures_zh_spot interface

1. 修复 futures_zh_spot 接口

(v1-11-76)=
### 1.11.76 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口
2. 移除 stock_hot_tgb 接口
3. 修复 futures_board_index_nh 接口
4. 修复 stock_hk_hist 接口

(v1-11-75)=
### 1.11.75 fix: fix futures_comex_inventory interface

1. 修复 futures_comex_inventory 接口

(v1-11-74)=
### 1.11.74 fix: fix stock_comment_em interface

1. 修复 stock_comment_em 接口

(v1-11-73)=
### 1.11.73 fix: fix futures_comex_inventory interface

1. 修复 futures_comex_inventory 接口

(v1-11-72)=
### 1.11.72 fix: fix get_rank_sum_daily interface

1. 修复 get_rank_sum_daily 接口

(v1-11-71)=
### 1.11.71 fix: fix stock_balance_sheet_by_report_em interface

1. 修复 stock_balance_sheet_by_report_em 接口

(v1-11-70)=
### 1.11.70 fix: fix futures_gfex_position_rank interface

1. 修复 futures_gfex_position_rank 接口

(v1-11-69)=
### 1.11.69 add: add futures_gfex_position_rank interface

1. 新增 futures_gfex_position_rank 接口

(v1-11-68)=
### 1.11.68 fix: fix fund_aum_em interface

1. 修复 fund_aum_em 接口

(v1-11-67)=
### 1.11.67 fix: fix currency_boc_sina interface

1. 修复 currency_boc_sina 接口

(v1-11-66)=
### 1.11.66 fix: fix fund_scale_structured_sina interface

1. 修复 fund_scale_structured_sina 接口

(v1-11-65)=
### 1.11.65 fix: fix futures_index_ccidx interface

1. 修复 futures_index_ccidx 接口

(v1-11-64)=
### 1.11.64 fix: fix futures_settlement_price_sgx interface

1. 修复 futures_settlement_price_sgx 接口

(v1-11-63)=
### 1.11.63 fix: fix fund_scale_open_sina interface

1. 修复 fund_scale_open_sina 接口

(v1-11-62)=
### 1.11.62 fix: fix stock_zt_pool_dtgc_em interface

1. 修复 stock_zt_pool_dtgc_em 接口

(v1-11-61)=
### 1.11.61 fix: fix fund_manager_em interface

1. 修复 fund_manager_em 接口

(v1-11-60)=
### 1.11.60 fix: fix bond_china_close_return interface

1. 修复 bond_china_close_return 接口

(v1-11-59)=
### 1.11.59 fix: fix fund_portfolio_change_em interface

1. 修复 fund_portfolio_change_em 接口

(v1-11-58)=
### 1.11.58 fix: fix bond_china_close_return interface

1. 修复 bond_china_close_return 接口
2. 修复 stock_zh_a_daily 接口

(v1-11-57)=
### 1.11.57 fix: fix stock_zt_pool_em interface

1. 修复 stock_zt_pool_em 接口

(v1-11-56)=
### 1.11.56 fix: fix stock_balance_sheet_by_report_delisted_em interface

1. 修复 stock_balance_sheet_by_report_delisted_em 接口

(v1-11-55)=
### 1.11.55 fix: fix fund_portfolio_bond_hold_em interface

1. 修复 fund_portfolio_bond_hold_em 接口

(v1-11-54)=
### 1.11.54 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口

(v1-11-53)=
### 1.11.53 add: add stock_zh_a_hist_tx interface

1. 新增 stock_zh_a_hist_tx 接口

(v1-11-52)=
### 1.11.52 fix: fix fund_scale_change_em interface

1. 修复 fund_scale_change_em 接口

(v1-11-51)=
### 1.11.51 fix: fix stock_zh_a_daily interface

1. 修复 stock_zh_a_daily 接口

(v1-11-50)=
### 1.11.50 fix: fix amac_fund_abs support

1. 修复 amac_fund_abs 接口

(v1-11-49)=
### 1.11.49 add: add aarch64 support

1. 新增 aarch64 支持

(v1-11-48)=
### 1.11.48 fix: fix installation.md

1. 修复 installation.md

(v1-11-47)=
### 1.11.47 add: add akracer 0.0.8 support

1. 修复 akracer 0.0.8 support

(v1-11-46)=
### 1.11.46 add: add akracer support

1. 新增 akracer 支持 MacOS M 系列处理器使用

(v1-11-45)=
### 1.11.45 add: add stock_balance_sheet_by_report_delisted_em interface

1. 新增 stock_balance_sheet_by_report_delisted_em 接口
2. 新增 stock_profit_sheet_by_report_delisted_em 接口
3. 新增 stock_cash_flow_sheet_by_report_delisted_em 接口

(v1-11-44)=
### 1.11.44 add: add stock_cyq_em interface

1. 新增 stock_cyq_em 接口

(v1-11-43)=
### 1.11.43 fix: fix get_futures_daily interface

1. 修复 get_futures_daily 接口

(v1-11-42)=
### 1.11.42 fix: fix stock_gpzy_pledge_ratio_em interface

1. 修复 stock_gpzy_pledge_ratio_em 接口

(v1-11-41)=
### 1.11.41 fix: fix index_weibo_sina interface

1. 重命名 weibo_index 为 index_weibo_sina 接口

(v1-11-40)=
### 1.11.40 fix: fix index_option_300etf_qvix interface

1. 新增 index_option_300etf_qvix 接口

(v1-11-39)=
### 1.11.39 fix: fix index_option_50etf_qvix interface

1. 重命名 option_50etf_qvix 为 index_option_50etf_qvix 接口
2. 重命名 option_50etf_min_qvix 为 index_option_50etf_min_qvix 接口
3. 重命名 option_300etf_qvix 为 index_option_300etf_qvix 接口
4. 重命名 option_300etf_min_qvix 为 index_option_300etf_min_qvix 接口

(v1-11-38)=
### 1.11.38 fix: fix setup.py interface

1. 新增 python 3.12 支持

(v1-11-37)=
### 1.11.37 fix: fix index_fear_greed_funddb interface

1. 重命名 stock_fear_greed_funddb 为 index_fear_greed_funddb 接口

(v1-11-36)=
### 1.11.36 add: add stock_fear_greed_funddb interface

1. 新增 stock_fear_greed_funddb 接口

(v1-11-35)=
### 1.11.35 fix: fix stock_board_concept_hist_ths interface

1. 修复 stock_board_concept_hist_ths 接口

(v1-11-34)=
### 1.11.34 add: add stock_board_concept_graph_ths interface

1. 新增 stock_board_concept_graph_ths 接口

(v1-11-33)=
### 1.11.33 add: add stock_intraday_em interface

1. 新增 stock_intraday_em 接口

(v1-11-32)=
### 1.11.32 add: add stock_margin_ratio_pa interface

1. 新增 stock_margin_ratio_pa 接口

(v1-11-31)=
### 1.11.31 fix: fix futures_dce_warehouse_receipt interface

1. 修复 futures_dce_warehouse_receipt 接口

(v1-11-30)=
### 1.11.30 fix: fix stock_zh_a_st_em interface

1. 修复 stock_zh_a_st_em 接口

(v1-11-29)=
### 1.11.29 fix: fix bond_new_composite_index_cbond interface

1. 修复 bond_new_composite_index_cbond 接口

(v1-11-28)=
### 1.11.28 fix: fix stock_margin_detail_szse interface

1. 修复 stock_margin_detail_szse 接口

(v1-11-27)=
### 1.11.27 fix: fix stock_margin_detail_szse interface

1. 修复 stock_margin_detail_szse 接口

(v1-11-26)=
### 1.11.26 fix: fix macro_china_supply_of_money interface

1. 修复 macro_china_supply_of_money 接口

(v1-11-25)=
### 1.11.25 fix: fix macro_china_central_bank_balance interface

1. 修复 macro_china_central_bank_balance 接口

(v1-11-24)=
### 1.11.24 fix: fix macro_china_postal_telecommunicational interface

1. 修复 macro_china_postal_telecommunicational 接口

(v1-11-23)=
### 1.11.23 fix: fix macro_china_society_traffic_volume interface

1. 修复 macro_china_society_traffic_volume 接口

(v1-11-22)=
### 1.11.22 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-11-21)=
### 1.11.21 fix: fix get_dce_daily interface

1. 修复 get_dce_daily 接口

(v1-11-20)=
### 1.11.20 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-11-19)=
### 1.11.19 fix: fix drewry_wci_index interface

1. 修复 drewry_wci_index 接口

(v1-11-18)=
### 1.11.18 fix: fix get_rank_sum_daily interface

1. 修复 get_rank_sum_daily 接口

(v1-11-17)=
### 1.11.17 fix: fix futures_spot_price_daily interface

1. 修复 futures_spot_price_daily 接口

(v1-11-16)=
### 1.11.16 fix: fix stock_dividend_cninfo interface

1. 修复 stock_dividend_cninfo 接口

(v1-11-15)=
### 1.11.15 fix: fix stock_dividend_cninfo interface

1. 修复 stock_dividend_cninfo 接口
2. 修复 stock_zh_a_daily 接口

(v1-11-14)=
### 1.11.14 fix: fix migration_area_baidu interface

1. 修复 migration_area_baidu 接口

(v1-11-13)=
### 1.11.13 fix: fix futures_comm_info interface

1. 修复 futures_comm_info 接口

(v1-11-12)=
### 1.11.12 fix: fix stock_board_concept_hist_ths interface

1. 修复 stock_board_concept_hist_ths 接口

(v1-11-11)=
### 1.11.11 fix: fix spot_hist_sge interface

1. 修复 spot_hist_sge 接口

(v1-11-10)=
### 1.11.10 fix: fix bond_new_composite_index_cbond interface

1. 修复 bond_new_composite_index_cbond 接口
2. 修复 stock_board_industry_summary_ths 接口

(v1-11-9)=
### 1.11.9 fix: fix currency_boc_safe interface

1. 修复 currency_boc_safe 接口

(v1-11-8)=
### 1.11.8 fix: fix news_economic_baidu interface

1. 修复 news_economic_baidu 接口

(v1-11-7)=
### 1.11.7 fix: fix get_futures_daily interface

1. 修复 get_futures_daily 接口

(v1-11-6)=
### 1.11.6 fix: fix futures_main_sina interface

1. 修复 futures_main_sina 接口
2. 修复 get_receipt 接口

(v1-11-5)=
### 1.11.5 fix: fix macro_china_hk_cpi interface

1. 修复 macro_china_hk_cpi 接口

(v1-11-4)=
### 1.11.4 fix: fix bond_cb_profile_sina interface

1. 修复 bond_cb_profile_sina 接口

(v1-11-3)=
### 1.11.3 fix: fix stock_a_high_low_statistics interface

1. 修复 stock_a_high_low_statistics 接口

(v1-11-2)=
### 1.11.2 fix: fix stock_a_below_net_asset_statistics interface

1. 修复 stock_a_below_net_asset_statistics 接口

(v1-11-1)=
### 1.11.1 add: add index_us_stock_sina interface

1. 新增 index_us_stock_sina 接口

## 1.10.x

(v1-10-99)=
### 1.10.99 fix: fix crypto_bitcoin_cme interface

1. 修复 crypto_bitcoin_cme 接口

(v1-10-98)=
### 1.10.98 fix: fix get_cffex_rank_table interface

1. 修复 get_cffex_rank_table 接口

(v1-10-97)=
### 1.10.97 fix: fix stock_financial_analysis_indicator interface

1. 修复 stock_financial_analysis_indicator 接口

(v1-10-96)=
### 1.10.96 fix: fix stock_hk_daily interface

1. 修复 stock_hk_daily 接口

(v1-10-95)=
### 1.10.95 fix: fix crypto_bitcoin_cme interface

1. 修复 crypto_bitcoin_cme 接口
2. 修复 stock_zh_a_minute 接口
3. 修复 crypto_js_spot 接口

(v1-10-94)=
### 1.10.94 add: add macro_china_nbs_nation interface

1. 修复 macro_china_nbs_nation 接口

(v1-10-93)=
### 1.10.93 add: add stock_ipo_summary_cninfo interface

1. 新增 stock_ipo_summary_cninfo 接口

(v1-10-92)=
### 1.10.92 fix: fix stock_individual_fund_flow interface

1. 修复 stock_individual_fund_flow 接口

(v1-10-91)=
### 1.10.91 fix: fix stock_share_hold_change_szse interface

1. 修复 stock_share_hold_change_szse 接口
2. 修复 futures_dce_position_rank 接口

(v1-10-90)=
### 1.10.90 fix: fix futures_comex_inventory interface

1. 修复 futures_comex_inventory 接口

(v1-10-89)=
### 1.10.89 add: add stock_share_hold_change_bse interface

1. 新增 stock_share_hold_change_bse 接口
2. 新增 stock_share_hold_change_sse 接口
3. 新增 stock_share_hold_change_szse 接口

(v1-10-88)=
### 1.10.88 add: add stock_research_report_em interface

1. 新增 stock_research_report_em 接口

(v1-10-87)=
### 1.10.87 add: add stock_zdhtmx_em interface

1. 新增 stock_zdhtmx_em 接口

(v1-10-86)=
### 1.10.86 add: add stock_gddh_em interface

1. 新增 stock_gddh_em 接口

(v1-10-85)=
### 1.10.85 fix: fix stock_hot_rank_wc interface

1. 修复 stock_hot_rank_wc 接口

(v1-10-84)=
### 1.10.84 fix: fix stock_us_fundamental interface

1. 修复 stock_us_fundamental 接口

(v1-10-83)=
### 1.10.83 add: add stock_industry_clf_hist_sw interface

1. 新增 stock_industry_clf_hist_sw 接口

(v1-10-82)=
### 1.10.82 fix: fix currency_boc_sina interface

1. 修复 currency_boc_sina 接口
2. 修复 futures_dce_position_rank 接口
3. 修复 get_rank_sum_daily 接口

(v1-10-81)=
### 1.10.81 fix: fix stock_bid_ask_em interface

1. 修复 stock_bid_ask_em 接口
2. 移除 stock_us_zh_spot 接口

(v1-10-80)=
### 1.10.80 fix: fix macro_china_gyzjz interface

1. 修复 macro_china_gyzjz 接口

(v1-10-79)=
### 1.10.79 add: add stock_hold_management_detail_em interface

1. 新增 stock_hold_management_detail_em 接口
2. 新增 stock_hold_management_person_em 接口
3. 新增 stock_gsrl_gsdt_em 接口

(v1-10-78)=
### 1.10.78 fix: fix get_cffex_rank_table interface

1. 修复 get_cffex_rank_table 接口
2. 修复 futures_spot_price 接口

(v1-10-77)=
### 1.10.77 add: add bond_cb_profile_sina interface

1. 新增 bond_cb_profile_sina 接口
2. 新增 bond_cb_summary_sina 接口

(v1-10-76)=
### 1.10.76 fix: fix stock_notice_report interface

1. 修复 stock_notice_report 接口
2. 修复 stock_irm_cninfo 接口

(v1-10-75)=
### 1.10.75 add: add macro_china_urban_unemployment interface

1. 新增 macro_china_urban_unemployment 接口

(v1-10-74)=
### 1.10.74 add: add stock_sns_sseinfo interface

1. 新增 stock_sns_sseinfo 接口

(v1-10-73)=
### 1.10.73 add: add stock_irm_cninfo interface

1. 新增 stock_irm_cninfo 接口
2. 新增 stock_irm_ans_cninfo 接口

(v1-10-72)=
### 1.10.72 fix: fix stock_financial_hk_report_em interface

1. 修复 stock_financial_hk_report_em 接口

(v1-10-71)=
### 1.10.71 fix: fix stock_us_hist interface

1. 修复 stock_us_hist 接口
2. 移除 sw 相关接口

(v1-10-70)=
### 1.10.70 fix: fix stock_zh_a_hist interface

1. 修复 stock_zh_a_hist 接口

(v1-10-69)=
### 1.10.69 fix: fix currency_latest interface

1. 修复 currency_latest 接口
2. 修复 currency_history 接口
3. 修复 currency_time_series 接口
4. 修复 currency_currencies 接口
5. 修复 currency_convert 接口

(v1-10-68)=
### 1.10.68 fix: fix option_gfex_daily interface

1. 修复 option_gfex_daily 接口

(v1-10-67)=
### 1.10.67 rem: rem futures_egg_price_yearly interface

1. 移除 futures_egg_price_yearly 等接口

(v1-10-66)=
### 1.10.66 fix: fix stock_financial_report_sina interface

1. 修复 stock_financial_report_sina 接口

(v1-10-65)=
### 1.10.65 fix: fix macro_china_lpr interface

1. 修复 macro_china_lpr 接口

(v1-10-64)=
### 1.10.64 fix: fix stock_zh_b_spot interface

1. 修复 stock_zh_b_spot 接口

(v1-10-63)=
### 1.10.63 fix: fix stock_esg_hz_sina interface

1. 修复 stock_esg_hz_sina 接口

(v1-10-62)=
### 1.10.62 fix: fix index_hist_sw interface

1. 修复 index_hist_sw 接口

(v1-10-61)=
### 1.10.61 fix: fix macro_cnbs interface

1. 修复 macro_cnbs 接口

(v1-10-60)=
### 1.10.60 add: add macro_usa_cpi_yoy interface

1. 新增 macro_usa_cpi_yoy 接口

(v1-10-59)=
### 1.10.59 add: add fund_announcement_personnel_em interface

1. 新增 fund_announcement_personnel_em 接口

(v1-10-58)=
### 1.10.58 fix: fix fund_etf_hist_em interface

1. 修复 fund_etf_hist_em 接口

(v1-10-57)=
### 1.10.57 fix: fix stock_zh_valuation_baidu interface

1. 修复 stock_zh_valuation_baidu 接口

(v1-10-56)=
### 1.10.56 fix: fix stock_zh_b_daily interface

1. 修复 stock_zh_b_daily 接口

(v1-10-55)=
### 1.10.55 fix: fix macro_usa_personal_spending interface

1. 修复 macro_usa_personal_spending 接口
2. 修复 append to concat 方法

(v1-10-54)=
### 1.10.54 fix: fix macro_usa_core_cpi_monthly interface

1. 修复 macro_usa_core_cpi_monthly 接口

(v1-10-53)=
### 1.10.53 fix: fix index_stock_cons_csindex interface

1. 修复 index_stock_cons_csindex 接口

(v1-10-52)=
### 1.10.52 fix: fix stock_financial_hk_report_em interface

1. 修复 stock_financial_hk_report_em 接口
2. 修复 stock_financial_hk_analysis_indicator_em 接口
3. 修复 index_value_name_funddb 接口

(v1-10-51)=
### 1.10.51 fix: fix fund_money_rank_em interface

1. 修复 fund_money_rank_em 接口

(v1-10-50)=
### 1.10.50 fix: fix car_energy_sale_cpca interface

1. 修复 car_energy_sale_cpca 接口

(v1-10-49)=
### 1.10.49 fix: fix stock_hot_rank_em interface

1. 修复 stock_hot_rank_em 接口
2. 移除 club_rank_game 接口
3. 移除 player_rank_game 接口

(v1-10-48)=
### 1.10.48 add: add stock_esg_hz_sina interface

1. 新增 stock_esg_hz_sina 接口

(v1-10-47)=
### 1.10.47 add: add stock_esg_rate_sina interface

1. 新增 stock_esg_rate_sina 接口

(v1-10-46)=
### 1.10.46 fix: fix index_value_hist_funddb interface

1. 修复 index_value_hist_funddb 接口

(v1-10-45)=
### 1.10.45 fix: fix stock_zh_a_minute interface

1. 修复 stock_zh_a_minute 接口

(v1-10-44)=
### 1.10.44 fix: fix get_shfe_rank_table interface

1. 修复 get_shfe_rank_table 接口

(v1-10-43)=
### 1.10.43 rem: rem index_vix interface

1. 移除 index_vix 接口

(v1-10-42)=
### 1.10.42 fix: fix fund_rating_all interface

1. 修复 fund_rating_all 接口
2. 修复 fund_rating_sh 接口
3. 修复 fund_rating_zs 接口
4. 修复 fund_rating_ja 接口

(v1-10-41)=
### 1.10.41 add: add fund_lof_hist_em interface

1. 新增 fund_lof_hist_em 接口
2. 新增 fund_lof_spot_em 接口
3. 新增 fund_lof_hist_min_em 接口

(v1-10-40)=
### 1.10.40 fix: fix futures_news_baidu interface

1. 修复 futures_news_baidu 接口

(v1-10-39)=
### 1.10.39 fix: fix stock_board_concept_hist_min_em interface

1. 修复 stock_board_concept_hist_min_em 接口

(v1-10-38)=
### 1.10.38 fix: fix stock_board_industry_hist_min_em interface

1. 修复 stock_board_industry_hist_min_em 接口

(v1-10-37)=
### 1.10.37 rem: rem index_stock_hist interface

1. 移除 index_stock_hist 接口

(v1-10-36)=
### 1.10.36 fix: fix stock_sy_profile_em interface

1. 修复 stock_sy_profile_em 接口
2. 修复 stock_sy_yq_em 接口
3. 修复 stock_sy_jz_em 接口
4. 修复 stock_sy_em 接口
5. 修复 stock_sy_hy_em 接口

(v1-10-35)=
### 1.10.35 add: add get_gfex_receipt interface

1. 新增 get_gfex_receipt 接口

(v1-10-34)=
### 1.10.34 fix: fix futures_display_main_sina interface

1. 修复 futures_display_main_sina 接口

(v1-10-33)=
### 1.10.33 fix: fix index_sugar_msweet interface

1. 修复 index_sugar_msweet 接口
2. 修复 index_eri 接口
3. 修复 drewry_wci_index 接口

(v1-10-32)=
### 1.10.32 fix: fix get_cffex_daily interface

1. 修复 get_cffex_daily 接口

(v1-10-31)=
### 1.10.31 fix: fix zh_subscribe_exchange_symbol interface

1. 修复 zh_subscribe_exchange_symbol 接口

(v1-10-30)=
### 1.10.30 fix: fix stock_info_sz_name_code interface

1. 修复 stock_info_sz_name_code 接口

(v1-10-29)=
### 1.10.29 fix: fix stock_zh_index_daily_em interface

1. 修复 stock_zh_index_daily_em 接口

(v1-10-28)=
### 1.10.28 fix: fix stock_hot_up_em interface

1. 修复 stock_hot_up_em 接口

(v1-10-27)=
### 1.10.27 fix: fix stock_hot_up_em interface

1. 修复 stock_hot_up_em 接口

(v1-10-26)=
### 1.10.26 add: add stock_hot_up_em interface

1. 新增 stock_hot_up_em 接口

(v1-10-25)=
### 1.10.25 fix: fix index_sugar_msweet interface

1. 修复 index_sugar_msweet 接口
2. 修复 index_inner_quote_sugar_msweet 接口
3. 修复 index_outer_quote_sugar_msweet 接口

(v1-10-24)=
### 1.10.24 fix: fix stock_zh_a_daily interface

1. 修复 stock_zh_a_daily 接口

(v1-10-23)=
### 1.10.23 fix: fix index_kq_fz interface

1. 修复 index_kq_fz 接口
2. 修复 index_kq_fashion 接口

(v1-10-22)=
### 1.10.22 fix: fix macro_china_cpi_monthly interface

1. 修复 macro_china_cpi_monthly 接口

(v1-10-21)=
### 1.10.21 fix: fix fund_report_stock_cninfo interface

1. 修复 fund_report_stock_cninfo 接口
2. 修复 fund_report_industry_allocation_cninfo 接口
3. 修复 fund_report_asset_allocation_cninfo 接口

(v1-10-20)=
### 1.10.20 fix: fix stock_new_gh_cninfo interface

1. 修复 stock_new_gh_cninfo 接口
2. 修复 stock_new_ipo_cninfo 接口

(v1-10-19)=
### 1.10.19 fix: fix bond_treasure_issue_cninfo interface

1. 修复 bond_treasure_issue_cninfo 接口
2. 修复 bond_local_government_issue_cninfo 接口
3. 修复 bond_corporate_issue_cninfo 接口
4. 修复 bond_cov_issue_cninfo 接口
5. 修复 bond_cov_stock_issue_cninfo 接口

(v1-10-18)=
### 1.10.18 fix: fix index_yw interface

1. 修复 index_yw 接口
2. 修复 spot_goods 接口

(v1-10-17)=
### 1.10.17 fix: fix stock_allotment_cninfo interface

1. 修复 stock_allotment_cninfo 接口

(v1-10-16)=
### 1.10.16 fix: fix bond_zh_hs_cov_min interface

1. 修复 bond_zh_hs_cov_min 接口

(v1-10-15)=
### 1.10.15 fix: fix bond_zh_hs_cov_pre_min interface

1. 修复 bond_zh_hs_cov_pre_min 接口

(v1-10-14)=
### 1.10.14 fix: fix bond_zh_hs_cov_min interface

1. 修复 bond_zh_hs_cov_min 接口的时间显示问题

(v1-10-13)=
### 1.10.13 fix: fix stock_share_change_cninfo interface

1. 修复 stock_share_change_cninfo 接口

(v1-10-12)=
### 1.10.12 fix: fix bond_cb_adj_logs_jsl interface

1. 修复 bond_cb_adj_logs_jsl 接口

(v1-10-11)=
### 1.10.11 fix: fix stock_zh_a_hist_pre_min_em interface

1. 修复 stock_zh_a_hist_pre_min_em 接口

(v1-10-10)=
### 1.10.10 fix: fix stock_zh_a_hist interface

1. 修复 stock_zh_a_hist 接口

(v1-10-9)=
### 1.10.9 fix: fix bond_zh_hs_cov_min interface

1. 修复 bond_zh_hs_cov_min 接口

(v1-10-8)=
### 1.10.8 fix: fix futures_volatility_index_nh interface

1. 修复 futures_volatility_index_nh 接口

(v1-10-7)=
### 1.10.7 fix: fix option_finance_board interface

1. 修复 option_finance_board 接口

(v1-10-6)=
### 1.10.6 fix: fix futures_nh_volatility_index interface

1. 修复 futures_nh_volatility_index 接口

(v1-10-5)=
### 1.10.5 fix: fix index_level_one_hist_sw interface

1. 修复 index_level_one_hist_sw 接口

(v1-10-4)=
### 1.10.4 fix: fix futures_return_index_nh interface

1. 修复 futures_return_index_nh 接口
2. 修复 futures_price_index_nh 接口

(v1-10-3)=
### 1.10.3 fix: fix stock_gdfx_holding_analyse_em interface

1. 修复 stock_gdfx_holding_analyse_em 接口

(v1-10-2)=
### 1.10.2 fix: fix stock_gdfx_holding_detail_em interface

1. 修复 stock_gdfx_holding_detail_em 接口
2. 修复 stock_gdfx_holding_analyse_em 接口

(v1-10-1)=
### 1.10.1 fix: fix stock_hold_control_cninfo interface

1. 修复 stock_hold_control_cninfo 接口

## 1.9.x

(v1-9-99)=
### 1.9.99 fix: fix stock_hold_num_cninfo interface

1. 修复 stock_hold_num_cninfo 接口

(v1-9-98)=
### 1.9.98 fix: fix stock_hold_control_cninfo interface

1. 修复 stock_hold_control_cninfo 接口

(v1-9-97)=
### 1.9.97 fix: fix stock_industry_category_cninfo interface

1. 修复 stock_industry_category_cninfo 接口

(v1-9-96)=
### 1.9.96 fix: fix stock_hold_control_cninfo interface

1. 修复 stock_hold_control_cninfo 接口

(v1-9-95)=
### 1.9.95 fix: fix stock_zh_index_hist_csindex interface

1. 修复 stock_zh_index_hist_csindex 接口

(v1-9-94)=
### 1.9.94 fix: fix stock_a_indicator_lg interface

1. 修复 stock_a_indicator_lg 接口

(v1-9-93)=
### 1.9.93 fix: fix index_level_one_hist_sw interface

1. 修复 index_level_one_hist_sw 接口

(v1-9-92)=
### 1.9.92 fix: fix article_ff_crr interface

1. 修复 article_ff_crr 接口

(v1-9-91)=
### 1.9.91 add: add stock_financial_abstract_ths interface

1. 新增 stock_financial_abstract_ths 接口

(v1-9-90)=
### 1.9.90 fix: fix stock_sse_deal_daily interface

1. 修复 stock_sse_deal_daily 接口

(v1-9-89)=
### 1.9.89 fix: fix index_kq_fz interface

1. 修复 index_kq_fz 接口

(v1-9-88)=
### 1.9.88 fix: fix setup.py

1. 移除 setup.py 中的相关依赖

(v1-9-87)=
### 1.9.87 add: add option_minute_em interface

1. 新增 option_minute_em 接口

(v1-9-86)=
### 1.9.86 fix: fix index_kq_fz interface

1. 修复 index_kq_fz 接口

(v1-9-85)=
### 1.9.85 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-9-84)=
### 1.9.84 fix: fix stock_hk_fhpx_detail_ths interface

1. 修复 stock_hk_fhpx_detail_ths 接口

(v1-9-83)=
### 1.9.83 add: add stock_concept_fund_flow_hist interface

1. 新增 stock_concept_fund_flow_hist 接口

(v1-9-82)=
### 1.9.82 fix: fix currency_boc_safe interface

1. 修复 currency_boc_safe 接口

(v1-9-81)=
### 1.9.81 add: add stock_hk_index_spot_sina interface

1. 新增 stock_hk_index_spot_sina 接口
2. 新增 stock_hk_index_daily_em 接口
3. 新增 stock_hk_index_spot_em 接口
4. 新增 stock_hk_index_daily_sina 接口

(v1-9-80)=
### 1.9.80 fix: fix futures_spot_price interface

1. 修复 futures_spot_price 接口

(v1-9-79)=
### 1.9.79 fix: fix stock_sse_deal_daily interface

1. 修复 stock_sse_deal_daily 接口

(v1-9-78)=
### 1.9.78 fix: fix macro_usa_gdp_monthly interface

1. 修复 macro_usa_gdp_monthly 接口

(v1-9-77)=
### 1.9.77 fix: fix stock_hot_rank_wc interface

1. 修复 stock_hot_rank_wc 接口

(v1-9-76)=
### 1.9.76 fix: fix stock_sector_detail interface

1. 修复 stock_sector_detail 接口

(v1-9-75)=
### 1.9.75 fix: fix stock_board_industry_index_ths interface

1. 修复 stock_board_industry_index_ths 接口

(v1-9-74)=
### 1.9.74 fix: fix get_shfe_rank_table interface

1. 修复 get_shfe_rank_table 接口

(v1-9-73)=
### 1.9.73 add: add bond_zh_cov_info_ths interface

1. 新增 bond_zh_cov_info_ths 接口

(v1-9-72)=
### 1.9.72 fix: fix fund_manager interface

1. 修复 fund_manager 接口

(v1-9-71)=
### 1.9.71 fix: fix stock_lh_yyb_most interface

1. 修复 stock_lh_yyb_most 接口

(v1-9-70)=
### 1.9.70 fix: fix stock_szse_sector_summary interface

1. 修复 stock_szse_sector_summary 接口

(v1-9-69)=
### 1.9.69 fix: fix stock_lh_yyb_capital interface

1. 修复 stock_lh_yyb_capital 接口

(v1-9-68)=
### 1.9.68 fix: fix stock_lh_yyb_capital interface

1. 修复 stock_lh_yyb_capital 接口

(v1-9-67)=
### 1.9.67 fix: fix futures_zh_daily_sina interface

1. 修复 futures_zh_daily_sina 接口

(v1-9-66)=
### 1.9.66 fix: fix match_main_contract interface

1. 修复 match_main_contract 接口

(v1-9-65)=
### 1.9.65 fix: fix stock_hot_search_baidu interface

1. 修复 stock_hot_search_baidu 接口

(v1-9-64)=
### 1.9.64 fix: fix stock_a_indicator_lg interface

1. 修复 stock_a_indicator_lg 接口

(v1-9-63)=
### 1.9.63 fix: fix get_czce_rank_table interface

1. 修复 get_czce_rank_table 接口

(v1-9-62)=
### 1.9.62 fix: fix bond_zh_us_rate interface

1. 修复 bond_zh_us_rate 接口

(v1-9-61)=
### 1.9.61 fix: fix stock_lhb_detail_daily_sina interface

1. 修复 stock_lhb_detail_daily_sina 接口

(v1-9-60)=
### 1.9.60 add: add stock_hk_fhpx_detail_ths interface

1. 新增 stock_hk_fhpx_detail_ths 接口

(v1-9-59)=
### 1.9.59 fix: fix stock_hot_search_baidu interface

1. 修复 stock_hot_search_baidu 接口

(v1-9-58)=
### 1.9.58 add: add option_gfex_daily interface

1. 新增 option_gfex_daily 接口
2. 新增 option_gfex_vol_daily 接口

(v1-9-57)=
### 1.9.57 fix: fix stock_lhb_detail_em interface

1. 修复 stock_lhb_detail_em 接口

(v1-9-56)=
### 1.9.56 fix: fix get_receipt interface

1. 修复 get_receipt 接口

(v1-9-55)=
### 1.9.55 fix: fix stock_zh_valuation_baidu interface

1. 修复 stock_zh_valuation_baidu 接口

(v1-9-54)=
### 1.9.54 fix: fix stock_board_concept_cons_ths interface

1. 修复 stock_board_concept_cons_ths 接口

(v1-9-53)=
### 1.9.53 fix: fix get_ine_daily interface

1. 修复 get_ine_daily 接口

(v1-9-52)=
### 1.9.52 fix: fix get_shfe_rank_table interface

1. 修复 get_shfe_rank_table 接口

(v1-9-51)=
### 1.9.51 fix: fix get_shfe_daily interface

1. 修复 get_shfe_daily 接口

(v1-9-50)=
### 1.9.50 fix: fix stock_a_all_pb interface

1. 修复 stock_a_all_pb 接口
2. 修复 stock_a_ttm_lyr 接口

(v1-9-49)=
### 1.9.49 add: add stock_lhb_yybph_em interface

1. 新增 stock_lhb_yybph_em 接口
2. 新增 stock_lhb_jgstatistic_em 接口
3. 新增 stock_lhb_traderstatistic_em 接口

(v1-9-48)=
### 1.9.48 fix: fix index_stock_cons interface

1. 修复 index_stock_cons 接口

(v1-9-47)=
### 1.9.47 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口

(v1-9-46)=
### 1.9.46 fix: fix stock_a_gxl_lg interface

1. 修复 stock_a_gxl_lg 接口

(v1-9-45)=
### 1.9.45 add: add stock_fhps_detail_ths interface

1. 新增 stock_fhps_detail_ths 接口

(v1-9-44)=
### 1.9.44 fix: fix stock_a_high_low_statistics interface

1. 修复 stock_a_high_low_statistics 接口

(v1-9-43)=
### 1.9.43 fix: fix stock_a_congestion_lg interface

1. 修复 stock_a_congestion_lg 接口

(v1-9-42)=
### 1.9.42 add: add stock_bid_ask_em interface

1. 新增 stock_bid_ask_em 接口

(v1-9-41)=
### 1.9.41 fix: fix stock_a_indicator_lg interface

1. 修复 stock_a_indicator_lg 接口

(v1-9-40)=
### 1.9.40 fix: fix stock_profit_forecast_em interface

1. 修复 stock_profit_forecast_em 接口
2. 修复 stock_index_pb_lg 接口
3. 修复 stock_index_pe_lg 接口

(v1-9-39)=
### 1.9.39 fix: fix fund_stock_position_lg interface

1. 修复 fund_stock_position_lg 接口
2. 修复 fund_balance_position_lg 接口
3. 修复 fund_linghuo_position_lg 接口
4. 修复 stock_ebs_lg 接口
5. 修复 stock_buffett_index_lg 接口

(v1-9-38)=
### 1.9.38 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口

(v1-9-37)=
### 1.9.37 fix: fix stock_hk_indicator_eniu interface

1. 修复 stock_hk_indicator_eniu 接口

(v1-9-36)=
### 1.9.36 fix: fix stock_market_pe_lg interface

1. 修复 stock_market_pe_lg 接口
2. 修复 stock_market_pb_lg 接口
3. 修复 stock_index_pb_lg 接口
4. 修复 stock_index_pe_lg 接口

(v1-9-35)=
### 1.9.35 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口

(v1-9-34)=
### 1.9.34 fix: fix stock_zh_a_tick_tx_js interface

1. 修复 stock_zh_a_tick_tx_js 接口

(v1-9-33)=
### 1.9.33 add: add stock_hk_main_board_spot_em interface

1. 新增 stock_hk_main_board_spot_em 接口

(v1-9-32)=
### 1.9.32 fix: fix bank_fjcf_table_detail interface

1. 修复 bank_fjcf_table_detail 接口

(v1-9-31)=
### 1.9.31 fix: fix amac_fund_info interface

1. 修复 amac_fund_info 接口

(v1-9-30)=
### 1.9.30 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口

(v1-9-29)=
### 1.9.29 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口

(v1-9-28)=
### 1.9.28 fix: fix stock_financial_report_sina interface

1. 修复 stock_financial_report_sina 接口

(v1-9-27)=
### 1.9.27 fix: fix fund_exchange_rank_em interface

1. 修复 fund_exchange_rank_em 接口
2. 修复 fund_money_rank_em 接口
3. 修复 fund_hk_rank_em 接口
4. 修复 fund_lcx_rank_em 接口

(v1-9-26)=
### 1.9.26 fix: fix bond_cb_jsl interface

1. 修复 bond_cb_jsl 接口

(v1-9-25)=
### 1.9.25 add: add stock_hk_hot_rank_em interface

1. 新增 stock_hk_hot_rank_em 接口
2. 新增 stock_hk_hot_rank_detail_em 接口
3. 新增 stock_hk_hot_rank_latest_em 接口
4. 新增 stock_hk_hot_rank_detail_realtime_em 接口

(v1-9-24)=
### 1.9.24 fix: fix bond_cb_adj_logs_jsl interface

1. 修复 bond_cb_adj_logs_jsl 接口

(v1-9-23)=
### 1.9.23 fix: fix bond_cb_redeem_jsl interface

1. 修复 bond_cb_redeem_jsl 接口

(v1-9-22)=
### 1.9.22 fix: fix fund_hk_fund_hist_em interface

1. 修复 fund_hk_fund_hist_em 接口

(v1-9-21)=
### 1.9.21 fix: fix fund_financial_fund_info_em interface

1. 修复 fund_financial_fund_info_em 接口

(v1-9-20)=
### 1.9.20 fix: fix fund_financial_fund_info_em interface

1. 修复 fund_financial_fund_info_em 接口

(v1-9-19)=
### 1.9.19 fix: fix macro_cnbs interface

1. 修复 macro_cnbs 接口

(v1-9-18)=
### 1.9.18 fix: fix macro_china_market_margin_sh interface

1. 修复 macro_china_market_margin_sh 接口

(v1-9-17)=
### 1.9.17 add: add stock_board_industry_spot_em interface

1. 新增 stock_board_industry_spot_em 接口

(v1-9-16)=
### 1.9.16 fix: fix stock_financial_abstract interface

1. 修复 stock_financial_abstract 接口

(v1-9-15)=
### 1.9.15 fix: fix stock_hk_daily interface

1. 修复 stock_hk_daily 接口

(v1-9-14)=
### 1.9.14 fix: fix option_risk_analysis_em interface

1. 修复 option_risk_analysis_em 接口

(v1-9-13)=
### 1.9.13 fix: fix stock_zh_valuation_baidu interface

1. 修复 stock_zh_valuation_baidu 接口

(v1-9-12)=
### 1.9.12 fix: fix stock_hot_rank_wc interface

1. 修复 stock_hot_rank_wc 接口

(v1-9-11)=
### 1.9.11 add: add stock_sector_fund_flow_hist interface

1. 新增 stock_sector_fund_flow_hist 接口
2. 新增 stock_sector_fund_flow_summary 接口

(v1-9-10)=
### 1.9.10 add: add macro_shipping_bcti interface

1. 新增 macro_shipping_bcti 接口

(v1-9-9)=
### 1.9.9 add: add macro_shipping_bci interface

1. 新增 macro_shipping_bci 接口
2. 新增 macro_shipping_bdi 接口
3. 新增 macro_shipping_bpi 接口
4. 新增 macro_shipping_bcti 接口

(v1-9-8)=
### 1.9.8 fix: fix stock_hk_valuation_baidu interface

1. 修复 stock_hk_valuation_baidu 接口

(v1-9-7)=
### 1.9.7 add: add stock_profit_forecast_ths interface

1. 新增 stock_profit_forecast_ths 接口
2. 重命名 stock_profit_forecast 为 stock_profit_forecast_em

(v1-9-6)=
### 1.9.6 fix: fix futures_hog_info interface

1. 修复 futures_hog_info 接口

(v1-9-5)=
### 1.9.5 fix: fix stock_info_a_code_name interface

1. 修复 stock_info_a_code_name 接口

(v1-9-4)=
### 1.9.4 fix: fix drewry_wci_index interface

1. 修复 drewry_wci_index 接口

(v1-9-3)=
### 1.9.3 fix: fix fx_quote_baidu interface

1. 修复 fx_quote_baidu 接口

(v1-9-2)=
### 1.9.2 fix: fix stock_xgsglb_em interface

1. 修复 stock_xgsglb_em 接口

(v1-9-1)=
### 1.9.1 fix: fix index_value_name_funddb interface

1. 修复 index_value_name_funddb 接口

## 1.8.x

(v1-8-99)=
### 1.8.99 add: add futures_news_shmet interface

1. 新增 futures_news_shmet 接口

(v1-8-98)=
### 1.8.98 fix: fix stock_info_sz_delist interface

1. 修复 stock_info_sz_delist 接口

(v1-8-97)=
### 1.8.97 fix: fix futures_egg_price_yearly interface

1. 修复 futures_egg_price_yearly 接口
2. 修复 futures_egg_price_area 接口
3. 修复 futures_egg_price 接口

(v1-8-96)=
### 1.8.96 fix: fix option_finance_board interface

1. 修复 option_finance_board 接口

(v1-8-95)=
### 1.8.95 fix: fix index_zh_a_hist interface

1. 修复 index_zh_a_hist 接口

(v1-8-94)=
### 1.8.94 fix: fix Dockerfile

1. 修复 Dockerfile

(v1-8-93)=
### 1.8.93 fix: fix stock_gdfx_holding_detail_em interface

1. 修复 stock_gdfx_holding_detail_em 接口

(v1-8-92)=
### 1.8.92 fix: fix stock_institute_hold interface

1. 修复 stock_institute_hold 接口

(v1-8-91)=
### 1.8.91 fix: fix sunrise_monthly interface

1. 修复 sunrise_monthly 接口

(v1-8-90)=
### 1.8.90 fix: fix bond_info_detail_cm interface

1. 修复 bond_info_detail_cm 接口

(v1-8-89)=
### 1.8.89 fix: fix sunrise_city_list interface

1. 修复 sunrise_city_list 接口

(v1-8-88)=
### 1.8.88 fix: fix stock_info_sz_delist interface

1. 修复 stock_info_sz_delist 接口

(v1-8-87)=
### 1.8.87 fix: fix stock_info_sz_change_name interface

1. 修复 stock_info_sz_change_name 接口

(v1-8-86)=
### 1.8.86 fix: fix stock_info_sh_delist interface

1. 修复 stock_info_sh_delist 接口

(v1-8-85)=
### 1.8.85 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口

(v1-8-84)=
### 1.8.84 remove: remove stock_zh_a_scr_report interface

1. 移除 stock_zh_a_scr_report 接口

(v1-8-83)=
### 1.8.83 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口

(v1-8-82)=
### 1.8.82 fix: fix stock_fund_stock_holder interface

1. 修复 stock_fund_stock_holder 接口

(v1-8-81)=
### 1.8.81 fix: fix futures_hog_info interface

1. 修复 futures_hog_info 接口

(v1-8-80)=
### 1.8.80 fix: fix stock_profit_forecast interface

1. 修复 stock_profit_forecast 接口

(v1-8-79)=
### 1.8.79 fix: fix stock_hk_valuation_baidu interface

1. 修复 stock_hk_valuation_baidu 接口

(v1-8-78)=
### 1.8.78 fix: fix stock_profit_forecast interface

1. 修复 stock_profit_forecast 接口

(v1-8-77)=
### 1.8.77 fix: fix stock_analyst_rank_em interface

1. 修复 stock_analyst_rank_em 接口

(v1-8-76)=
### 1.8.76 remove: remove js_news and ws interface

1. 移除 js_news 及 ws 相关接口

(v1-8-75)=
### 1.8.75 add: add stock_cy_a_spot_em interface

1. 新增 stock_cy_a_spot_em 接口

(v1-8-74)=
### 1.8.74 fix: fix drewry_wci_index interface

1. 修复 drewry_wci_index 接口

(v1-8-73)=
### 1.8.73 add: add stock_zyjs_ths interface

1. 新增 stock_zyjs_ths 接口

(v1-8-72)=
### 1.8.72 fix: fix drewry_wci_index interface

1. 修复 drewry_wci_index 接口

(v1-8-71)=
### 1.8.71 add: add stock_zygc_em interface

1. 新增 stock_zygc_em 接口

(v1-8-70)=
### 1.8.70 add: add stock_market_pe_lg interface

1. 新增 stock_market_pe_lg 接口
2. 新增 stock_index_pe_lg 接口
3. 新增 stock_market_pb_lg 接口
4. 新增 stock_index_pb_lg 接口

(v1-8-69)=
### 1.8.69 fix: fix stock_individual_fund_flow_rank interface

1. 修复 stock_individual_fund_flow_rank 接口

(v1-8-68)=
### 1.8.68 fix: fix stock_individual_fund_flow interface

1. 修复 stock_individual_fund_flow 接口

(v1-8-67)=
### 1.8.67 fix: fix python warning 3.7.x support

1. 修复 python warning 3.7.x support

(v1-8-66)=
### 1.8.66 fix: fix python 3.7.x support

1. 修复 python 3.7.x support

(v1-8-65)=
### 1.8.65 fix: fix get_roll_yield_bar interface

1. 修复 get_roll_yield_bar 接口

(v1-8-64)=
### 1.8.64 fix: fix stock_ggcg_em interface

1. 修复 stock_ggcg_em 接口

(v1-8-63)=
### 1.8.63 fix: fix stock_cash_flow_sheet_by_report_em interface

1. 修复 stock_cash_flow_sheet_by_report_em 接口

(v1-8-62)=
### 1.8.62 fix: fix stock_board_industry_index_ths interface

1. 修复 stock_board_industry_index_ths 接口

(v1-8-61)=
### 1.8.61 fix: fix futures_comm_info interface

1. 修复 futures_comm_info 接口

(v1-8-60)=
### 1.8.60 fix: fix hurun_rank interface

1. 修复 hurun_rank 接口

(v1-8-59)=
### 1.8.59 fix: fix stock_zh_valuation_baidu interface

1. 修复 stock_zh_valuation_baidu 接口

(v1-8-58)=
### 1.8.58 fix: fix get_calendar interface

1. 修复 get_calendar 接口

(v1-8-57)=
### 1.8.57 fix: fix stock_szse_summary interface

1. 修复 stock_szse_summary 接口

(v1-8-56)=
### 1.8.56 fix: fix stock_hk_valuation_baidu interface

1. 修复 stock_hk_valuation_baidu 接口

(v1-8-55)=
### 1.8.55 fix: fix macro_usa_pmi interface

1. 修复 macro_usa_pmi 接口

(v1-8-54)=
### 1.8.54 fix: fix get_roll_yield_bar interface

1. 修复 get_roll_yield_bar 接口

(v1-8-53)=
### 1.8.53 fix: fix stock_hot_rank_wc interface

1. 修复 stock_hot_rank_wc 接口

(v1-8-52)=
### 1.8.52 fix: fix index_value_hist_funddb interface

1. 修复 index_value_hist_funddb 接口

(v1-8-51)=
### 1.8.51 fix: fix fortune_rank interface

1. 修复 fortune_rank 接口

(v1-8-50)=
### 1.8.50 fix: fix stock_us_daily interface

1. 修复 stock_us_daily 接口

(v1-8-49)=
### 1.8.49 fix: fix futures_comm_info interface

1. 修复 futures_comm_info 接口

(v1-8-48)=
### 1.8.48 add: add fund_etf_hist_em interface

1. 新增 fund_etf_hist_em 接口
2. 新增 fund_etf_hist_min_em 接口
3. 新增 fund_etf_spot_em 接口

(v1-8-47)=
### 1.8.47 add: add option_cffex_sz50_list_sina interface

1. 新增 option_cffex_sz50_list_sina 接口
2. 新增 option_cffex_sz50_spot_sina 接口
3. 新增 option_cffex_sz50_daily_sina 接口

(v1-8-46)=
### 1.8.46 fix: fix get_roll_yield_bar interface

1. 修复 get_roll_yield_bar 接口

(v1-8-45)=
### 1.8.45 fix: fix calendar.json

1. 新增 calendar.json 2023 日历数据

(v1-8-44)=
### 1.8.44 fix: fix stock_info_bj_name_code interface

1. 修复 stock_info_bj_name_code 接口

(v1-8-43)=
### 1.8.43 add: add stock_ebs_lg interface

1. 新增 stock_ebs_lg 接口

(v1-8-42)=
### 1.8.42 add: add get_gfex_daily interface

1. 新增 get_gfex_daily 接口，获取广期所的量价数据

(v1-8-41)=
### 1.8.41 add: add futures_index_ccidx interface

1. 新增 futures_index_ccidx 接口

(v1-8-40)=
### 1.8.40 add: add fund_balance_position_lg interface

1. 新增 fund_balance_position_lg 接口

(v1-8-39)=
### 1.8.39 add: add stock_board_change_em interface

1. 新增 stock_board_change_em 接口

(v1-8-38)=
### 1.8.38 fix: fix macro_cons_gold interface

1. 修复 macro_cons_gold 接口

(v1-8-37)=
### 1.8.37 add: add fund_stock_position_lg interface

1. 新增 fund_stock_position_lg 接口

(v1-8-36)=
### 1.8.36 add: add stock_a_congestion_lg interface

1. 新增 stock_a_congestion_lg 接口

(v1-8-35)=
### 1.8.35 add: add stock_hk_gxl_lg interface

1. 新增 stock_hk_gxl_lg 接口

(v1-8-34)=
### 1.8.34 add: add stock_a_gxl_lg interface

1. 新增 stock_a_gxl_lg 接口

(v1-8-33)=
### 1.8.33 fix: fix stock_hot_rank_em interface

1. 修复 stock_hot_rank_em 接口

(v1-8-32)=
### 1.8.32 fix: fix js_news interface

1. 修复 js_news 接口

(v1-8-31)=
### 1.8.31 fix: fix get_dce_daily interface

1. 修复 get_dce_daily 接口

(v1-8-30)=
### 1.8.30 fix: fix index_value_name_funddb interface

1. 修复 index_value_name_funddb 接口

(v1-8-29)=
### 1.8.29 fix: fix baidu_search_index interface

1. 修复 baidu_search_index 接口
2. 修复 baidu_info_index 接口
3. 修复 baidu_media_index 接口

(v1-8-28)=
### 1.8.28 fix: fix fund_fh_rank_em interface

1. 修复 fund_fh_rank_em 接口

(v1-8-27)=
### 1.8.27 fix: fix fund_cf_em interface

1. 修复 fund_cf_em 接口

(v1-8-26)=
### 1.8.26 fix: fix bond_china_close_return_map interface

1. 修复 bond_china_close_return_map 接口

(v1-8-25)=
### 1.8.25 fix: fix stock_circulate_stock_holder interface

1. 修复 stock_circulate_stock_holder 接口

(v1-8-24)=
### 1.8.24 fix: fix stock_ipo_benefit_ths interface

1. 修复 stock_ipo_benefit_ths 接口

(v1-8-23)=
### 1.8.23 add: add stock_restricted_release_summary_em interface

1. 新增 stock_restricted_release_summary_em 接口
2. 新增 stock_restricted_release_detail_em 接口
3. 新增 stock_restricted_release_queue_em 接口
4. 新增 stock_restricted_release_stockholder_em 接口
5. 修复 stock_restricted_release_queue_sina 接口

(v1-8-22)=
### 1.8.22 fix: fix stock_margin_detail_szse interface

1. 修复 stock_margin_detail_szse 接口

(v1-8-21)=
### 1.8.21 fix: fix stock_board_concept_hist_em interface

1. 修复 stock_board_concept_hist_em 接口

(v1-8-20)=
### 1.8.20 fix: fix stock_board_concept_hist_em interface

1. 修复 stock_board_concept_hist_em 接口

(v1-8-19)=
### 1.8.19 fix: fix stock_balance_sheet_by_yearly_em interface

1. 修复 stock_balance_sheet_by_yearly_em 接口

(v1-8-18)=
### 1.8.18 add: add stock_hsgt_fund_flow_summary_em interface

1. 新增 stock_hsgt_fund_flow_summary_em 接口

(v1-8-17)=
### 1.8.17 fix: fix macro_china_fdi interface

1. 修复 macro_china_fdi 接口

(v1-8-16)=
### 1.8.16 fix: fix macro_china_swap_rate interface

1. 修复 macro_china_swap_rate 接口

(v1-8-15)=
### 1.8.15 fix: fix stock_price_js interface

1. 修复 stock_price_js 接口

(v1-8-14)=
### 1.8.14 add: add stock_board_industry_summary_ths interface

1. 新增 stock_board_industry_summary_ths 接口

(v1-8-13)=
### 1.8.13 fix: fix macro_china_new_house_price interface

1. 修复 macro_china_new_house_price 接口
2. 修复 macro_china_enterprise_boom_index 接口
3. 修复 macro_china_national_tax_receipts 接口

(v1-8-12)=
### 1.8.12 fix: fix stock_yjyg_em interface

1. 修复 stock_yjyg_em 接口

(v1-8-11)=
### 1.8.11 fix: fix macro_china_ppi interface

1. 修复 macro_china_ppi 接口
2. 修复 macro_china_pmi 接口

(v1-8-10)=
### 1.8.10 fix: fix stock_a_all_pb interface

1. 修复 stock_a_all_pb 接口
2. 修复 macro_china_cpi 接口

(v1-8-9)=
### 1.8.9 fix: fix stock_a_ttm_lyr interface

1. 修复 stock_a_ttm_lyr 接口

(v1-8-8)=
### 1.8.8 fix: fix macro_china_gdp interface

1. 修复 macro_china_gdp 接口

(v1-8-7)=
### 1.8.7 fix: fix stock_a_below_net_asset_statistics interface

1. 修复 stock_a_below_net_asset_statistics 接口

(v1-8-6)=
### 1.8.6 fix: fix stock_market_activity_legu interface

1. 修复 stock_market_activity_legu 接口

(v1-8-5)=
### 1.8.5 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口

(v1-8-4)=
### 1.8.4 fix: fix macro_china_hgjck interface

1. 修复 macro_china_hgjck 接口

(v1-8-3)=
### 1.8.3 fix: fix stock_pg_em interface

1. 修复 stock_pg_em 接口
2. 修复 stock_qbzf_em 接口

(v1-8-2)=
### 1.8.2 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口

(v1-8-1)=
### 1.8.1 fix: fix stock_dxsyl_em interface

1. 修复 stock_dxsyl_em 接口
2. 修复 macro_china_qyspjg 接口

## 1.7.x

(v1-7-99)=
### 1.7.99 fix: fix stock_lhb_detail_daily_sina interface

1. 修复 stock_lhb_detail_daily_sina 接口
2. 修复 stock_lhb_ggtj_sina 接口
3. 修复 stock_lhb_yytj_sina 接口
4. 修复 stock_lhb_jgzz_sina 接口
5. 修复 stock_lhb_jgmx_sina 接口

(v1-7-98)=
### 1.7.98 add: add stock_zh_a_gdhs interface

1. 修复 stock_zh_a_gdhs 接口

(v1-7-97)=
### 1.7.97 add: add index_hog_spot_price interface

1. 新增 index_hog_spot_price 接口

(v1-7-96)=
### 1.7.96 fix: fix futures_hog_info interface

1. 修复 futures_hog_info 接口

(v1-7-95)=
### 1.7.95 fix: fix spot_golden_benchmark_sge interface

1. 修复 spot_golden_benchmark_sge 接口

(v1-7-94)=
### 1.7.94 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口

(v1-7-93)=
### 1.7.93 fix: fix sw_index_third_cons interface

1. 修复 sw_index_third_cons 接口

(v1-7-92)=
### 1.7.92 fix: fix fund_portfolio_hold_em interface

1. 修复 fund_portfolio_hold_em 接口

(v1-7-91)=
### 1.7.91 fix: fix futures_price_index_nh interface

1. 修复 futures_price_index_nh 接口时区对齐问题

(v1-7-90)=
### 1.7.90 fix: fix stock_yjbb_em interface

1. 修复 stock_yjbb_em 接口

(v1-7-89)=
### 1.7.89 fix: fix stock_zh_index_daily_tx interface

1. 修复 stock_zh_index_daily_tx 接口的索引问题

(v1-7-88)=
### 1.7.88 fix: fix stock_news_em interface

1. 修复 stock_news_em 接口

(v1-7-87)=
### 1.7.87 fix: fix macro_uk interface

1. 修复 macro_uk 所有接口

(v1-7-86)=
### 1.7.86 fix: fix bond_info_cm interface

1. 修复 bond_info_cm 接口

(v1-7-85)=
### 1.7.85 fix: fix stock_board_industry_hist_em interface

1. 修复 stock_board_industry_hist_em 接口

(v1-7-84)=
### 1.7.84 add: add bond_info_cm interface

1. 新增 bond_info_cm 接口
2. 新增 bond_info_detail_cm_df 接口

(v1-7-83)=
### 1.7.83 fix: fix macro_japan interface

1. 修复 macro_japan 相关接口

(v1-7-82)=
### 1.7.82 fix: fix index_analysis_daily_sw interface

1. 重命名 index_analysis_sw 为 index_analysis_daily_sw 接口
2. 新增 index_analysis_weekly_sw 接口
3. 新增 index_analysis_monthly_sw 接口
4. 新增 index_analysis_week_month_sw 接口

(v1-7-81)=
### 1.7.81 fix: fix macro_swiss_svme interface

1. 修复 macro_swiss_svme 接口

(v1-7-80)=
### 1.7.80 fix: fix stock_a_below_net_asset_statistics interface

1. 修复 stock_a_below_net_asset_statistics 接口

(v1-7-79)=
### 1.7.79 fix: fix macro_germany interface

1. 修复 macro_germany 所有接口

(v1-7-78)=
### 1.7.78 add: add index_analysis_sw interface

1. 新增 index_analysis_sw 接口

(v1-7-77)=
### 1.7.77 fix: fix index_value_hist_funddb interface

1. 修复 index_value_hist_funddb 接口

(v1-7-76)=
### 1.7.76 fix: fix macro_euro_gdp_yoy interface

1. 修复 macro_euro_gdp_yoy 接口

(v1-7-75)=
### 1.7.75 add: add index_component_sw interface

1. 新增 index_component_sw 接口

(v1-7-74)=
### 1.7.74 fix: fix futures_news_baidu interface

1. 修复 futures_news_baidu 接口

(v1-7-73)=
### 1.7.73 fix: fix stock_zh_index_daily_tx interface

1. 修复 stock_zh_index_daily_tx 接口

(v1-7-72)=
### 1.7.72 add: add index_min_sw interface

1. 新增 index_min_sw 接口

(v1-7-71)=
### 1.7.71 add: add support for Python 3.11

1. 增加对 Python 3.11 的支持

(v1-7-70)=
### 1.7.70 fix: fix index_hist_sw interface

1. 修复 index_hist_sw 接口

(v1-7-69)=
### 1.7.69 add: add index_hist_sw interface

1. 新增 index_hist_sw 接口

(v1-7-68)=
### 1.7.68 fix: fix hurun_rank interface

1. 修复 hurun_rank 接口

(v1-7-67)=
### 1.7.67 fix: fix xincaifu_rank interface

1. 修复 xincaifu_rank 接口

(v1-7-66)=
### 1.7.66 add: add index_realtime_sw interface

1. 新增 index_realtime_sw 接口

(v1-7-65)=
### 1.7.65 fix: fix futures_rule interface

1. 修复 futures_rule 接口

(v1-7-64)=
### 1.7.64 add: add option_50etf_min_qvix interface

1. 新增 option_50etf_min_qvix 接口

(v1-7-63)=
### 1.7.63 add: add option_300etf_min_qvix interface

1. 新增 option_300etf_min_qvix 接口

(v1-7-62)=
### 1.7.62 add: add option_300etf_qvix interface

1. 新增 option_300etf_qvix 接口

(v1-7-61)=
### 1.7.61 add: add option_50etf_qvix interface

1. 新增 option_50etf_qvix 接口

(v1-7-60)=
### 1.7.60 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口

(v1-7-59)=
### 1.7.59 fix: fix stock_a_high_low_statistics interface

1. 修复 stock_a_high_low_statistics 接口

(v1-7-58)=
### 1.7.58 fix: fix bond_cb_redeem_jsl interface

1. 修复 bond_cb_redeem_jsl 接口

(v1-7-57)=
### 1.7.57 fix: fix stock_a_high_low_statistics interface

1. 修复 stock_a_high_low_statistics 接口

(v1-7-56)=
### 1.7.56 fix: fix stock_buffett_index_lg interface

1. 修复 stock_buffett_index_lg 接口

(v1-7-55)=
### 1.7.55 add: add fx_quote_baidu interface

1. 新增 fx_quote_baidu 接口

(v1-7-54)=
### 1.7.54 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口

(v1-7-53)=
### 1.7.53 add: add stock_buffett_index_lg interface

1. 新增 stock_buffett_index_lg 接口

(v1-7-52)=
### 1.7.52 fix: fix stock_sse_summary interface

1. 修复 stock_sse_summary 接口的字段对齐问题

(v1-7-51)=
### 1.7.51 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口

(v1-7-50)=
### 1.7.50 add: add stock_hot_search_baidu interface

1. 新增 stock_hot_search_baidu 接口，获取百度热搜股票的数据

(v1-7-49)=
### 1.7.49 add: add futures_news_baidu interface

1. 新增 futures_news_baidu 接口，获取百度股市通中期货相关新闻数据

(v1-7-48)=
### 1.7.48 add: add stock_zh_vote_baidu interface

1. 新增 stock_zh_vote_baidu 接口

(v1-7-47)=
### 1.7.47 add: add stock_zh_valuation_baidu interface

1. 新增 stock_zh_valuation_baidu 接口

(v1-7-46)=
### 1.7.46 fix: fix stock_hk_valuation_baidu interface

1. 修复 stock_hk_valuation_baidu 接口

(v1-7-45)=
### 1.7.45 add: add stock_hk_valuation_baidu interface

1. 新增 stock_hk_valuation_baidu 接口

(v1-7-44)=
### 1.7.44 add: add stock_allotment_cninfo interface

1. 新增 stock_allotment_cninfo 接口

(v1-7-43)=
### 1.7.43 fix: fix stock_a_all_pb interface

1. 修复 stock_a_all_pb 接口

(v1-7-42)=
### 1.7.42 add: add stock_sgt_reference_exchange_rate_szse interface

1. 新增 stock_sgt_reference_exchange_rate_szse 接口

(v1-7-41)=
### 1.7.41 add: add stock_sgt_reference_exchange_rate_sse interface

1. 新增 stock_sgt_reference_exchange_rate_sse 接口

(v1-7-40)=
### 1.7.40 add: add stock_sgt_settlement_exchange_rate_sse interface

1. 新增 stock_sgt_settlement_exchange_rate_sse 接口

(v1-7-39)=
### 1.7.39 add: add stock_sgt_settlement_exchange_rate_szse interface

1. 新增 stock_sgt_settlement_exchange_rate_szse 接口

(v1-7-38)=
### 1.7.38 add: add sw_index_second_info interface

1. 新增 sw_index_second_info 接口

(v1-7-37)=
### 1.7.37 add: add sw_index_first_info interface

1. 新增 sw_index_first_info 接口

(v1-7-36)=
### 1.7.36 fix: fix rename branch master to main

1. 将项目的 master 分支重命名为 main

(v1-7-35)=
### 1.7.35 fix: fix stock_market_fund_flow interface

1. 修复 stock_market_fund_flow 接口，规范数据输出格式

(v1-7-34)=
### 1.7.34 fix: fix bond_cb_jsl interface

1. 修复 bond_cb_jsl 接口，统一字段

(v1-7-33)=
### 1.7.33 fix: fix stock_zh_ah_daily interface

1. 修复 stock_zh_ah_daily 接口，调整输出的格式

(v1-7-32)=
### 1.7.32 fix: fix stock_a_ttm_lyr interface

1. 修复 stock_a_ttm_lyr 接口

(v1-7-31)=
### 1.7.31 fix: fix stock_a_lg_indicator interface

1. 修复 stock_a_lg_indicator 接口，调整输出的格式

(v1-7-30)=
### 1.7.30 fix: fix bond_cb_index_jsl interface

1. 修复 bond_cb_index_jsl 接口

(v1-7-29)=
### 1.7.29 fix: fix stock_us_daily interface

1. 修复 stock_us_daily 接口，去除索引

(v1-7-28)=
### 1.7.28 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口

(v1-7-27)=
### 1.7.27 fix: fix stock_qsjy_em interface

1. 修复 stock_qsjy_em 接口

(v1-7-26)=
### 1.7.26 add: add bond_new_composite_index_cbond interface

1. 新增 bond_new_composite_index_cbond 接口

(v1-7-25)=
### 1.7.25 add: add news_trade_notify_dividend_baidu interface

1. 新增 news_trade_notify_dividend_baidu 接口

(v1-7-24)=
### 1.7.24 fix: fix amac_manager_classify_info interface

1. 修复 amac_manager_classify_info 接口，增加输出字段及规范输出字段格式

(v1-7-23)=
### 1.7.23 fix: fix rename futures_pig_info and futures_pig_rank interface

1. 修复 futures_pig_info 重命名为 futures_hog_info
2. 修复 futures_pig_rank 重命名为 futures_hog_info

(v1-7-22)=
### 1.7.22 add: add index_investing_global_area_index_name_url interface

1. 新增 index_investing_global_area_index_name_url 接口

(v1-7-21)=
### 1.7.21 fix: fix futures_hog_info interface

1. 修复 futures_hog_info 接口，同意目标网站地址

(v1-7-20)=
### 1.7.20 fix: fix crypto_js_spot interface

1. 修复 crypto_js_spot 接口

(v1-7-19)=
### 1.7.19 fix: fix index_value_name_funddb interface

1. 修复 index_value_name_funddb 接口，新增字段及文档说明

(v1-7-18)=
### 1.7.18 fix: fix stock_lhb_jgmmtj_em interface

1. 修复 stock_lhb_jgmmtj_em 接口

(v1-7-17)=
### 1.7.17 fix: fix bond_cb_jsl interface

1. 修复 bond_cb_jsl 接口

(v1-7-16)=
### 1.7.16 fix: fix crypto_js_spot interface

1. 修复 crypto_js_spot 接口

(v1-7-15)=
### 1.7.15 fix: fix news_economic_baidu interface

1. 修复 news_economic_baidu 接口

(v1-7-14)=
### 1.7.14 fix: fix covid_19_risk_area interface

1. 修复 covid_19_risk_area 接口

(v1-7-13)=
### 1.7.13 fix: fix stock_balance_sheet_by_yearly_em interface

1. 修复 stock_balance_sheet_by_yearly_em 接口

(v1-7-12)=
### 1.7.12 fix: fix stock_repurchase_em interface

1. 修复 stock_repurchase_em 接口

(v1-7-11)=
### 1.7.11 fix: fix bond_cash_summary_sse interface

1. 修复 bond_cash_summary_sse 接口

(v1-7-10)=
### 1.7.10 fix: fix option_czce_daily interface

1. 修复 option_czce_daily 接口，增加花生期权和菜籽油期权的支持

(v1-7-9)=
### 1.7.9 add: add index_market_representation_hist_sw interface

1. 新增 index_market_representation_hist_sw 接口

(v1-7-8)=
### 1.7.8 add: add index_style_index_hist_sw interface

1. 新增 index_style_index_hist_sw 接口

(v1-7-7)=
### 1.7.7 add: add index_level_one_hist_sw interface

1. 新增 index_level_one_hist_sw 接口

(v1-7-6)=
### 1.7.6 fix: fix covid_19_risk_area interface

1. 修复 covid_19_risk_area 接口

(v1-7-5)=
### 1.7.5 fix: fix fund_fh_em interface

1. 修复 fund_fh_em 接口

(v1-7-4)=
### 1.7.4 fix: fix stock_analyst_rank_em interface

1. 修复 stock_analyst_rank_em 接口，规范输出格式

(v1-7-3)=
### 1.7.3 fix: fix stock_profit_sheet_by_report_em interface

1. 修复 stock_profit_sheet_by_report_em 接口

(v1-7-2)=
### 1.7.2 fix: fix futures_egg_price_yearly interface

1. 修复 futures_egg_price_yearly 接口
2. 修复 futures_egg_price 接口
3. 修复 futures_egg_price_area 接口

(v1-7-1)=
### 1.7.1 fix: fix fund_etf_fund_info_em interface

1. 修复 fund_etf_fund_info_em 接口，提高访问速度并规范输出格式

## 1.6.x

(v1-6-99)=
### 1.6.99 fix: fix macro_china_fx_gold interface

1. 修复 macro_china_fx_gold 接口

(v1-6-98)=
### 1.6.98 fix: fix macro_china_real_estate interface

1. 修复 macro_china_real_estate 接口

(v1-6-97)=
### 1.6.97 fix: fix macro_china_real_estate interface

1. 修复 macro_china_real_estate 接口

(v1-6-96)=
### 1.6.96 fix: fix macro_china_bond_public interface

1. 修复 macro_china_bond_public 接口

(v1-6-95)=
### 1.6.95 fix: fix energy_oil_detail interface

1. 修复 energy_oil_detail 接口

(v1-6-94)=
### 1.6.94 fix: fix macro_china_hk_market_info interface

1. 修复 macro_china_hk_market_info 接口，规范数据输出格式

(v1-6-93)=
### 1.6.93 fix: fix index_vix interface

1. 修复 index_vix 接口

(v1-6-92)=
### 1.6.92 fix: fix hurun_rank interface

1. 修复 hurun_rank 接口
2. 修复 death_company 接口
3. 修复 nicorn_company 接口
4. 修复 maxima_company 接口

(v1-6-91)=
### 1.6.91 fix: fix forbes_rank interface

1. 修复 forbes_rank 接口，取消证书验证

(v1-6-90)=
### 1.6.90 fix: fix macro_china_cpi_yearly interface

1. 修复 macro_china_cpi_yearly 接口，规范输出格式

(v1-6-89)=
### 1.6.89 fix: fix stock_board_concept_name_ths interface

1. 修复 stock_board_concept_name_ths 接口，增加字段说明

(v1-6-88)=
### 1.6.88 fix: fix option_cffex_zz1000_spot_sina interface

1. 修复 option_cffex_zz1000_spot_sina 接口，规范输出数据格式

(v1-6-87)=
### 1.6.87 fix: fix stock_ggcg_em interface

1. 修复 stock_ggcg_em 接口，增加 symbol 字段

(v1-6-86)=
### 1.6.86 fix: fix stock_gpzy_distribute_statistics_bank_em interface

1. 修复 stock_gpzy_distribute_statistics_bank_em 接口，更新接口及文档
2. 修复 stock_gpzy_distribute_statistics_company_em 接口，更新接口及文档

(v1-6-85)=
### 1.6.85 fix: fix option_finance_board interface

1. 修复 option_finance_board 接口，新增对中证1000股指期权的支持

(v1-6-84)=
### 1.6.84 fix: fix stock_zt_pool_em interface

1. 修复 stock_zt_pool_em 接口

(v1-6-83)=
### 1.6.83 fix: fix option_dce_daily interface

1. 修复 option_dce_daily 接口，新增黄大豆1号，黄大豆2号，豆油等期权等支持

(v1-6-82)=
### 1.6.82 fix: fix option_cffex_hs300_spot_sina interface

1. 修复 option_cffex_hs300_spot_sina 接口，对字段做异常处理

(v1-6-81)=
### 1.6.81 fix: fix currency_hist interface

1. 修复 currency_hist 接口，同时修改该函数的参数及输出字段

(v1-6-80)=
### 1.6.80 fix: fix index_investing_global interface

1. 修复 index_investing_global 接口，同时修改该函数的参数及输出字段

(v1-6-79)=
### 1.6.79 fix: fix fund_rating_all interface

1. 修复 fund_rating_all 接口，字段与目标网站对齐

(v1-6-78)=
### 1.6.78 fix: fix stock_telegraph_cls interface

1. 移除 pycryptodomex 依赖
2. 移除冗余代码

(v1-6-77)=
### 1.6.77 fix: fix stock_telegraph_cls interface

1. 修复 stock_telegraph_cls 接口

(v1-6-76)=
### 1.6.76 add: add pycryptodomex library

1. 新增 pycryptodomex 依赖库支持

(v1-6-75)=
### 1.6.75 add: add option_cffex_zz1000_spot_sina interface

1. 新增 option_cffex_zz1000_spot_sina 接口
2. 将 stock_technology_ths.py 中所有接口 append 方法移除

(v1-6-74)=
### 1.6.74 add: add option_cffex_zz1000_list_sina interface

1. 新增 option_cffex_zz1000_list_sina 接口
2. 新增 option_cffex_zz1000_spot_sina 接口
3. 新增 option_cffex_zz1000_daily_sina 接口

(v1-6-73)=
### 1.6.73 fix: fix macro_china_rmb interface

1. 修复 macro_china_rmb 接口，规范输出的格式

(v1-6-72)=
### 1.6.72 add: add futures_news_shmet interface

1. 新增 futures_news_shmet 接口，获取期货资讯数据

(v1-6-71)=
### 1.6.71 fix: fix bond_zh_hs_cov_pre_min interface

1. 修复 bond_zh_hs_cov_pre_min 接口

(v1-6-70)=
### 1.6.70 add: add bond_zh_hs_cov_pre_min interface

1. 新增 bond_zh_hs_cov_pre_min 接口，获取可转债的盘前分时数据

(v1-6-69)=
### 1.6.69 add: add fund_info_index_em interface

1. 新增 fund_info_index_em 接口，获取指数型基金的基本信息

(v1-6-68)=
### 1.6.68 fix: fix stock_zh_a_minute interface

1. 修复 stock_zh_a_minute 接口

(v1-6-67)=
### 1.6.67 fix: fix stock_zh_a_alerts_cls interface

1. 修复 stock_zh_a_alerts_cls 接口，增加移除警告信息

(v1-6-66)=
### 1.6.66 fix: fix stock_balance_sheet_by_report_em interface

1. 修复 stock_balance_sheet_by_report_em 接口，新增公司类型判断

(v1-6-65)=
### 1.6.65 fix: fix bond_cb_redeem_jsl interface

1. 修复 bond_cb_redeem_jsl 接口，新增字段

(v1-6-64)=
### 1.6.64 fix: fix index_investing_global interface

1. 修复 index_investing_global 接口的参数及文档说明

(v1-6-63)=
### 1.6.63 fix: fix fund_portfolio_em and futures_roll_yield interface

1. 修复 fund_portfolio_em 和 futures_roll_yield 文件中的 pandas.DataFrame.append 问题

(v1-6-62)=
### 1.6.62 fix: fix futures_zh_spot interface

1. 修复 futures_zh_spot 接口

(v1-6-61)=
### 1.6.61 fix: fix futures_shfe_warehouse_receipt interface

1. 修复 futures_shfe_warehouse_receipt 接口，在 20140519 分开处理

(v1-6-60)=
### 1.6.60 add: add stock_telegraph_cls interface

1. 新增 stock_telegraph_cls 接口

(v1-6-59)=
### 1.6.59 add: add stock_industry_change_cninfo interface

1. 新增 stock_industry_change_cninfo 接口

(v1-6-58)=
### 1.6.58 fix: fix stock_gdfx_holding_analyse_em interface

1. 修复 stock_gdfx_holding_analyse_em 接口

(v1-6-57)=
### 1.6.57 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口

(v1-6-56)=
### 1.6.56 fix: fix index_zh_a_hist interface

1. 修复 index_zh_a_hist 接口

(v1-6-55)=
### 1.6.55 fix: fix stock_gdfx_free_holding_analyse_em interface

1. 修复 stock_gdfx_free_holding_analyse_em 接口

(v1-6-54)=
### 1.6.54 fix: fix stock_hsgt_hold_stock_em interface

1. 修复 stock_hsgt_hold_stock_em 接口

(v1-6-53)=
### 1.6.53 fix: fix fx_spot_quote interface

1. 修复 fx_spot_quote 接口

(v1-6-52)=
### 1.6.52 fix: fix index_zh_a_hist interface

1. 修复 index_zh_a_hist 接口，增加更多指数支持

(v1-6-51)=
### 1.6.51 fix: fix stock_analyst_detail_em interface

1. 修复 stock_analyst_detail_em 接口，处理空数据情况

(v1-6-50)=
### 1.6.50 add: add stock_industry_category_cninfo interface

1. 新增 stock_industry_category_cninfo 接口
2. 新增 stock_industry_change_cninfo 接口
3. 新增 stock_share_change_cninfo 接口
4. 新增 stock_classify_sina 接口

(v1-6-49)=
### 1.6.49 fix: fix stock_zh_a_alerts_cls interface

1. 修复 stock_zh_a_alerts_cls 接口

(v1-6-48)=
### 1.6.48 fix: fix stock_report_disclosure interface

1. 修复 stock_report_disclosure 接口，添加北交所的数据

(v1-6-47)=
### 1.6.47 fix: fix stock_zh_a_minute interface

1. 修复 stock_zh_a_minute 接口

(v1-6-46)=
### 1.6.46 fix: fix fund_open_fund_info_em interface

1. 修复 fund_open_fund_info_em 接口

(v1-6-45)=
### 1.6.45 fix: fix stock_zh_index_hist_csindex interface

1. 修复 stock_zh_index_hist_csindex 接口

(v1-6-44)=
### 1.6.44 fix: fix futures_inventory_em interface

1. 修复 futures_inventory_em 接口

(v1-6-43)=
### 1.6.43 fix: fix futures_inventory_99 interface

1. 修复 futures_inventory_99 接口

(v1-6-42)=
### 1.6.42 fix: fix stock_balance_sheet_by_yearly_em interface

1. 修复 stock_balance_sheet_by_report_em 接口
2. 修复 stock_balance_sheet_by_yearly_em 接口
3. 修复 stock_profit_sheet_by_report_em 接口
4. 修复 stock_profit_sheet_by_yearly_em 接口
5. 修复 stock_profit_sheet_by_quarterly_em 接口
6. 修复 stock_cash_flow_sheet_by_report_em 接口
7. 修复 stock_cash_flow_sheet_by_yearly_em 接口
8. 修复 stock_cash_flow_sheet_by_quarterly_em 接口

(v1-6-41)=
### 1.6.41 add: add futures_inventory_99 interface

1. 新增 futures_inventory_99 接口，获取大宗商品库存数据

(v1-6-40)=
### 1.6.40 add: add stock_mda_ym interface

1. 新增 stock_mda_ym 接口，获取管理层讨论与分析数据

(v1-6-39)=
### 1.6.39 fix: fix futures_symbol_mark interface

1. 修复 futures_symbol_mark 接口编码问题

(v1-6-38)=
### 1.6.38 add: add stock_zygc_ym interface

1. 新增 stock_zygc_ym 接口，获取股票的主营构成数据

(v1-6-37)=
### 1.6.37 fix: remove futures_inventory_99 interface

1. 移除 futures_inventory_99 接口

(v1-6-36)=
### 1.6.36 fix: fix option_finance_board interface

1. 修复 option_finance_board 接口

(v1-6-35)=
### 1.6.35 fix: fix stock_zh_index_hist_csindex interface

1. 修复 stock_zh_index_hist_csindex 接口

(v1-6-34)=
### 1.6.34 fix: fix fx_spot_quote interface

1. 修复 fx_spot_quote 接口，输出字段
2. 修复 fx_swap_quote 接口，输出字段
3. 修复 fx_pair_quote 接口，输出字段

(v1-6-33)=
### 1.6.33 fix: fix stock_report_fund_hold_detail interface

1. 修复 stock_report_fund_hold_detail 接口

(v1-6-32)=
### 1.6.32 fix: fix get_czce_daily interface

1. 修复 get_czce_daily 接口，获取 2010 年数据

(v1-6-31)=
### 1.6.31 fix: fix stock_gdfx_free_holding_detail_em interface

1. 修复 stock_gdfx_free_holding_detail_em 接口，规范输出字段

(v1-6-30)=
### 1.6.30 fix: fix stock_info_a_code_name interface

1. 修复 stock_info_a_code_name 接口，增加缓存

(v1-6-29)=
### 1.6.29 fix: fix stock_board_industry_name_em interface

1. 修复 stock_board_industry_name_em 接口，输出字段容错处理

(v1-6-28)=
### 1.6.28 add: add currency_boc_safe interface

1. 新增 currency_boc_safe 接口，获取人民币汇率中间价数据

(v1-6-27)=
### 1.6.27 fix: fix currency_boc_sina interface

1. 修复 currency_boc_sina 接口，输出结果按时间排序

(v1-6-26)=
### 1.6.26 fix: fix bond_cb_index_jsl interface

1. 修复 bond_cb_index_jsl 接口，对于 script 使用 string 适配 Linux 及 MacOS

(v1-6-25)=
### 1.6.25 fix: fix bond_cb_index_jsl interface

1. 修复 bond_cb_index_jsl 接口，去除 lxml 解析器

(v1-6-24)=
### 1.6.24 fix: fix bond_cb_index_jsl interface

1. 修复 bond_cb_index_jsl 接口，使用 ast.eval 替换

(v1-6-23)=
### 1.6.23 fix: fix bond_cb_index_jsl interface

1. 修复 bond_cb_index_jsl 接口，适配 Linux 及 MacOS

(v1-6-22)=
### 1.6.22 add: add stock_kc_a_spot_em interface

1. 新增 stock_kc_a_spot_em 接口，获取科创板行情

(v1-6-21)=
### 1.6.21 fix: fix baidu_search_index interface

1. 修复 baidu_search_index 接口
2. 修复 baidu_info_index 接口
3. 修复 baidu_media_index 接口

(v1-6-20)=
### 1.6.20 fix: fix stock_board_industry_name_em and code_id_map_em interface

1. 修复 stock_board_industry_name_em 接口，字段容错处理
2. 修复 code_id_map_em 接口，股票超过 5000 只处理

(v1-6-19)=
### 1.6.19 fix: fix stock_comment_detail_zlkp_jgcyd_em interface

1. 修复 stock_comment_detail_zlkp_jgcyd_em 接口

(v1-6-18)=
### 1.6.18 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口，增加股票获取的数量，目前已经超过 5000 只

(v1-6-17)=
### 1.6.17 fix: fix stock_new_a_spot_em interface

1. 修复 stock_new_a_spot_em 接口上市日期字段

(v1-6-16)=
### 1.6.16 fix: fix baidu_search_index interface

1. 修复 baidu_search_index 接口，对该接口增加 text 字段

(v1-6-15)=
### 1.6.15 fix: fix bond_zh_cov_info interface

1. 修复 bond_zh_cov_info 接口，修改接口参数及返回数据

(v1-6-14)=
### 1.6.14 fix: fix stock_hsgt_board_rank_em interface

1. 修复 stock_hsgt_board_rank_em 接口，字段调整

(v1-6-13)=
### 1.6.13 add: add stock_new_a_spot_em interface

1. 新增 stock_new_a_spot_em 接口，获取新股行情数据

(v1-6-12)=
### 1.6.12 add: add stock_bj_a_spot_em interface

1. 新增 stock_bj_a_spot_em 接口，获取北交所 A 股行情数据

(v1-6-11)=
### 1.6.11 add: add stock_sz_a_spot_em interface

1. 新增 stock_sz_a_spot_em 接口，获取深证 A 股行情数据

(v1-6-10)=
### 1.6.10 add: add stock_sh_a_spot_em interface

1. 新增 stock_sh_a_spot_em 接口，获取上证 A 股行情数据

(v1-6-9)=
### 1.6.9 fix: fix stock_zh_a_spot_em interface

1. 修复 stock_zh_a_spot_em 接口，新增多个字段

(v1-6-8)=
### 1.6.8 fix: fix futures_zh_spot interface

1. 修复 futures_zh_spot 接口

(v1-6-7)=
### 1.6.7 add: add futures_zh_realtime interface

1. 新增 futures_zh_realtime 接口，获取期货的实时行情数据
2. 新增 futures_symbol_mark 接口，获取新浪期货的所有品种标识

(v1-6-6)=
### 1.6.6 fix: fix fund_etf_hist_sina interface

1. 修复 fund_etf_hist_sina 接口，规范输出数据类型

(v1-6-5)=
### 1.6.5 fix: fix stock_board_cons_ths interface

1. 修复 stock_board_cons_ths 接口，修复获取链接的逻辑
2. 给接口 stock_board_concept_name_ths 增加缓存功能

(v1-6-4)=
### 1.6.4 fix: fix stock_info_a_code_name interface

1. 修复 stock_info_a_code_name 接口，调整文档输出

(v1-6-3)=
### 1.6.3 fix: fix stock_info_a_code_name and stock_info_sh_delist interface

1. 修复 stock_info_a_code_name 接口，调整字段
2. 修复 stock_info_sh_delist 接口，调整字段

(v1-6-2)=
### 1.6.2 fix: fix macro_china_cpi interface

1. 修复 macro_china_cpi 接口，输出按日期排序

(v1-6-1)=
### 1.6.1 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口，字段对齐

## 1.5.x

(v1-5-99)=
### 1.5.99 fix: fix stock_zh_a_hist_163 interface

1. 修复 stock_zh_a_hist_163 接口，修改编码格式为 GBK 编码

(v1-5-98)=
### 1.5.98 fix: fix news_cctv interface

1. 修复 news_cctv 接口，适配 20220523 之后的新页面

(v1-5-97)=
### 1.5.97 fix: fix stock_zh_a_hist interface

1. 修复 stock_zh_a_hist 接口，除以日期设置的边界问题

(v1-5-96)=
### 1.5.96 fix: fix macro_bank_usa_interest_rate interface

1. 修复 macro_bank_usa_interest_rate 接口，规范输出数据格式且按时间排序

(v1-5-95)=
### 1.5.95 fix: fix stock_zh_a_hist_163 interface

1. 修复 stock_zh_a_hist_163 接口，增加编码支持

(v1-5-94)=
### 1.5.94 add: add bond_cb_redeem_jsl interface

1. 新增 bond_cb_redeem_jsl 接口，获取可转债强赎数据

(v1-5-93)=
### 1.5.93 fix: fix stock_zh_a_hist interface

1. 修复 stock_zh_a_hist 接口，对非交易日及停牌日期返回 pandas.DataFrame

(v1-5-92)=
### 1.5.92 fix: fix rate_interbank interface

1. 修复 rate_interbank 接口，修改函数签名及输出格式

(v1-5-91)=
### 1.5.91 add: add bond_cb_index_jsl interface

1. 新增 bond_cb_index_jsl 接口，获取集思录可转债等权指数数据

(v1-5-90)=
### 1.5.90 fix: fix macro_china_bond_public interface

1. 修复 macro_china_bond_public 接口

(v1-5-89)=
### 1.5.89 fix: fix stock_info_sh_name_code interface

1. 修复 stock_info_sh_name_code 接口

(v1-5-88)=
### 1.5.88 fix: fix stock_board_concept_name_ths interface

1. 修复 stock_board_concept_name_ths 接口，补充遗漏的概念板块

(v1-5-87)=
### 1.5.87 fix: fix stock_tfp_em interface

1. 修复 stock_tfp_em 接口

(v1-5-86)=
### 1.5.86 fix: fix stock_us_fundamental interface

1. 修复 stock_us_fundamental 接口的说明

(v1-5-85)=
### 1.5.85 fix: fix stock_zh_a_hist interface

1. 修复 stock_zh_a_hist 接口，直接返回指定时间段之间的数据

(v1-5-84)=
### 1.5.84 fix: fix stock_three_report_em interface

1. 修复 stock_balance_sheet_by_report_em 接口
2. 修复 stock_balance_sheet_by_yearly_em 接口
3. 修复 stock_profit_sheet_by_report_em 接口
4. 修复 stock_profit_sheet_by_yearly_em 接口
5. 修复 stock_profit_sheet_by_quarterly_em 接口
6. 修复 stock_cash_flow_sheet_by_report_em 接口
7. 修复 stock_cash_flow_sheet_by_yearly_em 接口

(v1-5-83)=
### 1.5.83 fix: fix energy_oil_hist, energy_oil_detail interface

1. 修复 energy_oil_hist 接口，按时间排序输出且规范数据输出格式
2. 修复 energy_oil_detail 接口，规范数据输出格式

(v1-5-82)=
### 1.5.82 add: add option_risk_indicator_sse interface

1. 新增 option_risk_indicator_sse 接口，获取上海证券交易所-产品-股票期权-期权风险指标数据

(v1-5-81)=
### 1.5.81 fix: fix macro_china_gdp_yearly interface

1. 修复 macro_china_gdp_yearly 接口，数据输出格式为 pandas.DataFrame

(v1-5-80)=
### 1.5.80 add: add stock_szse_sector_summary interface

1. 新增 stock_szse_sector_summary 接口，获取深证证券交易所-总貌-股票行业成交数据

(v1-5-79)=
### 1.5.79 add: add stock_szse_area_summary interface

1. 新增 stock_szse_area_summary 接口，获取深证证券交易所-总貌-地区交易排序数据

(v1-5-78)=
### 1.5.78 fix: fix stock_szse_summary interface

1. 修复 stock_szse_summary 接口

(v1-5-77)=
### 1.5.77 fix: fix remove numpy dependency

1. 移除 numpy 依赖

(v1-5-76)=
### 1.5.76 add: add news_report_time_baidu interface

1. 新增 news_report_time_baidu 接口，获取财报发行时间

(v1-5-75)=
### 1.5.75 fix: fix stock_financial_analysis_indicator interface

1. 修复 stock_financial_analysis_indicator 接口的日期字段

(v1-5-74)=
### 1.5.74 add: add news_trade_notify_suspend_baidu interface

1. 新增 news_trade_notify_suspend_baidu 接口，获取 A 股及港股停复牌数据

(v1-5-73)=
### 1.5.73 fix: fix stock_notice_report interface

1. 修复 stock_notice_report 接口，添加日期参数

(v1-5-72)=
### 1.5.72 add: add news_economic_baidu interface

1. 新增 news_economic_baidu 接口，获取全球宏观事件数据

(v1-5-71)=
### 1.5.71 fix: fix import path problem

1. 修复 covid 接口中的路径问题

(v1-5-70)=
### 1.5.70 fix: fix stock_zh_a_spot interface

1. 修复 stock_zh_a_spot 中 pandas.DataFrame.append 警告

(v1-5-69)=
### 1.5.69 fix: fix setup.py

1. 修复 setup.py 文件

(v1-5-68)=
### 1.5.68 fix: fix test function

1. 修复 test_zipfile_func 函数

(v1-5-67)=
### 1.5.67 add: add test function

1. 新增测试函数，用于测试数据文件的路径

(v1-5-66)=
### 1.5.66 fix: fix crypto_hist interface

1. 修复 crypto_hist 接口，将部分数据存放到 data 文件夹读取，以提高访问稳定性及速度

(v1-5-65)=
### 1.5.65 fix: fix stock_repurchase_em interface

1. 修复 stock_repurchase_em 接口，获取股票回购-股票回购数据

(v1-5-64)=
### 1.5.64 fix: fix stock_cash_flow_sheet_by_yearly_em interface

1. 修复 stock_cash_flow_sheet_by_yearly_em 接口，获取现金流量表-按年度接口

(v1-5-63)=
### 1.5.63 fix: fix import path problem

1. 修复 JS 文件及数据文件导入问题，方便在本地调试代码

(v1-5-62)=
### 1.5.62 add: add stock_cash_flow_sheet_by_quarterly_em interface

1. 新增 stock_cash_flow_sheet_by_quarterly_em 接口，获取现金流量表-按单季度数据

(v1-5-61)=
### 1.5.61 add: add stock_cash_flow_sheet_by_report_em interface

1. 新增 stock_cash_flow_sheet_by_report_em 接口，获取现金流量表-按报告期数据

(v1-5-60)=
### 1.5.60 fix: fix sw_index_second_spot interface

1. 修复 sw_index_second_spot 接口，更新接口提交采纳数

(v1-5-59)=
### 1.5.59 add: add stock_profit_sheet_by_yearly_em interface

1. 新增 stock_profit_sheet_by_yearly_em 接口，获取利润表-按年度数据

(v1-5-58)=
### 1.5.58 add: add stock_profit_sheet_by_quarterly_em interface

1. 新增 stock_profit_sheet_by_quarterly_em 接口，获取利润表-按单季度数据

(v1-5-57)=
### 1.5.57 add: add stock_profit_sheet_by_report_em interface

1. 新增 stock_profit_sheet_by_report_em 接口，获取利润表-报告期数据

(v1-5-56)=
### 1.5.56 add: add stock_balance_sheet_by_yearly_em interface

1. 新增 stock_balance_sheet_by_yearly_em 接口，获取利润表-按年度数据

(v1-5-55)=
### 1.5.55 add: add stock_balance_sheet_by_report_em interface

1. 新增 stock_balance_sheet_by_report_em 接口，获取资产负债表-按报告期数据

(v1-5-54)=
### 1.5.54 fix: fix stock_lrb_em interface

1. 修复 stock_lrb_em 接口

(v1-5-53)=
### 1.5.53 fix: fix stock_zcfz_em interface

1. 修复 stock_zcfz_em 接口，重命名该接口并规范数据输出格式
2. 修复 stock_lrb_em 接口，重命名该接口并规范数据输出格式
3. 修复 stock_xjll_em 接口，重命名该接口并规范数据输出格式

(v1-5-52)=
### 1.5.52 fix: fix stock_ggcg_em interface

1. 修复 stock_ggcg_em 接口，重命名该接口、修改为东财的最新接口并规范数据输出

(v1-5-51)=
### 1.5.51 fix: fix stock_zh_a_tick_163 interface

1. 修复 stock_zh_a_tick_163 接口，读取 Excel 文件

(v1-5-50)=
### 1.5.50 fix: fix covid_19_baidu interface

1. 修复 covid_19_baidu 接口中的国内分省份详情和城市详情

(v1-5-49)=
### 1.5.49 add: add stock_inner_trade_xq interface

1. 新增 stock_inner_trade_xq 接口，获取股票的内部交易数据

(v1-5-48)=
### 1.5.48 fix: fix futures_return_index_nh interface

1. 修复 futures_return_index_nh 接口，重命名接口及规范数据输出格式
2. 修复 futures_index_symbol_table_nh 接口，重名接口
3. 修复 futures_price_index_nh 接口，重名接口

(v1-5-47)=
### 1.5.47 fix: fix macro_china_lpr interface

1. 修复 macro_china_lpr 接口，规范数据的输出格式

(v1-5-46)=
### 1.5.46 fix: fix stock_yzxdr_em interface

1. 修复 stock_yzxdr_em 接口，对接口进行重命名

(v1-5-45)=
### 1.5.45 add: add stock_hot_deal_xq interface

1. 新增 stock_hot_deal_xq 接口，获取雪球-沪深股市-热度排行榜-分享交易排行榜数据

(v1-5-44)=
### 1.5.44 fix: fix futures_to_spot_czce interface

1. 修复 futures_to_spot_czce 接口，直接读取 Excel 文件并规范输出的字段类型
2. 修复 futures_delivery_czce 接口，直接读取 Excel 文件并规范输出的字段类型
3. 修复 futures_delivery_match_czce 接口，直接读取 Excel 文件并规范输出的字段类型

(v1-5-43)=
### 1.5.43 fix: fix stock_zt_pool_em interface

1. 修复 stock_zt_pool_em 接口，获取所有股票的数据

(v1-5-42)=
### 1.5.42 fix: fix stock_zt_pool_dtgc_em interface

1. 修复 stock_zt_pool_dtgc_em 接口，获取所有股票的数据

(v1-5-41)=
### 1.5.41 fix: fix stock_margin_underlying_info_szse interface

1. 修复 stock_margin_underlying_info_szse 接口，利用 pandas.concate 替换 pandas.DataFrame.append 方法

(v1-5-40)=
### 1.5.40 fix: fix js_news interface

1. 修复 js_news 接口，规范输出数据的格式

(v1-5-39)=
### 1.5.39 add: add stock_comment_detail_scrd_desire_daily_em interface

1. 新增 stock_comment_detail_scrd_desire_daily_em 接口，获取日度市场参与意愿数据数据

(v1-5-38)=
### 1.5.38 add: add stock_comment_detail_scrd_cost_em interface

1. 新增 stock_comment_detail_scrd_cost_em 接口，获取市场成本数据

(v1-5-37)=
### 1.5.37 add: add stock_comment_detail_scrd_desire_em interface

1. 新增 stock_comment_detail_scrd_desire_em 接口，获取市场参与意愿数据

(v1-5-36)=
### 1.5.36 add: add stock_comment_detail_scrd_focus_em interface

1. 新增 stock_comment_detail_scrd_focus_em 接口，获取用户关注指数数据

(v1-5-35)=
### 1.5.35 add: add stock_comment_detail_zhpj_lspf_em interface

1. 新增 stock_comment_detail_zhpj_lspf_em 接口，获取综合评价-历史评分数据

(v1-5-34)=
### 1.5.34 fix: fix stock_gpzy_industry_data_em interface

1. 修复 stock_gpzy_industry_data_em 接口，并重命名为 stock_gpzy_industry_data_em

(v1-5-33)=
### 1.5.33 fix: fix fund_fh_em interface

1. 修复 fund_fh_em, fund_cf_em 和 fund_fh_rank_em 接口

(v1-5-32)=
### 1.5.32 add: add stock_comment_detail_zlkp_jgcyd_em interface

1. 新增 stock_comment_detail_zlkp_jgcyd_em 接口

(v1-5-31)=
### 1.5.31 fix: fix stock_individual_info_em interface

1. 修复 stock_individual_info_em 接口

(v1-5-30)=
### 1.5.30 fix: fix hurun_rank interface

1. 修复 hurun_rank 接口，新增多个排行榜及统一数据输出格式

(v1-5-29)=
### 1.5.29 fix: fix index_zh_a_hist_min_em interface

1. 修复 index_zh_a_hist_min_em 接口，个别指数数据获取

(v1-5-28)=
### 1.5.28 fix: fix bond_zh_cov interface

1. 修复 bond_zh_cov 接口

(v1-5-27)=
### 1.5.27 fix: fix stock_comment_em interface

1. 修复 stock_comment_em 接口，补充字段跟网页数据源统一并新增`交易日`字段

(v1-5-26)=
### 1.5.26 fix: fix stock_comment_em interface

1. 修复 stock_comment_em 接口，将接口重命名为 stock_comment_em，修改字段名称和字段类型

(v1-5-25)=
### 1.5.25 fix: fix stock_analyst_rank_em and stock_analyst_detail_em interface

1. 修复 stock_analyst_rank_em 接口，将接口重命名为 stock_analyst_rank_em
2. 修复 stock_analyst_detail_em 接口，将接口重命名为 stock_analyst_detail_em

(v1-5-24)=
### 1.5.24 fix: fix stock_profit_forecast interface

1. 修复 stock_profit_forecast 接口，统一字段名称及类型

(v1-5-23)=
### 1.5.23 fix: fix stock_board_concept_name_em interface

1. 修复 stock_board_concept_name_em 接口，增加字段的容错

(v1-5-22)=
### 1.5.22 fix: fix futures_correlation_nh interface

1. 修复 futures_correlation_nh 接口，修改接口描述

(v1-5-21)=
### 1.5.21 add: add futures_variety_index_nh interface

1. 新增 futures_variety_index_nh 接口，获取品种指数涨跌数据

(v1-5-20)=
### 1.5.20 add: add futures_board_index_nh interface

1. 新增 futures_board_index_nh 接口，获取板块指数涨跌数据

(v1-5-19)=
### 1.5.19 add: add futures_correlation_nh interface

1. 新增 futures_correlation_nh 接口，获取相关系数矩阵数据

(v1-5-18)=
### 1.5.18 fix: fix fund_open_fund_rank_em interface

1. 修复 fund_open_fund_rank_em 接口，重命名 fund_em_open_fund_rank 为 fund_open_fund_rank_em

(v1-5-17)=
### 1.5.17 add: add macro_china_bsi_index interface

1. 修复 macro_china_bsi_index 接口，获取超灵便型船运价指数数据

(v1-5-16)=
### 1.5.16 fix: fix stock_info_sh_delist interface

1. 修复 stock_info_sh_delist 接口

(v1-5-15)=
### 1.5.15 fix: fix bond_cb_jsl interface

1. 修复 bond_cb_jsl 接口

(v1-5-14)=
### 1.5.14 add: add macro_china_bdti_index interface

1. 新增 macro_china_bdti_index 接口，获取原油运输指数数据

(v1-5-13)=
### 1.5.13 add: add macro_china_lpi_index interface

1. 新增 macro_china_lpi_index 接口，获取物流景气指数数据

(v1-5-12)=
### 1.5.12 fix: fix stock_gpzy_pledge_ratio_detail_em interface

1. 修复 stock_gpzy_pledge_ratio_detail_em 接口并重命名

(v1-5-11)=
### 1.5.11 add: add index_bloomberg_billionaires_hist interface

1. 新增 index_bloomberg_billionaires_hist 接口，获取彭博亿万富豪历史数据

(v1-5-10)=
### 1.5.10 fix: fix stock_gpzy_pledge_ratio_em and stock_gpzy_profile_em interface

1. 修复 stock_gpzy_profile_em 接口，对该接口重命名，并对返回的数据按时间升序排列
2. 修复 stock_gpzy_pledge_ratio_em 接口，对该接口重名，并对返回的字段规范化

(v1-5-9)=
### 1.5.9 fix: fix air_quality_hist interface

1. 修复 air_quality_hist 接口，主要修改接口的加密及解密逻辑

(v1-5-8)=
### 1.5.8 add: add macro_china_construction_price_index interface

1. 新增 macro_china_construction_price_index 接口，获取建材价格指数数据

(v1-5-7)=
### 1.5.7 add: add macro_china_construction_index interface

1. 新增 macro_china_construction_index 接口，获取建材指数数据

(v1-5-6)=
### 1.5.6 add: add macro_china_yw_electronic_index interface

1. 新增 macro_china_yw_electronic_index 接口，获取义乌小商品指数-电子元器件数据

(v1-5-5)=
### 1.5.5 add: add macro_global_sox_index interface

1. 新增 macro_global_sox_index 接口，获取费城半导体指数数据

(v1-5-4)=
### 1.5.4 add: add macro_china_commodity_price_index interface

1. 新增 macro_china_commodity_price_index 接口，获取大宗商品价格数据

(v1-5-3)=
### 1.5.3 add: add macro_china_energy_index interface

1. 新增 macro_china_energy_index 接口，获取能源指数数据

(v1-5-2)=
### 1.5.2 add: add macro_china_agricultural_index interface

1. 新增 macro_china_agricultural_index 接口，获取农副指数数据

(v1-5-1)=
### 1.5.1 add: add macro_china_agricultural_product interface

1. 新增 macro_china_agricultural_product 接口，获取农产品批发价格总指数数据

## 1.4.x

(v1-4-99)=
### 1.4.99 add: add macro_china_vegetable_basket interface

1. 新增 macro_china_vegetable_basket 接口，获取菜篮子产品批发价格指数数据

(v1-4-98)=
### 1.4.98 fix: fix stock_board_industry_hist_em interface

1. 修复 stock_board_industry_hist_em 接口，新增 start_date 和 end_date 参数

(v1-4-97)=
### 1.4.97 fix: fix bond_spot_deal interface

1. 修复 bond_spot_deal 接口，对异常数据做处理

(v1-4-96)=
### 1.4.96 fix: fix stock_sse_deal_daily interface

1. 修复 stock_sse_deal_daily 接口，最近接口调用新的地址

(v1-4-95)=
### 1.4.95 add: add bond_zh_cov_value_analysis interface

1. 新增 bond_zh_cov_value_analysis 接口，获取可转债溢价率分析和可转债价值分析数据

(v1-4-94)=
### 1.4.94 add: add macro_china_mobile_number interface

1. 新增 macro_china_mobile_number 接口，获取手机出货量数据

(v1-4-93)=
### 1.4.93 add: add macro_china_insurance_income interface

1. 新增 macro_china_insurance_income 接口，获取原保险保费收入数据

(v1-4-92)=
### 1.4.92 add: add stock_lhb_hyyyb_em interface

1. 新增 stock_lhb_hyyyb_em 接口，获取东方财富网-数据中心-龙虎榜单-每日活跃营业部数据

(v1-4-91)=
### 1.4.91 fix: fix macro_china_new_financial_credit interface

1. 修复 macro_china_new_financial_credit 接口，规范返回字段的类型和按时间排序

(v1-4-90)=
### 1.4.90 add: add macro_china_bank_financing interface

1. 新增 macro_china_bank_financing 接口，获取银行理财产品发行数量数据

(v1-4-89)=
### 1.4.89 fix: fix stock_us_hist interface

1. 修复 stock_us_hist 接口，结果数据根据日期排序

(v1-4-88)=
### 1.4.88 fix: fix fund_new_found_em interface

1. 修复 fund_em_new_found 接口命名为 fund_new_found_em 接口

(v1-4-87)=
### 1.4.87 add: add fund_portfolio_industry_allocation_em interface

1. 新增 fund_portfolio_industry_allocation_em 接口，获取天天基金网-基金档案-投资组合-行业配置数据

(v1-4-86)=
### 1.4.86 fix: fix rename all interface in fund_aum_em.py

1. 修改 fund_em_aum_hist 接口，重名为 fund_aum_hist_em
2. 修改 fund_em_aum_trend 接口，重名为 fund_aum_trend_em
3. 修改 fund_em_aum 接口，重名为 fund_aum_em

(v1-4-85)=
### 1.4.85 add: add fund_portfolio_bond_hold_em interface

1. 新增 fund_portfolio_bond_hold_em 接口，获取天天基金网-基金档案-投资组合-债券持仓数据

(v1-4-84)=
### 1.4.84 fix: fix fund_portfolio_change_em interface

1. 修复 fund_portfolio_change_em 接口，新增 indicator 字段

(v1-4-83)=
### 1.4.83 add: add stock_us_code_table_fu interface

1. 新增 stock_us_code_table_fu 接口，获取股票代码

(v1-4-82)=
### 1.4.82 fix: fix stock_a_code_to_symbol interface

1. 修复 stock_a_code_to_symbol 接口，支持北交所股票

(v1-4-81)=
### 1.4.81 add: add fund_portfolio_change_em interface

1. 新增 fund_portfolio_change_em 接口，获取天天基金网-基金档案-投资组合-重大变动数据

(v1-4-80)=
### 1.4.80 add: add stock_board_concept_hist_min_em interface

1. 新增 stock_board_concept_hist_min_em 接口，获取东方财富-沪深板块-概念板块-分时历史行情数据

(v1-4-79)=
### 1.4.79 add: add stock_board_industry_hist_min_em interface

1. 新增 stock_board_industry_hist_min_em 接口，获取东方财富-沪深板块-行业板块-分时历史行情数据

(v1-4-78)=
### 1.4.78 add: add remove matplotlib module and support cache

1. 移除 matplotlib 模块，让 AKShare 更专注于数据采集
2. 新增缓存，对于速度较慢的接口逐步增加缓存支持
3. 移除所有接口中的绘图功能
4. 修复 google_index 接口
5. 移除 西本新干线 接口
6. 在 utils 模块中新增 ak_session 以支持缓存
7. 添加 requests-cache 作为依赖库

(v1-4-77)=
### 1.4.77 fix: fix stock_hk_ggt_components_em interface

1. 修复 stock_hsgt_em 文件中的所有 pandas.DataFrame 的 append 方法为 concat

(v1-4-76)=
### 1.4.76 add: add stock_lhb_stock_statistic_em interface

1. 新增 stock_lhb_stock_statistic_em 接口，获取个股上榜统计数据

(v1-4-75)=
### 1.4.75 fix: fix stock_lhb_stock_detail_em interface

1. 修复 stock_lhb_stock_detail_em 接口，处理有多种排行标准的数据

(v1-4-74)=
### 1.4.74 fix: fix stock_lhb_stock_detail_em interface

1. 修复 stock_lhb_stock_detail_em 接口返回数据与目标网站统一

(v1-4-73)=
### 1.4.73 add: add stock_lhb_jgmmtj_em interface

1. 新增 stock_lhb_jgmmtj_em 接口，该接口获取机构买卖每日统计数据

(v1-4-72)=
### 1.4.72 add: add stock_lhb_stock_statistic_em interface

1. 新增 stock_lhb_stock_statistic_em 接口，该接口获取股票龙虎榜统计详情

(v1-4-71)=
### 1.4.71 add: add stock_lhb_stock_detail_em interface

1. 新增 stock_lhb_stock_detail_em 接口，该接口获取龙虎榜个股详情数据

(v1-4-70)=
### 1.4.70 add: add stock_lhb_detail_em interface

1. 新增 stock_lhb_detail_em 接口获取东方财富-股票数据-龙虎榜详情

(v1-4-69)=
### 1.4.69 fix: fix crypto_js_spot interface

1. 修复 crypto_js_spot 接口，规范字段名称及返回数据的格式

(v1-4-68)=
### 1.4.68 fix: fix crypto_hist interface

1. 修复 crypto_hist 接口，修改其中返回数据类型

(v1-4-67)=
### 1.4.67 fix: fix crypto_name_url_table interface

1. 修复 crypto_name_url_table 获取可以获得历史数据的货币名称

(v1-4-66)=
### 1.4.66 fix: fix stock_gpzy_profile_em interface

1. 修复 stock_gpzy_profile_em 接口并设定返回数据的数据类型

(v1-4-65)=
### 1.4.65 fix: fix spot_hist_sge interface

1. 修复 spot_hist_sge 接口的数据输出格式

(v1-4-64)=
### 1.4.64 fix: fix bond_china_close_return interface

1. 修复 bond_china_close_return 接口，修改文档增加描述信息

(v1-4-63)=
### 1.4.63 fix: fix macro_china_swap_rate interface

1. 修复 macro_china_swap_rate 接口，并规范返回数据的类型

(v1-4-62)=
### 1.4.62 fix: fix option_finance_board interface

1. 修复 option_finance_board 参数为 华泰柏瑞沪深300ETF期权 时的文档说明

(v1-4-61)=
### 1.4.61 fix: fix get_dce_daily interface

1. 修复 get_dce_daily 接口的索引问题

(v1-4-60)=
### 1.4.60 fix: fix stock_zh_a_hist_163 interface

1. 修复 stock_zh_a_hist_163 接口的冗余变量问题

(v1-4-59)=
### 1.4.59 add: add stock_zh_a_hist_163 interface

1. 新增 stock_zh_a_hist_163 接口，用于获取沪深 A 股票的日频率量价数据，主要可以获取总市值和流通市值数据

(v1-4-58)=
### 1.4.58 fix: fix stock_zh_kcb_daily interface

1. 修复 stock_zh_kcb_daily 返回数据的类型

(v1-4-57)=
### 1.4.57 fix: fix bond_spot_quote interface

1. 修复 bond_spot_quote 接口数据错位问题

(v1-4-56)=
### 1.4.56 fix: fix index_detail_hist_cni and index_detail_cni interface

1. 修改 index_detail_hist_cni 接口，新增 date 参数，可以指定 date 来获取数据
2. 修改 index_detail_cni 的 date 参数的格式为 "202201"

(v1-4-55)=
### 1.4.55 fix: fix energy_carbon interface

1. 修复 energy_carbon_gz 接口的返回字段格式并且按日期排序
2. 修复 energy_carbon_hb 接口的返回字段格式并且按日期排序
3. 修复 energy_carbon_eu 接口的返回字段格式并且按日期排序
4. 修复 energy_carbon_sz 接口的返回字段格式并且按日期排序
5. 修复 energy_carbon_bj 接口的返回字段格式并且按日期排序
6. 修复上述接口的文档描述信息

(v1-4-54)=
### 1.4.54 fix: fix stock_hot_rank_relate_em interface

1. 修复 stock_hot_rank_relate_em 接口的字段描述信息

(v1-4-53)=
### 1.4.53 add: add stock_hot_rank_relate_em interface

1. 新增 stock_hot_rank_relate_em 接口，该接口可以获取东方财富-个股人气榜-相关股票数据

(v1-4-52)=
### 1.4.52 add: add stock_hot_rank_latest_em interface

1. 新增 stock_hot_rank_latest_em 接口，该接口可以获取东方财富-个股人气榜-人气排名数据

(v1-4-51)=
### 1.4.51 add: add stock_hot_keyword_em interface

1. 新增 stock_hot_keyword_em 接口，该接口可以获取指定股票的相关实时热门概念数据

(v1-4-50)=
### 1.4.50 add: add stock_hot_rank_detail_realtime_em interface

1. 新增 stock_hot_rank_detail_realtime_em 接口，该接口可以获取东方财富个股人气榜-实时变动数据

(v1-4-49)=
### 1.4.49 fix: fix stock_sse_deal_daily interface

1. 修复 stock_sse_deal_daily 接口，因为请求返回值新增了字段
2. 划分为 20211224、20220224 和 20220225 之后三个时间段进行请求

(v1-4-48)=
### 1.4.48 fix: fix stock_sse_deal_daily interface

1. 修复 stock_sse_deal_daily 接口，因为请求返回值新增了字段

(v1-4-47)=
### 1.4.47 add: add interface change log

1. 增加接口更新的详细说明文档

(v1-4-46)=
### 1.4.46 fix: fix energy_oil_detail interface

1. 修改 energy_oil_detail 的返回日期格式，从 '2022/1/1' 为 '2022-01-01'
2. 修改 energy_oil_detail 的请求日期格式，从 '2022-01-01' 为 '20220101'
3. 修改 energy_oil_hist 和 energy_oil_detail 的返回值数据格式为 Pandas 的数据类型
4. 修改 energy_oil_hist 和 energy_oil_detail 的函数签名

(v1-4-45)=
### 1.4.45 fix: fix air_quality_rank interface

1. 修改 air_city_list 的接口命名，修改后为 air_city_talbe
2. 修改 air_quality_watch_point 接口的请求日期格式，从 '2022-01-01' 为 '20220101'
3. 修改 air_quality_hist 接口的请求日期格式，从 '2022-01-01' 为 '20220101'
