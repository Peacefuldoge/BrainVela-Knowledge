# 在本机运行工作台知识库

本地检索使用 SQLite、关键词匹配与 1024 维 hashing。安装好依赖后，无需 Docker、GPU、模型服务或论文下载。默认语料包含 5 份工作台指南的 55 个章节及 4 篇方法论文的中文摘要，共 9 份文档、59 个章节。

| 使用目的 | 启动方式 | 索引与连接 |
| --- | --- | --- |
| 在工作台内查方法和参数 | `brainvela-studio --local-rag` | 只载入随包提供的资料，自动分配本机端口和临时密钥，正常退出时清理索引 |
| 保留索引、导入其他资料、复现评测或接入已有服务 | 单独启动 RAG，配置 `BRAINVELA_RAG_BASE_URL` 后运行 `brainvela-studio` | 自行选择数据库、端口和密钥，停止 Web 工作台后服务仍可运行 |

## 1. 随工作台启动临时知识库

在同一个 Python 3.11–3.13 环境中安装配套的 BrainVela-Core、BrainVela-Studio（含 web 依赖）和 BrainVela-Knowledge。首次安装需要可用的软件包来源。当前 RAG wheel 内含审阅过的 9 份 Markdown。若使用三个并列的本地源码仓库，可在 BrainVela-Knowledge 根目录运行以下命令。已安装配套版本时只需最后一行。

```powershell
python -m pip install -e "../BrainVela-Core[agent]" -e "../BrainVela-Studio[web]" -e .
brainvela-studio --local-rag
```

`--local-rag` 由 UI 启动器处理。也可运行 `python -m brainvela_studio.web_launcher --local-rag`。默认打开 [本机工作台](http://127.0.0.1:8002)，在“知识库”点“检查连接”，搜索“Vinck 的 wPLI 文章”，核对论文 DOI。再搜索“预处理默认窗长和步长是多少秒？”，查看指南的“预处理窗长与步长”。

本次启动会创建临时 SQLite 文件，仅在 `127.0.0.1` 的随机端口提供检索。启动器为当前进程设置 `BRAINVELA_RAG_BASE_URL` 和 `BRAINVELA_RAG_API_KEY`，本次运行优先使用临时服务。无需配置 8010 端口或手工复制密钥。服务不会把已有项目、上传的 EEG 或用户的 SQLite 索引当作启动语料。正常退出后，启动器关闭服务、清理临时索引并恢复这两个变量。工作台另存的项目历史、引用摘要和分析产物仍由 UI 管理。

若启动器提示缺少配套 RAG 版本，请在启动 UI 的同一 Python 环境更新 RAG。暂时只做本地信号分析时，可直接运行 `brainvela-studio`。

## 2. 手工构建可保留的独立索引

构建脚本和评测题集随源码提供。以下 PowerShell 命令从 BrainVela-Knowledge 根目录运行。新环境先用 `python -m pip install -e ".[dev]"` 安装依赖。每次构建使用新的 build 子目录，避免与旧的文档登记表、模型向量及用户索引混用。

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = (Resolve-Path '.\src').Path
$run = Join-Path (Get-Location) ('build\workbench-' + [guid]::NewGuid().ToString('N'))
$env:BRAINVELA_RAG_VECTOR_BACKEND = 'local'
$env:BRAINVELA_RAG_EMBEDDING_PROVIDER = 'hashing'
$env:BRAINVELA_RAG_EMBEDDING_DIMENSION = '1024'
$env:BRAINVELA_RAG_RERANK_PROVIDER = 'none'
$env:BRAINVELA_RAG_MILVUS_COLLECTION = 'eeg_rag_v1'
$env:BRAINVELA_RAG_CHUNK_SIZE = '1000'
$env:BRAINVELA_RAG_CHUNK_OVERLAP = '150'
$env:BRAINVELA_RAG_SQLITE_PATH = Join-Path $run 'workbench.sqlite3'

python -B scripts/build_corpus.py --output-dir "$run/corpus"
if ($LASTEXITCODE) { throw '语料构建未完成' }
python -B scripts/import_corpus.py --corpus-dir "$run/corpus" --dry-run
if ($LASTEXITCODE) { throw '请检查待导入清单' }
python -B scripts/import_corpus.py --corpus-dir "$run/corpus" --backend local --embedding hashing
if ($LASTEXITCODE) { throw '导入不完整，请检查 failed 项' }
Write-Output $env:BRAINVELA_RAG_SQLITE_PATH
```

构建要求新的目标目录。默认只复制 [审阅清单](../src/brainvela_knowledge/ingestion/workbench.py) 中的 Markdown，生成 `corpus_manifest.json`，以相对路径和 SHA-256 标识文件。导入前核对文件集合及哈希，拒绝空目录、变更的语料包和额外可导入文件。清单用于对照内容，无法保证来源可信。请只用可信来源构建。

导入脚本的 `--sqlite-path`、`--dimension` 和 `--collection` 优先于同名设置。默认后端和向量方式为 local、hashing。旧脚本曾默认使用 256 维，现沿用服务配置，默认 1024 维。若需重用以前的演示索引，先确认维度和分词环境一致。文档按内容去重，修改后的正文有新的文档 ID，重建时请更换数据库文件。仅修改集合名仍会共享 SQLite 文档登记表。

## 3. 独立评测与服务启动

在同一终端保留上述环境变量。默认分块设置应得到 9 个 completed 文档、59 个片段，failed 为空。先对固定题集和另行收集的问法分别评测，再启动服务。

```powershell
foreach ($set in 'workbench_eval','workbench_paraphrase_eval') {
    python -B scripts/evaluate_retrieval.py --dataset "data/sample/$set.jsonl" --mode hybrid --k 3 --output "$run/$set-hybrid.json"
    if ($LASTEXITCODE) { throw "评测失败 $set" }
    $report = Get-Content -LiteralPath "$run/$set-hybrid.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    $report.details | Where-Object { $_.mrr_at_k -lt 1 } | Select-Object query,relevant,retrieved
}
python -B -m brainvela_knowledge query '配对质控不可比较是什么意思' --top-k 3
python -B -m uvicorn brainvela_knowledge.api.app:app --host 127.0.0.1 --port 8010
```

另开一个 PowerShell 终端，把 UI 与 Core 的 `BRAINVELA_RAG_BASE_URL` 设为服务地址，再启动工作台。若服务端配置了 `BRAINVELA_RAG_API_KEY`，同步设置客户端的 `BRAINVELA_RAG_API_KEY`，不要将密钥放入检索问题。

```powershell
$env:BRAINVELA_RAG_BASE_URL = 'http://127.0.0.1:8010'
$headers = @{}
if ($env:BRAINVELA_RAG_API_KEY) { $headers['X-API-Key'] = $env:BRAINVELA_RAG_API_KEY }
Invoke-RestMethod "$env:BRAINVELA_RAG_BASE_URL/health"
$body = @{query='Vinck 的 wPLI 文章'; source='eeg-methods'; top_k=1} | ConvertTo-Json
$response = Invoke-RestMethod "$env:BRAINVELA_RAG_BASE_URL/v1/retrieve" -Method Post -Headers $headers -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
$response.results | Select-Object title,source,year,doi,section,document_id,chunk_id
brainvela-studio
```

健康检查确认 local 可用后，再检查示例结果的 DOI 为 `10.1016/j.neuroimage.2011.01.055`。在工作台搜索“预处理默认窗长和步长是多少秒？”应命中“预处理窗长与步长”。零条结果、服务不可达和未配置地址要分别处理。检索无需启用 `/v1/answer`。停止本次服务可在启动终端按 Ctrl+C。

## 4. 如何核对引用

在证据卡中展开“定位原始片段”，查看文档编号 `document_id` 和片段编号 `chunk_id`。S1、S2 仅表示当前查询的结果顺序。新版 Core 从命中结果传递这两个编号及最多 400 字符的摘要。若旧记录或其他服务未提供编号，可重新检索并核对文档版本。

文档编号是原文件字节的 SHA-256 十六进制值前 32 位。片段编号在其后追加冒号和从零开始的六位分块序号。换行格式或内容变化会改变文档编号，分块设置变化也可能影响定位。手工建库时请保留对应的语料包、`corpus_manifest.json` 和分块设置。可用 `GET /v1/documents/{document_id}` 核对文档登记信息，再按章节查原文。

| 来源筛选 | 内容 | 复核方法 |
| --- | --- | --- |
| `eeg-workbench` | [预处理](../data/corpus/workbench/preprocessing.md)、[质控](../data/corpus/workbench/quality.md)、[频谱与连接、特征](../data/corpus/workbench/analysis.md)、[图种与预览](../data/corpus/workbench/visualization.md)、[批次与数据集](../data/corpus/workbench/datasets.md) | 依章节查看 Core 对应文件和函数。2026 为项目说明编写年份。默认参数还需以已安装版本为准 |
| `eeg-methods` | [Nolte 等的虚部相干研究](https://doi.org/10.1016/j.clinph.2004.04.029)、[Vinck 等的 wPLI 研究](https://doi.org/10.1016/j.neuroimage.2011.01.055)、[EEG-BIDS](https://doi.org/10.1038/s41597-019-0104-8)、[COBIDAS MEEG](https://doi.org/10.1038/s41593-020-00709-0) | 中文独立摘要附原文链接。年份和 DOI 指向论文，MIT 仅适用于本项目摘要。Markdown 的第 1 页代表说明文件，无法用于定位论文原文页码 |

原有指南核对了 BrainVela-Core 0.4.1 的 `8febe07` 基线及 2026-12-29 工作台修订。带“工作台修订版”标记的交互预览、按快照重试和新版配置依赖对应代码。软件包版本、预处理算法版本和元数据 schema 分别记录。

[信号变换与对照](../data/corpus/workbench/visualization.md)新增 7 节，依据 Core 0.4.2 的 `transform_eeg`、`compare_transforms` 及配套工作台。可搜索“未标定计数怎么选采样点”或“HHT 瞬时频率的零值”。旧索引需重新构建，才能检索到新增内容。检索结果用于核对方法与操作，无法单独判定信号改善或提供诊断。

默认构建不读取旧论文目录、索引 CSV、受试者数据、项目历史或个人笔记。可选参数 `--include-mne` 导出已安装 MNE 的 API 文档，`--core-root <Core 仓库目录>` 额外复制五份指定 Core 文档。历史文档可能含旧参数和路径示例，混入前请先审阅并使用另一份索引。显式指定其他 `--corpus-dir` 会递归导入该目录中支持的文档，请先用 `--dry-run` 确认范围。

## 5. 解释评测结果

[52 道固定问题](../data/sample/workbench_eval.jsonl) 每题标注一个目标章节，用 `relevant_sections` 中的 `title#section` 定位。另有 [8 个改写问法](../data/sample/workbench_paraphrase_eval.jsonl) 用于单独复验。[测试记录](../TESTING.md) 中的原始评测使用新增变换章节前的 52 个片段。新增章节另有 [9 个变换检索问题](../tests/test_workbench_corpus.py)。旧版 `relevant_chunk_ids` 仍适用。报告 details 同时列出返回章节和片段 ID。重复章节保留所占名次，nDCG 只记一次。同主题下其他章节也可能有帮助。

hashing 只是词项的散列表示。本地 sparse 和 hashing 检索要求有关键词重合，避免仅因向量碰撞就返回证据。默认中文分词使用双字词和单字，若安装了 jieba 会改变分词与排序。查不到时可尝试具体参数名或换用短语。得分不能解释为可信程度或临床证据等级。
