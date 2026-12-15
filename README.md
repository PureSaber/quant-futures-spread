# 期货价差回测框架 (quant-futures-spread)

选择研究入口后，在 Quant Studio 的运行配置中，把表内的键指向相应环境的 Python 可执行文件。

| 研究问题 | 本地入口 | Studio 模板示例 | 解释器配置键 |
|---|---|---|---|
| 国内价差如何换月、记账 | [仓内合成样例](config/certified_local_sample_v1.yaml) | `futures-spread-fixture` | `quant-futures-spread` |
| 海外期货与指数基差如何回放 | [international](international/README.md) | `global-futures-research`、`global-index-basis` | `quant-futures-global` |
| 如何研究外汇、利率、公司债与债券 ETF | [macro](macro/README.md) | `macro-fx-research`、`macro-bond-replay` | `quant-macro` |
| 外汇与利率期货如何换月 | [macro 期货入口](macro/README.md)，另需海外期货依赖 | `fx-futures-research`、`rates-futures-research` | `quant-macro-futures` |

初次使用可从根目录按下文“环境”安装，再执行第一条只读预检，核对事件区间和资金。海外和宏观子项目使用各自的 Python 3.12 环境和验证范围。现有 `run_backtest.py --research-only` 仍可用于旧策略研究。

本版本`0.3.2`完成M8运行时发布列车升级。认证入口继续只支持确定性回测，不改变策略、撮合、
账本或历史`standard/v1`语义；信号只能产生腿级订单意图，成交、费用、滑点、换月、保证金
和NAV继续来自统一QExec执行与账本。

Public research repository on GitHub: [`PureSaber/quant-futures-spread`](https://github.com/PureSaber/quant-futures-spread). Public visibility does not expand the certification scope: the repository remains fixture-certified, backtest-only, and contains no live broker, credential, or real-order path.

本仓库同时保留原有价差研究回测和独立的M4认证回测。原有`core/`、`strategy/`路径属于
legacy/research-only，不是认证成交、资金、持仓或NAV的事实来源；`qfs_certified/`才是
fixture-certified入口，且只支持确定性backtest，不含live broker、凭据或真实下单路径。

旧研究入口同样拒绝异常行情：已提供的数值列必须有限，时间不能为空、重复或倒序。
价差允许负数和零；`trade`仅接受布尔值、0/1及对应字符串（忽略首尾空白和大小写）。
缺省可选列仍使用文档约定的研究值，但已提供列中的坏值不会再静默填充。

策略`on_bar`、`on_trade`或`on_symbol_switch`回调抛出异常时，保留原始异常并中止整个研究回测；
不把错误转换为空信号，也不强制标记换月成功。CLI以非零状态退出，不为失败运行生成完成提示或绩效输出。

## 原生只读预检

```bash
qfs-certified-backtest --config config/certified_local_sample_v1.yaml --preflight
qfs-certified-backtest --config config/certified_local_sample_v1.yaml --output-root output/certified
```

预检与正式回放共用输入准备路径，检查配置、主表、事件、信号唯一性和触发引用、初始现金与精度，
返回`quant-futures-spread.preflight/v1`JSON。它不创建策略、撮合器、引擎或账本，不接受输出目录。
回执明确标注`evidence_kind=synthetic`、`investable=false`，保留三份输入的SHA-256、修改时间、
事件区间和输入指纹；输入在加载期间变化即失败。预检后正式回放仍重新读取并验证输入，
执行期间变化也不能生成认证产物。

预检通过只说明静态输入适用于仓内样例路径。双腿完整成交、流动性、保证金与成交风险仍由原生QExec回放判断。
它不证明真实历史市场适用性，也不验证输出位置可写或替代正式运行的源码身份检查。
Studio 的 `futures-spread-fixture` 调用相同的预检。要确认工作台接入成功，还需运行样例并核对结果页的成交、保证金和人民币净值。

## 环境

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --no-deps --requirement requirements.lock
python -m pip check
python -m pip install --no-deps --no-build-isolation --editable .
python -m pip check
```

`pyproject.toml`和`requirements.lock`冻结安装已发布annotatedtag：QDK`v0.8.1`（peeledcommit
`8f258f11be8e4d8edddcd41b79b817bd6c925970`）、QExec`v0.5.1`（`15e4e5c9dbaf2fe9b438732b2e94db295d5ea58c`）
和QLab`v0.3.1`（`27489d270e132adbec1bced93eb2ae84ad5e1a9b`）；不要用浮动分支、未发布commit
或相邻工作树替代认证依赖。

锁文件由Python3.10重建，覆盖runtime、dev和editable-build依赖。重建命令：

```bash
pip-compile --extra dev --build-deps-for editable --allow-unsafe --strip-extras \
  --resolver backtracking --index-url https://pypi.org/simple \
  --output-file requirements.lock pyproject.toml
```

CI在Python3.10、3.11、3.12中严格执行锁安装、两次`pip check`、no-build-isolationeditable安装、
Ruff、完整测试和分支覆盖率门禁。回滚使用Git revert同时恢复治理文件和锁；旧tag不移动、不覆盖。

数据路径：设置环境变量 `QUANT_FUTURES_DATA_ROOT`，或参考 `config/data_paths.example.yaml`。
默认 `D:/data`；本机访问不到要先改路径。

## 跑示例

```bash
# 主力 × 次主力（按主力表换月）
python run_backtest.py --research-only --config config/backtest_example_dom_sub.yaml

# 跨品种（手填 symbol）
python run_backtest.py --research-only --config config/backtest_example_cross_product.yaml
```

以上两个命令走保留的legacy/research-only会计路径。M4认证样例使用：

```bash
qfs-certified-backtest --config config/certified_local_sample_v1.yaml --output-root output/certified
```

认证策略仅通过`Strategy.on_event`发出稳定的腿级`OrderIntent`。订单依次经过QExec
`DeterministicRunEngine`、`RuleBookRiskGate`、`BarMatchingModel`和`ExactAccountLedger`；
信号不能直接修改仓位，仓内`ReconcileSimulator`、`BacktestPositionBook`和旧会计均不参与
认证成交、现金、保证金或NAV计算。

`data/local_sample/certified_v1/`是版本化PIT fixture，覆盖仓内local sample出现的合约标签，
并显式记录交易场所、CNY、乘数、tick、数量步长、保证金、手续费、开平/平今、夜盘交易日、
每日结算和换月元数据。这些值只适用于合成fixture区间，`historical_claim=none`，不得解释为
交易所真实上市历史或真实合约参数。

legacy/research-only结果在`output/<run_id>/`：`daily/`净值、`trades/trades.csv`、calendar模式还有
`rolls/roll_events.csv`。同时写入`standard/`标准运行契约，包含收益、持仓、订单、成本、
暴露、指标和SHA-256清单，可由`quant-lab validate --run-dir output/<run_id>`验证。

认证结果由QLab`write_standard_run_v2(profile="backtest-ledger")`写入完整的
`returns`、`positions`、`portfolio_snapshots`、`exposures`、`orders`、`order_events`、
`fills`、`costs`、`cash_ledger`和`margin`，随后立即由
`load_and_validate_standard_run`回读。逐品种保证金只是QExec snapshot的报告分解：每个snapshot
都会与QExec aggregate initial/maintenance margin做精确恒等校验，任何metadata或舍入漂移都
会fail closed，不维护第二套保证金状态。

## 目录

```
strategy/strategies/   策略（本仓库只含两个 example）
strategy/framework/    Strategy、TargetOrder 契约
core/                  回测引擎：runner、撮合、记账、universe
qfs_certified/         fixture-certified QExec认证链
data_sources/          读 CSV
config/                strategies.yaml、backtest_*.yaml、future_list.csv
utils/                 注册表、合约工具、panel_registry
run_backtest.py        入口
```

## 两种套利怎么配

| 场景 | universe | symbol 从哪来 | 数据目录 |
|------|----------|-----------------|----------|
| 主力×次主力 | `calendar_dom_sub` | 主力表，runner 注入 | `套利数据-主力次主力` |
| 跨品种 | `manual` | `strategy_instances/*.yaml` 手填 | `套利数据-跨品种` |

对应策略：`example_dom_sub`、`example_cross_product`。细节见各策略文件头部注释和 `config/README.md`。

## 写新策略

1. 复制 `strategy/strategies/example_*` 改逻辑  
2. 在 `config/strategies.yaml` 注册  
3. 跨品种在 `strategy_instances/` 列 symbol；dom/sub 只写品种级 params  
4. 策略里只 `import framework` / `utils`，**不要** `import core`  
5. `on_bar` 返回当前时刻完整 `TargetOrder` 列表  

## 测试

```bash
ruff format --check qfs_certified tests/test_certified_backtest.py tests/test_coverage_factor_strategies.py tests/test_coverage_panels_research_utils.py
ruff check .
python -m pytest --cov=. --cov-branch --cov-report=term-missing --cov-fail-under=80 -q
```
## Research panel lifetime

Sector panels are rebuilt for each backtest invocation, even when `run_id` is
reused. Multiprocessing workers receive the current parent panel at startup.
The registry no longer persists or loads `.panel_cache/*.pkl`; existing cache files
are ignored. This prevents prior input/configuration state from changing a fresh
run and avoids loading arbitrary historical pickle objects. Certified fixture
execution and its pinned dependencies are unchanged.
