# 交易日历

(calendar_trade_date_hist_sina)=
## 交易日历

接口：calendar_trade_date_hist_sina

目标地址：https://finance.sina.com.cn

描述：新浪财经-股票交易日历数据

限量：单次返回从 1990-12-19 到 2026-12-31 之间的股票交易日历数据，这里补充 1992-05-04 进入交易日

输入参数

| 名称  | 类型  | 描述  |
|-----|-----|-----|
| -   | -   | -   |

输出参数

| 名称         | 类型     | 描述                                                        |
|------------|--------|-----------------------------------------------------------|
| trade_date | object | 从 1990-12-19 至 2026-12-31 的股票交易日数据；这里补充 1992-05-04 进入交易日 |

接口示例

```python
import akshare as ak

calendar_trade_date_hist_sina_df = ak.calendar_trade_date_hist_sina()
print(calendar_trade_date_hist_sina_df)
```

数据示例

```
      trade_date
0     1990-12-19
1     1990-12-20
2     1990-12-21
3     1990-12-24
4     1990-12-25
...          ...
8792  2026-12-25
8793  2026-12-28
8794  2026-12-29
8795  2026-12-30
8796  2026-12-31
[8797 rows x 1 columns]
```
